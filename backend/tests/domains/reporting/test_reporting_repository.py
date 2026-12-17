"""
Unit tests for ReportingRepository's four aggregation queries. Repository is
exercised against a mocked DB (no real SQL execution); the generated
statement is compiled to a SQL string and asserted against, mirroring
tests/domains/activity/test_activity_repository.py's pattern exactly, since
this reuses that same scoping logic (UNRESTRICTED_ROLES / TEAM_SCOPE_BUILDERS)
applied to whoever owns the opportunity / logged the activity / is assigned
the reminder.
"""

import uuid
from datetime import UTC, date, datetime, timedelta
from unittest.mock import MagicMock

from app.domains.organization.models import UserProfile
from app.domains.reporting.repository import ReportingRepository

START = datetime(2026, 8, 6, 0, 0, 0, tzinfo=UTC)
END = START + timedelta(days=30)
END_OF_TODAY = datetime(2026, 9, 11, 23, 59, 59, 999999, tzinfo=UTC)


def _make_current_user(role_name: str, **overrides) -> MagicMock:
    defaults = {
        "id": uuid.uuid4(),
        "sbu_id": uuid.uuid4(),
        "zone_id": uuid.uuid4(),
        "manager_id": None,
    }
    defaults.update(overrides)
    user = MagicMock(spec=UserProfile)
    for k, v in defaults.items():
        setattr(user, k, v)
    role = MagicMock()
    role.role_name = role_name
    user.role = role
    return user


def _compiled(stmt) -> str:
    return str(stmt.compile(compile_kwargs={"literal_binds": True}))


def _uuid_literal(value: uuid.UUID) -> str:
    # Generic-dialect literal_binds renders a UUID bind as its plain hex
    # string, no hyphens (Postgres's own dialect would keep them) -- this
    # matches what actually shows up in the compiled SQL above.
    return value.hex


def _run(method_name: str, current_user: MagicMock, *args, **kwargs) -> str:
    mock_db = MagicMock()
    mock_db.execute.return_value.all.return_value = []
    repo = ReportingRepository(mock_db)
    getattr(repo, method_name)(current_user, *args, **kwargs)
    stmt = mock_db.execute.call_args.args[0]
    return _compiled(stmt)


def _assert_contact_types_come_from_the_table(sql: str) -> None:
    assert "activity.activity_type IN (SELECT activity_type_ref.code" in sql
    assert "WHERE activity_type_ref.counts_as_contact" in sql


