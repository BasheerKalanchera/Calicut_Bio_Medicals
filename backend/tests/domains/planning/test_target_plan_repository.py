"""Unit tests for TargetPlanRepository's query construction. Exercised
against a mocked DB (no real SQL execution) -- the generated statement is
compiled to a SQL string and asserted against, mirroring
tests/domains/reporting/test_reporting_repository.py's pattern.
"""

import uuid
from datetime import datetime
from decimal import Decimal
from unittest.mock import MagicMock

from app.domains.planning.repository import BrandVendorTargetRepository, TargetPlanRepository

USER_ID = uuid.uuid4()
SBU_ID = uuid.uuid4()
APPROVER_ID = uuid.uuid4()
BRAND_ID = uuid.uuid4()


def _compiled(stmt) -> str:
    return str(stmt.compile(compile_kwargs={"literal_binds": True}))


def _uuid_literal(value: uuid.UUID) -> str:
    return value.hex


class TestListByUser:
    def test_filters_by_user_id(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = []

        repo.list_by_user(USER_ID)

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"target_plan.user_id = '{_uuid_literal(USER_ID)}'" in sql


class TestListPendingApprovalForApprover:
    def test_filters_by_manager_id_and_pending_status(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = []

        repo.list_pending_approval_for_approver(APPROVER_ID)

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"user_profile.manager_id = '{_uuid_literal(APPROVER_ID)}'" in sql
        assert "target_plan.status = 'PENDING_APPROVAL'" in sql
        assert "manager_id IS NULL" not in sql

    def test_include_orphaned_also_matches_managerless_owners(self):
        """The GM's own target (manager_id IS NULL) has to reach *someone's*
        approval queue -- Admin/GM's overlay-override queue is that someone,
        resolved 2026-09-17 (docs/Target-Planning-Code-Review-Findings-2026-
        09-17.md, finding discovered live: the button to approve it existed,
        but nothing ever listed it)."""
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = []

        repo.list_pending_approval_for_approver(APPROVER_ID, include_orphaned=True)

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"user_profile.manager_id = '{_uuid_literal(APPROVER_ID)}'" in sql
        assert "user_profile.manager_id IS NULL" in sql
        assert f"target_plan.user_id != '{_uuid_literal(APPROVER_ID)}'" in sql


class TestListBySbuAndPeriod:
    def test_filters_by_sbu_and_period_and_hides_other_peoples_drafts(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = []

        repo.list_by_sbu_and_period(SBU_ID, "2026-Q3", viewer_id=USER_ID)

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"target_plan.sbu_id = '{_uuid_literal(SBU_ID)}'" in sql
        assert "target_plan.planning_period = '2026-Q3'" in sql
        assert (
            f"target_plan.status != 'DRAFT' OR target_plan.user_id = '{_uuid_literal(USER_ID)}'" in sql
        )


class TestGetByUserSbuPeriod:
    def test_filters_by_all_three(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.first.return_value = None

        repo.get_by_user_sbu_period(USER_ID, SBU_ID, "2026-Q3")

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"target_plan.user_id = '{_uuid_literal(USER_ID)}'" in sql
        assert f"target_plan.sbu_id = '{_uuid_literal(SBU_ID)}'" in sql
        assert "target_plan.planning_period = '2026-Q3'" in sql


def _rows_db(rows):
    db = MagicMock()
    db.scalars.return_value.all.return_value = rows
    return db


class TestReplaceBrandSplits:
    """Diff-based save (Audit Trail Redesign step 2): only added, changed or
    dropped brands are written."""

    @staticmethod
    def _row(brand_id, amount):
        row = MagicMock()
        row.id = uuid.uuid4()
        row.brand_id = brand_id
        row.split_amount_lakhs = amount
        row.team_split_amount_lakhs = None
        return row

    @staticmethod
    def _plan():
        target_plan = MagicMock()
        target_plan.id = uuid.uuid4()
        return target_plan

    def test_unchanged_splits_write_nothing_but_still_expire(self):
        brand_a = uuid.uuid4()
        row = self._row(brand_a, Decimal("30"))
        repo = TargetPlanRepository(db=_rows_db([row]))
        target_plan = self._plan()

        repo.replace_brand_splits(target_plan, [(brand_a, Decimal("30.00"), None)], user_id=USER_ID)

        repo.db.execute.assert_not_called()
        repo.db.add.assert_not_called()
        assert row.split_amount_lakhs == Decimal("30")
        repo.db.expire.assert_called_once_with(target_plan, ["brand_splits"])

    def test_changed_amount_updates_in_place_and_stamps_updater(self):
        brand_a = uuid.uuid4()
        row = self._row(brand_a, Decimal("30"))
        repo = TargetPlanRepository(db=_rows_db([row]))

        repo.replace_brand_splits(self._plan(), [(brand_a, Decimal("45"), None)], user_id=USER_ID)

        assert row.split_amount_lakhs == Decimal("45")
        assert row.updated_by == USER_ID
        repo.db.execute.assert_not_called()
        repo.db.add.assert_not_called()
        repo.db.flush.assert_called_once()

    def test_a_changed_my_team_part_alone_is_saved(self):
        brand_a = uuid.uuid4()
        row = self._row(brand_a, Decimal("30"))
        repo = TargetPlanRepository(db=_rows_db([row]))

        repo.replace_brand_splits(self._plan(), [(brand_a, Decimal("30"), Decimal("12"))], user_id=USER_ID)

        assert row.team_split_amount_lakhs == Decimal("12")
        assert row.updated_by == USER_ID

    def test_adds_new_and_drops_removed_brand_only(self):
        brand_a, brand_b = uuid.uuid4(), uuid.uuid4()
        row_a = self._row(brand_a, Decimal("30"))
        repo = TargetPlanRepository(db=_rows_db([row_a]))
        target_plan = self._plan()

        repo.replace_brand_splits(target_plan, [(brand_b, Decimal("20"), None)], user_id=USER_ID)

        sql = _compiled(repo.db.execute.call_args[0][0])
        assert _uuid_literal(row_a.id) in sql
        added = repo.db.add.call_args[0][0]
        assert (added.target_plan_id, added.brand_id) == (target_plan.id, brand_b)
        assert (added.created_by, added.updated_by) == (USER_ID, USER_ID)
        repo.db.flush.assert_called_once()

    def test_expires_brand_splits_after_the_bulk_delete(self):
        """The Core DELETE bypasses the ORM identity map, so the plan's loaded
        `brand_splits` collection must be expired after the flush or the
        response would still show the dropped brand."""
        brand_a = uuid.uuid4()
        repo = TargetPlanRepository(db=_rows_db([self._row(brand_a, Decimal("30"))]))
        target_plan = self._plan()

        repo.replace_brand_splits(target_plan, [], user_id=USER_ID)

        names = [c[0] for c in repo.db.method_calls]
        assert names.index("flush") < names.index("expire")
        repo.db.expire.assert_called_once_with(target_plan, ["brand_splits"])


class TestGetBrandRollups:
    def test_sums_splits_per_brand_for_period_in_one_query(self):
        """One GROUP BY for every brand at once -- not a query per brand
        (/code-review 2026-09-23)."""
        other_brand_id = uuid.uuid4()
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.execute.return_value.all.return_value = [(BRAND_ID, Decimal("50"))]

        totals = repo.get_brand_rollups([BRAND_ID, other_brand_id], "2026-Q3")

        stmt = repo.db.execute.call_args[0][0]
        sql = _compiled(stmt)
        expected_in_clause = f"brand_id IN ('{_uuid_literal(BRAND_ID)}', '{_uuid_literal(other_brand_id)}')"
        assert expected_in_clause in sql
        assert "target_plan.planning_period = '2026-Q3'" in sql
        # Target Plan Fixes D10: only waiting and approved plans count -- not
        # a draft, and not a rejected plan.
        assert "target_plan.status IN ('PENDING_APPROVAL', 'APPROVED')" in sql
        assert "'REJECTED'" not in sql and "'DRAFT'" not in sql
        assert totals == {BRAND_ID: Decimal("50")}

    def test_brand_with_no_splits_is_absent_from_the_result(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.execute.return_value.all.return_value = []

        totals = repo.get_brand_rollups([BRAND_ID], "2026-Q3")

        assert totals == {}


class TestWonByBrand:
    def test_one_query_by_closed_date_without_the_credit_split(self):
        """A shared Opportunity counts once at full value (D20): the query
        never joins the shares, so nothing can multiply or split its lines."""
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.execute.return_value.all.return_value = [(BRAND_ID, Decimal("120"))]

        totals = repo.won_by_brand([BRAND_ID], datetime(2026, 10, 1), datetime(2027, 1, 1))

        sql = _compiled(repo.db.execute.call_args[0][0])
        assert "split" not in sql
        assert "opportunity_status.status_code = 'WON'" in sql
        assert "opportunity.closed_at >= '2026-10-01 00:00:00'" in sql
        assert "opportunity.closed_at < '2027-01-01 00:00:00'" in sql
        assert "GROUP BY product.brand_id" in sql
        assert totals == {BRAND_ID: Decimal("120")}


class TestHasDirectReports:
    def test_asks_for_one_active_report_in_the_sbu(self):
        manager_id = uuid.uuid4()
        sbu_id = uuid.uuid4()
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.first.return_value = uuid.uuid4()

        assert repo.has_direct_reports(manager_id, sbu_id) is True

        sql = _compiled(repo.db.scalars.call_args[0][0])
        assert f"user_profile.manager_id = '{_uuid_literal(manager_id)}'" in sql
        assert f"user_profile.sbu_id = '{_uuid_literal(sbu_id)}'" in sql
        assert "user_profile.is_active IS NOT false" in sql
        assert "LIMIT 1" in sql.upper()

    def test_nobody_reporting_gives_false(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.first.return_value = None

        assert repo.has_direct_reports(uuid.uuid4(), uuid.uuid4()) is False


class TestBrandVendorTargetRepository:
    def test_get_by_brand_period_filters_by_both(self):
        repo = BrandVendorTargetRepository(db=MagicMock())
        repo.db.scalars.return_value.first.return_value = None

        repo.get_by_brand_period(BRAND_ID, "2026-Q3")

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert f"brand_vendor_target.brand_id = '{_uuid_literal(BRAND_ID)}'" in sql
        assert "brand_vendor_target.planning_period = '2026-Q3'" in sql

    def test_list_by_period_filters_by_period_only(self):
        repo = BrandVendorTargetRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = []

        repo.list_by_period("2026-Q3")

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert "brand_vendor_target.planning_period = '2026-Q3'" in sql


class TestReplaceAccounts:
    """Diff-based save, matched by hospital."""

    @staticmethod
    def _row(account_id, amount="30", freq="WEEKLY", objective=None):
        row = MagicMock()
        row.id = uuid.uuid4()
        row.account_id = account_id
        row.planned_amount_lakhs = Decimal(amount)
        row.visit_frequency = freq
        row.strategic_objective = objective
        return row

    @staticmethod
    def _plan():
        target_plan = MagicMock()
        target_plan.id = uuid.uuid4()
        return target_plan

    def test_unchanged_hospitals_write_nothing_but_still_expire(self):
        acc_a = uuid.uuid4()
        repo = TargetPlanRepository(db=_rows_db([self._row(acc_a)]))
        target_plan = self._plan()

        repo.replace_accounts(
            target_plan, [(acc_a, Decimal("30.00"), "WEEKLY", None)], user_id=USER_ID
        )

        repo.db.execute.assert_not_called()
        repo.db.add.assert_not_called()
        repo.db.expire.assert_called_once_with(target_plan, ["accounts"])

    def test_changed_hospital_updates_in_place_and_stamps_updater(self):
        acc_a = uuid.uuid4()
        row = self._row(acc_a)
        repo = TargetPlanRepository(db=_rows_db([row]))

        repo.replace_accounts(
            self._plan(), [(acc_a, Decimal("30"), "MONTHLY", "Visits only")], user_id=USER_ID
        )

        assert (row.visit_frequency, row.strategic_objective) == ("MONTHLY", "Visits only")
        assert row.updated_by == USER_ID
        repo.db.execute.assert_not_called()
        repo.db.add.assert_not_called()

    def test_adds_new_and_drops_removed_hospital_only(self):
        acc_a, acc_b = uuid.uuid4(), uuid.uuid4()
        row_a = self._row(acc_a)
        repo = TargetPlanRepository(db=_rows_db([row_a]))
        target_plan = self._plan()

        repo.replace_accounts(
            target_plan, [(acc_b, Decimal("0"), "MONTHLY", "Visits only")], user_id=USER_ID
        )

        assert _uuid_literal(row_a.id) in _compiled(repo.db.execute.call_args[0][0])
        added = repo.db.add.call_args[0][0]
        assert added.account_id == acc_b
        assert (added.created_by, added.updated_by) == (USER_ID, USER_ID)
        repo.db.flush.assert_called_once()
        repo.db.expire.assert_called_once_with(target_plan, ["accounts"])


class TestAccountIdsOutsideZones:
    def test_returns_ids_not_under_any_zone(self):
        inside, outside = uuid.uuid4(), uuid.uuid4()
        zone_id = uuid.uuid4()
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.all.return_value = [inside]

        result = repo.account_ids_outside_zones([inside, outside], [zone_id])

        stmt = repo.db.scalars.call_args[0][0]
        sql = _compiled(stmt)
        assert "zone_closure.ancestor_zone_id IN" in sql
        assert zone_id.hex in sql
        assert result == {outside}


class TestListEligibleAccounts:
    def test_empty_territory_returns_nothing_without_querying(self):
        repo = TargetPlanRepository(db=MagicMock())

        assert repo.list_eligible_accounts(search=None, zone_ids=[]) == []
        repo.db.scalars.assert_not_called()

    def test_unrestricted_has_no_zone_filter(self):
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.unique.return_value.all.return_value = []

        repo.list_eligible_accounts(search="shifa", zone_ids=None)

        sql = _compiled(repo.db.scalars.call_args[0][0])
        assert "zone_closure" not in sql
        assert "lower(account.name) LIKE lower('%shifa%')" in sql

    def test_restricted_filters_by_zone_closure(self):
        zone_id = uuid.uuid4()
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.scalars.return_value.unique.return_value.all.return_value = []

        repo.list_eligible_accounts(search=None, zone_ids=[zone_id])

        sql = _compiled(repo.db.scalars.call_args[0][0])
        assert "zone_closure.ancestor_zone_id IN" in sql
        assert zone_id.hex in sql


class TestFindOverlaps:
    def test_no_accounts_skips_the_query(self):
        repo = TargetPlanRepository(db=MagicMock())

        assert repo.find_overlaps([], SBU_ID, "2026-Q3") == []
        repo.db.execute.assert_not_called()

    def test_calls_the_security_definer_function(self):
        account_id = uuid.uuid4()
        row = MagicMock(account_id=account_id, display_name="Anil")
        repo = TargetPlanRepository(db=MagicMock())
        repo.db.execute.return_value.all.return_value = [row]

        result = repo.find_overlaps([account_id], SBU_ID, "2026-Q3")

        sql_text, params = repo.db.execute.call_args[0]
        assert "cabio_app_plan_overlap" in str(sql_text)
        assert params == {"ids": [str(account_id)], "sbu_id": str(SBU_ID), "period": "2026-Q3"}
        assert result == [(account_id, "Anil")]