class TestPipelineSummary:
    def test_admin_is_unrestricted(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "user_profile.sbu_id" not in sql

    def test_sbu_manager_scoped_to_own_sbu_and_self(self):
        current_user = _make_current_user("SBU Manager")
        sql = _run("pipeline_summary", current_user, "stage")
        assert "user_profile.sbu_id" in sql
        assert _uuid_literal(current_user.id) in sql

    def test_group_by_stage_groups_on_stage_name(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "opportunity_stage.stage_name" in sql

    def test_group_by_rep_groups_on_display_name(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "rep")
        assert "user_profile.display_name" in sql

    def test_group_by_sbu_groups_on_sbu_name(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "sbu")
        assert "sbu.name" in sql

    def test_group_by_zone_groups_on_zone_name(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "zone")
        assert "zone.name" in sql

    def test_group_by_product_groups_on_product_name(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "product")
        assert "product.name" in sql
        assert "JOIN product ON" in sql

    def test_group_by_product_uses_outer_join_not_inner(self):
        # Must be an OUTER join -- an INNER join would drop Buyback lines
        # (product_id IS NULL) instead of bucketing them, which would make
        # this breakdown's rows sum to less than every other breakdown's
        # total instead of the same amount.
        sql = _run("pipeline_summary", _make_current_user("Admin"), "product")
        assert "LEFT OUTER JOIN product ON" in sql

    def test_group_by_product_buckets_null_product_as_trade_in(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "product")
        assert "'trade-in'" in sql
        assert "'Trade-Ins / Returns'" in sql

    def test_group_by_stage_does_not_join_product(self):
        # Product is only joined for the "product" breakdown -- joining it
        # unconditionally would inner-join out Buyback lines (no product_id)
        # from every other breakdown's forecast totals too.
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "JOIN product ON" not in sql

    def test_group_by_brand_groups_on_brand_name_via_outer_joins(self):
        # Both hops outer -- Buyback lines have no product, so no brand
        # either; an inner join on either would drop them from the total.
        sql = _run("pipeline_summary", _make_current_user("Admin"), "brand")
        assert "brand.name" in sql
        assert "LEFT OUTER JOIN product ON" in sql
        assert "LEFT OUTER JOIN brand ON" in sql

    def test_group_by_brand_buckets_null_brand_as_trade_in(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "brand")
        assert "'trade-in'" in sql
        assert "'Trade-Ins / Returns'" in sql

    def test_group_by_product_does_not_join_brand(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "product")
        assert "JOIN brand ON" not in sql

    def test_buyback_lines_netted_negative(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "'BUYBACK'" in sql
        assert "-opportunity_item.extended_value_lakhs" in sql

    def test_whole_population_restricted_to_active(self):
        # BR-OP-07: On Hold is excluded from pipeline, not just from the
        # forecast -- so the filter is a WHERE on the whole query, and no
        # "non-terminal" (Active + On Hold) population remains.
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "WHERE opportunity_status.status_code = 'ACTIVE'" in sql
        assert "is_terminal" not in sql

    def test_weighted_forecast_multiplies_by_win_probability(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage")
        assert "opportunity.win_probability" in sql

    def test_sbu_and_zone_filters_applied(self):
        sbu_id, zone_id = uuid.uuid4(), uuid.uuid4()
        sql = _run("pipeline_summary", _make_current_user("Admin"), "stage", sbu_id=sbu_id, zone_id=zone_id)
        assert _uuid_literal(sbu_id) in sql
        assert _uuid_literal(zone_id) in sql

    def test_line_items_outer_joined_so_deal_without_items_still_counts(self):
        # An Active deal with no line items yet counts as 1 deal, 0 value
        # (Basheer, 2026-09-27) -- an INNER join would drop it from the
        # headline tile and every breakdown.
        for group_by in ("stage", "rep", "sbu", "zone", "product", "brand"):
            sql = _run("pipeline_summary", _make_current_user("Admin"), group_by)
            assert "LEFT OUTER JOIN opportunity_item ON" in sql, group_by

    def test_group_by_product_buckets_deal_without_items_as_no_products(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "product")
        assert "opportunity_item.id IS NULL" in sql
        assert "'no-products'" in sql
        assert "'No products yet'" in sql
        # Buyback lines (item present, product NULL) keep their own bucket.
        assert "'trade-in'" in sql

    def test_group_by_brand_buckets_deal_without_items_as_no_products(self):
        sql = _run("pipeline_summary", _make_current_user("Admin"), "brand")
        assert "opportunity_item.id IS NULL" in sql
        assert "'no-products'" in sql
        assert "'trade-in'" in sql


class TestStagnantDeals:
    def test_threshold_days_applied(self):
        sql = _run("stagnant_opportunities", _make_current_user("Admin"), threshold_days=90)
        assert "90" in sql

    def test_default_threshold_is_180(self):
        sql = _run("stagnant_opportunities", _make_current_user("Admin"))
        assert "180" in sql

    def test_active_only(self):
        # BR-OP-20 / D6c: On Hold and Stalled are no longer listed.
        sql = _run("stagnant_opportunities", _make_current_user("Admin"))
        assert "opportunity_status.status_code = 'ACTIVE'" in sql

    def test_only_visits_calls_meetings_emails_count(self):
        # D6d: a Note (e.g. for a stage change) must not reset the clock.
        sql = _run("stagnant_opportunities", _make_current_user("Admin"))
        _assert_contact_types_come_from_the_table(sql)

    def test_falls_back_to_created_at_when_no_activity(self):
        sql = _run("stagnant_opportunities", _make_current_user("Admin"))
        assert "opportunity.created_at" in sql

    def test_area_manager_scoped(self):
        current_user = _make_current_user("Area Manager")
        sql = _run("stagnant_opportunities", current_user)
        assert "user_zone" in sql or str(current_user.id) in sql


class TestActivityLevels:
    def test_date_range_always_applied(self):
        sql = _run("activity_levels", _make_current_user("Admin"), START, END)
        assert "activity.activity_date >=" in sql
        assert "activity.activity_date <" in sql

    def test_manager_notes_are_not_counted(self):
        sql = _run("activity_levels", _make_current_user("Admin"), START, END)
        assert "activity.activity_type != 'manager_note'" in sql.lower()

    def test_grouped_by_user(self):
        sql = _run("activity_levels", _make_current_user("Admin"), START, END)
        assert "group by user_profile.id" in sql.lower()

    def test_sbu_manager_scoped(self):
        current_user = _make_current_user("SBU Manager")
        sql = _run("activity_levels", current_user, START, END)
        assert "user_profile.sbu_id" in sql
        assert _uuid_literal(current_user.sbu_id) in sql

    def test_zone_filter_uses_user_zone_membership_not_stale_column(self):
        zone_id = uuid.uuid4()
        sql = _run("activity_levels", _make_current_user("Admin"), START, END, zone_id=zone_id)
        assert "user_zone" in sql
        assert _uuid_literal(zone_id) in sql


class TestOverdueActions:
    def test_only_incomplete_and_due_by_cutoff(self):
        sql = _run("overdue_actions", _make_current_user("Admin"), END_OF_TODAY)
        assert "reminder.is_completed" in sql
        assert "reminder.due_date <=" in sql

    def test_grouped_by_assignee(self):
        sql = _run("overdue_actions", _make_current_user("Admin"), END_OF_TODAY)
        assert "group by user_profile.id" in sql.lower()

    def test_carries_the_active_flag_and_does_not_hide_inactive_accounts(self):
        sql = _run("overdue_actions", _make_current_user("Admin"), END_OF_TODAY)
        assert "user_profile.is_active as is_active" in sql.lower()
        assert "where user_profile.is_active" not in sql.lower() and "and user_profile.is_active" not in sql.lower()

    def test_area_manager_scoped_to_team_and_self(self):
        current_user = _make_current_user("Area Manager")
        sql = _run("overdue_actions", current_user, END_OF_TODAY)
        assert _uuid_literal(current_user.id) in sql


class TestPastClosingByOwner:
    TODAY = date(2026, 10, 29)

    def test_active_owner_only_and_closing_before_today(self):
        # Same late rule as My Work (D11): owner only, split partners excluded.
        sql = _run("past_closing_by_owner", _make_current_user("Admin"), self.TODAY)
        assert "opportunity_status.status_code = 'ACTIVE'" in sql
        assert "opportunity.expected_closure_date < '2026-10-29'" in sql
        assert "JOIN user_profile ON opportunity.owner_id = user_profile.id" in sql
        assert "split" not in sql.lower()

    def test_grouped_by_owner_with_netted_value(self):
        sql = _run("past_closing_by_owner", _make_current_user("Admin"), self.TODAY)
        assert "group by user_profile.id" in sql.lower()
        assert "past_closing_count" in sql and "past_closing_value_lakhs" in sql

    def test_carries_the_active_flag_and_does_not_hide_inactive_accounts(self):
        sql = _run("past_closing_by_owner", _make_current_user("Admin"), self.TODAY)
        assert "user_profile.is_active as is_active" in sql.lower()
        assert "where user_profile.is_active" not in sql.lower() and "and user_profile.is_active" not in sql.lower()

    def test_area_manager_scoped_to_team_and_self(self):
        current_user = _make_current_user("Area Manager")
        sql = _run("past_closing_by_owner", current_user, self.TODAY)
        assert _uuid_literal(current_user.id) in sql

    def test_zone_filter_uses_user_zone_membership(self):
        zone_id = uuid.uuid4()
        sql = _run("past_closing_by_owner", _make_current_user("Admin"), self.TODAY, zone_id=zone_id)
        assert "user_zone" in sql
        assert _uuid_literal(zone_id) in sql


class TestWeeklyFollowupOpportunities:
    def test_active_or_on_hold_and_owner_only(self):
        # D16/D22: owner only -- split partners don't get a shared one.
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        assert "opportunity_status.status_code IN ('ACTIVE', 'ON_HOLD')" in sql
        assert "JOIN user_profile ON opportunity.owner_id = user_profile.id" in sql
        assert "split" not in sql.lower()

    def test_target_person_filtered(self):
        target = uuid.uuid4()
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), target)
        assert f"user_profile.id = '{_uuid_literal(target)}'" in sql

    def test_high_priority_is_br_op_15(self):
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        assert "opportunity_stage.display_order > 30" in sql
        assert "opportunity.high_priority_manual" in sql

    def test_last_contact_uses_contact_types_with_created_at_fallback(self):
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        _assert_contact_types_come_from_the_table(sql)
        assert "opportunity.created_at" in sql

    def test_value_nets_buybacks_and_keeps_no_item_opportunities(self):
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        assert "'BUYBACK'" in sql
        assert "LEFT OUTER JOIN" in sql

    def test_value_and_last_contact_only_read_the_persons_opportunities(self):
        # Both lookups narrow to the viewed person inside their own scan,
        # not after grouping every Opportunity's items and activities.
        target = uuid.uuid4()
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), target)
        owner = f"opportunity.owner_id = '{_uuid_literal(target)}'"
        narrowed = f"IN (SELECT opportunity.id \nFROM opportunity \nWHERE {owner})"
        assert f"opportunity_item.opportunity_id {narrowed}" in sql
        assert f"activity.opportunity_id {narrowed}" in sql

    def test_last_contact_is_worked_out_once_not_per_opportunity(self):
        # Speed fix (12 Nov): MATERIALIZED makes Postgres run the last-contact
        # step once per request; as a plain subquery it ran once per Opportunity.
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        assert "AS MATERIALIZED" in sql

    def test_stagnant_report_keeps_its_plain_subquery(self):
        # The Stagnant report calls the same helper with no owner and is not
        # part of the speed fix -- it must stay exactly as it was.
        sql = _run("stagnant_opportunities", _make_current_user("Admin"))
        assert "MATERIALIZED" not in sql

    def test_days_since_contact_never_negative(self):
        # A visit logged with a future date must not give "-3 days".
        sql = _run("weekly_followup_opportunities", _make_current_user("Admin"), uuid.uuid4())
        assert "greatest(0, EXTRACT(day FROM" in sql

    def test_sales_staff_cannot_see_someone_else(self):
        # A rep picking another person still only matches their own rows,
        # so the lists come back empty.
        current_user = _make_current_user("Sales Staff")
        sql = _run("weekly_followup_opportunities", current_user, uuid.uuid4())
        assert f"user_profile.id = '{_uuid_literal(current_user.id)}'" in sql


def _run_next_actions(current_user: MagicMock, *args) -> str:
    # This one loads whole Reminder rows (D26), through db.scalars.
    mock_db = MagicMock()
    mock_db.scalars.return_value.unique.return_value.all.return_value = []
    ReportingRepository(mock_db).weekly_followup_next_actions(current_user, *args)
    return _compiled(mock_db.scalars.call_args.args[0])


class TestWeeklyFollowupNextActions:
    def test_every_open_one_in_next_actions_order(self):
        sql = _run_next_actions(_make_current_user("Admin"), uuid.uuid4())
        assert "reminder.is_completed = false" in sql
        # No cut-off: "Due later" lists what is due after this week.
        assert "reminder.due_date <=" not in sql
        assert "ORDER BY reminder.due_date ASC, reminder.created_at ASC, reminder.id ASC" in sql

    def test_scoped_on_assignee(self):
        target = uuid.uuid4()
        sql = _run_next_actions(_make_current_user("Admin"), target)
        assert "JOIN user_profile ON reminder.assigned_to_user_id = user_profile.id" in sql
        assert f"user_profile.id = '{_uuid_literal(target)}'" in sql

    def test_hospital_and_opportunity_are_optional(self):
        # A Sales Development activity has no hospital (BR-ACT-09), so the
        # close form's details load through outer joins.
        sql = _run_next_actions(_make_current_user("Admin"), uuid.uuid4())
        assert "LEFT OUTER JOIN account" in sql
        assert "LEFT OUTER JOIN opportunity" in sql

    def test_area_manager_scoped_to_team_and_self(self):
        current_user = _make_current_user("Area Manager")
        sql = _run_next_actions(current_user, uuid.uuid4())
        assert "user_zone" in sql
        assert _uuid_literal(current_user.id) in sql


class TestWeeklyFollowupPlannedHospitals:
    def test_approved_plan_for_the_quarter_only(self):
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), uuid.uuid4(), "2026-Q3")
        assert "target_plan.status = 'APPROVED'" in sql
        assert "target_plan.planning_period = '2026-Q3'" in sql

    def test_scoped_on_the_plan_owner(self):
        target = uuid.uuid4()
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), target, "2026-Q3")
        assert "JOIN user_profile ON target_plan.user_id = user_profile.id" in sql
        assert f"user_profile.id = '{_uuid_literal(target)}'" in sql

    def test_last_visit_is_their_own_contact_activities_on_the_hospital(self):
        # D27/D28: visits, calls, meetings, emails -- not Notes -- and only by
        # the viewed person, whether logged on the hospital or on one of its
        # Opportunities (both carry the hospital's account_id).
        target = uuid.uuid4()
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), target, "2026-Q3")
        _assert_contact_types_come_from_the_table(sql)
        assert f"activity.user_id = '{_uuid_literal(target)}'" in sql
        assert "max(activity.activity_date)" in sql

    def test_next_action_is_their_earliest_open_one_on_the_hospital(self):
        # D29
        target = uuid.uuid4()
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), target, "2026-Q3")
        assert "min(reminder.due_date)" in sql
        assert "reminder.is_completed = false" in sql
        assert f"reminder.assigned_to_user_id = '{_uuid_literal(target)}'" in sql

    def test_carries_the_planned_visit_frequency(self):
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), uuid.uuid4(), "2026-Q3")
        assert "target_plan_account.visit_frequency" in sql

    def test_hospital_with_no_activity_still_listed(self):
        sql = _run("weekly_followup_planned_customers", _make_current_user("Admin"), uuid.uuid4(), "2026-Q3")
        assert sql.count("LEFT OUTER JOIN") >= 2

    def test_sales_staff_cannot_see_someone_else(self):
        current_user = _make_current_user("Sales Staff")
        sql = _run("weekly_followup_planned_customers", current_user, uuid.uuid4(), "2026-Q3")
        assert f"user_profile.id = '{_uuid_literal(current_user.id)}'" in sql


class TestProductPerformance:
    def test_admin_is_unrestricted(self):
        sql = _run("product_performance", _make_current_user("Admin"), "product")
        assert "user_profile.sbu_id" not in sql

    def test_group_by_product_groups_on_product_name(self):
        sql = _run("product_performance", _make_current_user("Admin"), "product")
        assert "product.name" in sql

    def test_group_by_sbu_groups_on_sbu_name(self):
        sql = _run("product_performance", _make_current_user("Admin"), "sbu")
        assert "sbu.name" in sql

    def test_group_by_brand_joins_brand_table(self):
        sql = _run("product_performance", _make_current_user("Admin"), "brand")
        assert "brand.name" in sql.lower()
        assert "product.brand_id = brand.id" in sql.lower() or "brand.id = product.brand_id" in sql.lower()

    def test_quantity_and_revenue_restricted_to_won(self):
        sql = _run("product_performance", _make_current_user("Admin"), "product")
        assert "'WON'" in sql
        assert "opportunity_item.quantity" in sql
        assert "opportunity_item.extended_value_lakhs" in sql

    def test_won_and_lost_counts_are_distinct_opportunity_counts(self):
        sql = _run("product_performance", _make_current_user("Admin"), "product")
        assert "'LOST'" in sql

    def test_sbu_manager_scoped(self):
        current_user = _make_current_user("SBU Manager")
        sql = _run("product_performance", current_user, "product")
        assert "user_profile.sbu_id" in sql
        assert _uuid_literal(current_user.sbu_id) in sql


class TestOpportunitiesOnHold:
    def test_restricted_to_on_hold_status(self):
        sql = _run("opportunities_on_hold", _make_current_user("Admin"))
        assert "'ON_HOLD'" in sql

    def test_days_on_hold_derived_from_audit_trail(self):
        sql = _run("opportunities_on_hold", _make_current_user("Admin"))
        assert "audit_log" in sql
        assert "opportunity.updated_at" in sql  # the fallback

    def test_hold_reason_is_outer_joined_not_required(self):
        # A held opportunity's hold_reason_id shouldn't ever be NULL in
        # practice (BR-OP gate requires it), but the join itself must stay
        # an outer join, not silently drop rows if it ever were.
        sql = _run("opportunities_on_hold", _make_current_user("Admin"))
        assert "left outer join hold_reason" in sql.lower()

    def test_sbu_manager_scoped(self):
        current_user = _make_current_user("SBU Manager")
        sql = _run("opportunities_on_hold", current_user)
        assert "user_profile.sbu_id" in sql
        assert _uuid_literal(current_user.sbu_id) in sql


class TestSalesHeadline:
    def test_restricted_to_won_or_lost(self):
        sql = _run("sales_headline", _make_current_user("Admin"))
        assert "'WON'" in sql
        assert "'LOST'" in sql

    def test_no_period_filter_when_not_given(self):
        sql = _run("sales_headline", _make_current_user("Admin"))
        assert "closed_at" not in sql

    def test_period_filter_applied_when_given(self):
        start = datetime(2026, 4, 1, tzinfo=UTC)
        end = datetime(2026, 7, 1, tzinfo=UTC)
        sql = _run("sales_headline", _make_current_user("Admin"), period_start=start, period_end=end)
        assert "opportunity.closed_at >=" in sql
        assert "opportunity.closed_at <" in sql

    def test_admin_is_unrestricted(self):
        sql = _run("sales_headline", _make_current_user("Admin"))
        assert "user_profile.sbu_id" not in sql

    def test_sbu_manager_scoped_to_own_sbu_and_self(self):
        current_user = _make_current_user("SBU Manager")
        sql = _run("sales_headline", current_user)
        assert "user_profile.sbu_id" in sql
        assert _uuid_literal(current_user.id) in sql


class TestSalesSummary:
    def test_group_by_rep_groups_on_display_name(self):
        sql = _run("sales_summary", _make_current_user("Admin"), "rep")
        assert "user_profile.display_name" in sql
        assert "'WON'" in sql
        assert "'LOST'" not in sql  # Sales Report's breakdown is Won-only, unlike the headline's win rate

    def test_group_by_product_uses_outer_join_and_trade_in_bucket(self):
        sql = _run("sales_summary", _make_current_user("Admin"), "product")
        assert "LEFT OUTER JOIN product ON" in sql
        assert "'trade-in'" in sql
        assert "'Trade-Ins / Returns'" in sql

    def test_group_by_brand_uses_outer_joins_and_trade_in_bucket(self):
        sql = _run("sales_summary", _make_current_user("Admin"), "brand")
        assert "brand.name" in sql
        assert "LEFT OUTER JOIN product ON" in sql
        assert "LEFT OUTER JOIN brand ON" in sql
        assert "'trade-in'" in sql
        assert "'Trade-Ins / Returns'" in sql

    def test_group_by_zone_does_not_join_product(self):
        sql = _run("sales_summary", _make_current_user("Admin"), "zone")
        assert "JOIN product ON" not in sql
        assert "JOIN brand ON" not in sql

    def test_line_items_stay_inner_joined(self):
        # Won requires product details, so Sales never needs the
        # Pipeline Report's "No products yet" handling.
        sql = _run("sales_summary", _make_current_user("Admin"), "brand")
        assert "LEFT OUTER JOIN opportunity_item" not in sql
        assert "JOIN opportunity_item ON" in sql

    def test_period_filter_applied_when_given(self):
        start = datetime(2026, 4, 1, tzinfo=UTC)
        end = datetime(2026, 7, 1, tzinfo=UTC)
        sql = _run(
            "sales_summary", _make_current_user("Admin"), "rep", period_start=start, period_end=end
        )
        assert "opportunity.closed_at >=" in sql
        assert "opportunity.closed_at <" in sql

    def test_sbu_and_zone_filters_applied(self):
        sbu_id, zone_id = uuid.uuid4(), uuid.uuid4()
        sql = _run(
            "sales_summary", _make_current_user("Admin"), "sbu", sbu_id=sbu_id, zone_id=zone_id
        )
        assert _uuid_literal(sbu_id) in sql
        assert _uuid_literal(zone_id) in sql
