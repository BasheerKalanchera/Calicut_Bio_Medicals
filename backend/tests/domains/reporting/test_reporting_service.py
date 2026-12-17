"""
ReportingService.overdue_actions's team-rollup gate -- the one piece of real
business logic in this domain's service layer (everything else is a thin
pass-through to ReportingRepository). Resolved 2026-08-25,
Insights-Dashboard-Implementation-Plan.md Open questions §3: an individual
contributor (no TEAM_SCOPE_BUILDERS entry, not unrestricted) already sees
their own overdue count on the login bell, so this tile is empty for them --
not a 403, just nothing to add.
"""

import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.periods import IST
from app.domains.organization.models import UserProfile
from app.domains.reporting.repository import ReportingRepository
from app.domains.reporting.service import ReportingService


def _make_current_user(role_name: str) -> MagicMock:
    user = MagicMock(spec=UserProfile)
    user.id = uuid.uuid4()
    role = MagicMock()
    role.role_name = role_name
    user.role = role
    return user


class TestOverdueActionsTeamGate:
    def test_sales_staff_gets_empty_result_without_querying(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        service = ReportingService(repository=mock_repo)

        result = service.overdue_actions(_make_current_user("Sales Staff"))

        assert result.rows == []
        assert result.total_overdue == 0
        mock_repo.overdue_actions.assert_not_called()

    def test_sbu_manager_gets_real_query(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.overdue_actions.return_value = []
        service = ReportingService(repository=mock_repo)

        service.overdue_actions(_make_current_user("SBU Manager"))

        mock_repo.overdue_actions.assert_called_once()

    def test_admin_gets_real_query(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.overdue_actions.return_value = []
        service = ReportingService(repository=mock_repo)

        service.overdue_actions(_make_current_user("Admin"))

        mock_repo.overdue_actions.assert_called_once()

    def test_total_overdue_sums_across_rows(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.overdue_actions.return_value = [
            SimpleNamespace(user_id=uuid.uuid4(), display_name="Rep One", is_active=True, overdue_count=3),
            SimpleNamespace(user_id=uuid.uuid4(), display_name="Rep Two", is_active=True, overdue_count=5),
        ]
        mock_repo.past_closing_by_owner.return_value = []
        service = ReportingService(repository=mock_repo)

        result = service.overdue_actions(_make_current_user("Admin"))

        assert result.total_overdue == 8


class TestOverduePastClosingDate:
    """D5/D11: each person's Opportunities past their closing date sit beside
    their overdue Next Actions; someone with neither is not listed."""

    @staticmethod
    def _service(overdue, past_closing):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.overdue_actions.return_value = overdue
        mock_repo.past_closing_by_owner.return_value = past_closing
        return ReportingService(repository=mock_repo), mock_repo

    def test_both_counts_land_on_the_same_person(self):
        asha = uuid.uuid4()
        service, _ = self._service(
            [SimpleNamespace(user_id=asha, display_name="Asha", is_active=True, overdue_count=2)],
            [
                SimpleNamespace(
                    user_id=asha,
                    display_name="Asha",
                    is_active=True,
                    past_closing_count=3,
                    past_closing_value_lakhs=42.5,
                )
            ],
        )

        (row,) = service.overdue_actions(_make_current_user("Admin")).rows

        assert (row.overdue_count, row.past_closing_count, row.past_closing_value_lakhs) == (2, 3, Decimal("42.5"))

    def test_person_with_only_past_closing_opportunities_is_listed(self):
        bindu = uuid.uuid4()
        past = SimpleNamespace(
            user_id=bindu, display_name="Bindu", is_active=True, past_closing_count=1, past_closing_value_lakhs=10
        )
        service, _ = self._service([], [past])

        result = service.overdue_actions(_make_current_user("Admin"))

        assert [(r.display_name, r.overdue_count, r.past_closing_count) for r in result.rows] == [("Bindu", 0, 1)]
        assert result.total_overdue == 0  # still only counts overdue Next Actions

    def test_person_with_only_overdue_next_actions_has_zero_past_closing(self):
        vivek = uuid.uuid4()
        service, _ = self._service(
            [SimpleNamespace(user_id=vivek, display_name="Vivek", is_active=True, overdue_count=4)], []
        )

        (row,) = service.overdue_actions(_make_current_user("Admin")).rows

        assert (row.past_closing_count, row.past_closing_value_lakhs) == (0, Decimal(0))

    def test_person_with_neither_is_not_listed(self):
        nisha = uuid.uuid4()
        service, _ = self._service(
            [SimpleNamespace(user_id=nisha, display_name="Nisha", is_active=True, overdue_count=0)],
            [
                SimpleNamespace(
                    user_id=nisha,
                    display_name="Nisha",
                    is_active=True,
                    past_closing_count=0,
                    past_closing_value_lakhs=0,
                )
            ],
        )

        assert service.overdue_actions(_make_current_user("Admin")).rows == []

    def test_rows_run_most_overdue_first_then_most_past_closing_then_name(self):
        a, b, c = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
        service, _ = self._service(
            [
                SimpleNamespace(user_id=a, display_name="Asha", is_active=True, overdue_count=1),
                SimpleNamespace(user_id=b, display_name="Bindu", is_active=True, overdue_count=1),
                SimpleNamespace(user_id=c, display_name="Chitra", is_active=True, overdue_count=5),
            ],
            [
                SimpleNamespace(
                    user_id=b, display_name="Bindu", is_active=True, past_closing_count=2, past_closing_value_lakhs=1
                )
            ],
        )

        result = service.overdue_actions(_make_current_user("Admin"))

        assert [r.display_name for r in result.rows] == ["Chitra", "Bindu", "Asha"]

    def test_inactive_account_stays_listed_with_its_flag(self):
        # Switched-off account with overdue Next Actions: listed, flagged.
        gone = uuid.uuid4()
        service, _ = self._service(
            [SimpleNamespace(user_id=gone, display_name="Test - Area Manager", is_active=False, overdue_count=2)], []
        )

        (row,) = service.overdue_actions(_make_current_user("Admin")).rows

        assert (row.display_name, row.is_active, row.overdue_count) == ("Test - Area Manager", False, 2)

    def test_inactive_account_only_in_past_closing_query_keeps_its_flag(self):
        # Appears only in the second query: the flag must come from there.
        gone = uuid.uuid4()
        past = SimpleNamespace(
            user_id=gone, display_name="Left Company", is_active=False, past_closing_count=1, past_closing_value_lakhs=5
        )
        service, _ = self._service([], [past])

        (row,) = service.overdue_actions(_make_current_user("Admin")).rows

        assert (row.is_active, row.overdue_count, row.past_closing_count) == (False, 0, 1)

    def test_sales_staff_do_not_query_past_closing(self):
        service, mock_repo = self._service([], [])

        service.overdue_actions(_make_current_user("Sales Staff"))

        mock_repo.past_closing_by_owner.assert_not_called()


class TestSalesHeadlineDerivedFields:
    """win_rate and avg_opportunity_size_lakhs are computed here, not in SQL --
    the repository only ever hands back the raw won_count/lost_count/
    revenue_lakhs it can aggregate safely."""

    def test_win_rate_and_avg_opportunity_size(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.sales_headline.return_value = MagicMock(
            revenue_lakhs=Decimal("100.00"), won_count=4, lost_count=1
        )
        service = ReportingService(repository=mock_repo)

        result = service.sales_headline(_make_current_user("Admin"))

        assert result.win_rate == Decimal("0.8")  # 4 won / (4 won + 1 lost)
        assert result.avg_opportunity_size_lakhs == Decimal("25.00")  # 100.00 / 4

    def test_no_closed_deals_does_not_divide_by_zero(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.sales_headline.return_value = MagicMock(
            revenue_lakhs=Decimal("0"), won_count=0, lost_count=0
        )
        service = ReportingService(repository=mock_repo)

        result = service.sales_headline(_make_current_user("Admin"))

        assert result.win_rate == Decimal(0)
        assert result.avg_opportunity_size_lakhs == Decimal(0)

    def test_all_lost_no_wins(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.sales_headline.return_value = MagicMock(
            revenue_lakhs=Decimal("0"), won_count=0, lost_count=3
        )
        service = ReportingService(repository=mock_repo)

        result = service.sales_headline(_make_current_user("Admin"))

        assert result.win_rate == Decimal(0)
        assert result.avg_opportunity_size_lakhs == Decimal(0)


# --- Zone tree (docs/Zone-Tree-In-Reports-Implementation-Plan.md) ---------


_KERALA, _NORTH, _SOUTH, _MALAPPURAM, _KANNUR, _ERNAKULAM, _KARNATAKA, _BANGALORE, _EMPTY = (
    uuid.uuid4() for _ in range(9)
)
_ZONES = [
    SimpleNamespace(id=_KERALA, name="Kerala", parent_zone_id=None),
    SimpleNamespace(id=_NORTH, name="North Kerala", parent_zone_id=_KERALA),
    SimpleNamespace(id=_SOUTH, name="South Kerala", parent_zone_id=_KERALA),
    SimpleNamespace(id=_MALAPPURAM, name="Malappuram", parent_zone_id=_NORTH),
    SimpleNamespace(id=_KANNUR, name="Kannur", parent_zone_id=_NORTH),
    SimpleNamespace(id=_ERNAKULAM, name="Ernakulam", parent_zone_id=_SOUTH),
    SimpleNamespace(id=_KARNATAKA, name="Karnataka", parent_zone_id=None),
    SimpleNamespace(id=_BANGALORE, name="Bangalore", parent_zone_id=_KARNATAKA),
    SimpleNamespace(id=_EMPTY, name="Cluster 1", parent_zone_id=_BANGALORE),
]


def _prow(zone_id, count, value):
    v = Decimal(value)
    return SimpleNamespace(
        group_id=str(zone_id), group_name="(ignored)", opportunity_count=count,
        total_value_lakhs=v, unweighted_forecast_lakhs=v, weighted_forecast_lakhs=v / 2,
    )


def _pipeline_zone_rows(repo_rows):
    mock_repo = MagicMock(spec=ReportingRepository)
    mock_repo.pipeline_summary.return_value = list(repo_rows)
    mock_repo.zone_tree.return_value = _ZONES
    service = ReportingService(repository=mock_repo)
    return service.pipeline_summary(_make_current_user("Admin"), "zone").rows


class TestZoneTree:
    # Mirrors Dev's shape on 2026-09-27: deals tagged to North/South Kerala
    # directly as well as to districts; Bangalore's deals all direct.
    REPO_ROWS = (
        _prow(_NORTH, 24, "263"), _prow(_MALAPPURAM, 10, "129"), _prow(_KANNUR, 1, "5"),
        _prow(_SOUTH, 2, "24"), _prow(_ERNAKULAM, 5, "7"), _prow(_BANGALORE, 6, "79"),
    )

    def _as_tuples(self, rows):
        return [(r.depth, r.group_name, r.opportunity_count, r.total_value_lakhs, bool(r.zone_exact)) for r in rows]

    def test_rolls_up_and_orders_as_a_tree(self):
        rows = _pipeline_zone_rows(self.REPO_ROWS)
        assert self._as_tuples(rows) == [
            (0, "Karnataka", 6, Decimal("79"), False),
            (1, "Bangalore", 6, Decimal("79"), False),
            (0, "Kerala", 42, Decimal("428"), False),
            (1, "North Kerala", 35, Decimal("397"), False),
            (2, "Kannur", 1, Decimal("5"), False),
            (2, "Malappuram", 10, Decimal("129"), False),
            (2, "North Kerala (not in a sub-zone)", 24, Decimal("263"), True),
            (1, "South Kerala", 7, Decimal("31"), False),
            (2, "Ernakulam", 5, Decimal("7"), False),
            (2, "South Kerala (not in a sub-zone)", 2, Decimal("24"), True),
        ]

    def test_top_level_rows_add_up_to_the_whole(self):
        rows = _pipeline_zone_rows(self.REPO_ROWS)
        top = [r for r in rows if r.depth == 0]
        assert sum(r.opportunity_count for r in top) == 48
        assert sum(r.total_value_lakhs for r in top) == Decimal("507")
        assert sum(r.weighted_forecast_lakhs for r in top) == Decimal("253.5")

    def test_not_in_sub_zone_row_keeps_the_zone_id_for_an_exact_drill(self):
        rows = _pipeline_zone_rows(self.REPO_ROWS)
        exact = [r for r in rows if r.zone_exact]
        assert {r.group_id for r in exact} == {str(_NORTH), str(_SOUTH)}

    def test_no_not_in_sub_zone_row_when_all_deals_are_direct(self):
        # Bangalore has a sub-zone (Cluster 1) but no deals there.
        rows = _pipeline_zone_rows(self.REPO_ROWS)
        assert not any(r.group_name.startswith("Bangalore (") for r in rows)
        assert not any(r.group_name == "Cluster 1" for r in rows)

    def test_other_breakdowns_untouched(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.pipeline_summary.return_value = []
        ReportingService(repository=mock_repo).pipeline_summary(_make_current_user("Admin"), "stage")
        mock_repo.zone_tree.assert_not_called()

    def test_sales_summary_rolls_up_won_count_and_revenue(self):
        mock_repo = MagicMock(spec=ReportingRepository)
        mock_repo.sales_summary.return_value = [
            SimpleNamespace(group_id=str(_NORTH), group_name="x", revenue_lakhs=Decimal("4"), won_count=1),
        ]
        mock_repo.zone_tree.return_value = _ZONES
        rows = ReportingService(repository=mock_repo).sales_summary(_make_current_user("Admin"), "zone").rows
        assert [(r.depth, r.group_name, r.won_count, r.revenue_lakhs) for r in rows] == [
            (0, "Kerala", 1, Decimal("4")),
            (1, "North Kerala", 1, Decimal("4")),
        ]


# --- My Work (docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md) ---

_WED = date(2026, 10, 28)  # a Wednesday; its week ends Sunday 1 Nov


def _opp(**overrides):
    row = dict(
        opportunity_id=uuid.uuid4(), opportunity_name="SonoScape P60", account_id=uuid.uuid4(),
        account_name="Baby Memorial Hospital", owner_id=uuid.uuid4(), owner_name="Rep One",
        stage_name="Demo", win_probability=Decimal(40), value_lakhs=Decimal(10), is_high_priority=False,
        expected_closure_date=None, last_contact_date=datetime(2026, 10, 20, 10, tzinfo=UTC),
        days_since_contact=8, status_code="ACTIVE",
    )
    row.update(overrides)
    return SimpleNamespace(**row)


def _action(due: datetime, **overrides):
    # A Reminder as the Next Actions screen loads it (D26: same shape).
    rep = SimpleNamespace(id=uuid.uuid4(), display_name="Rep One")
    activity = SimpleNamespace(
        id=uuid.uuid4(), activity_type="CALL", activity_type_label="Call", activity_date=due, notes=None,
        outcome_notes=None,
        account=None, opportunity=None, user=rep, created_by_user=None,
    )
    row = dict(
        id=uuid.uuid4(), activity_id=activity.id, assigned_to_user_id=rep.id, due_date=due,
        reminder_text="Call the radiologist", is_completed=False, created_at=due, updated_at=due,
        assigned_to_user=rep, activity=activity, closing_activity=None,
    )
    row.update(overrides)
    return SimpleNamespace(**row)


def _hospital(name="Baby Memorial Hospital", last_visit=None, next_action=None, account_id=None,
              frequency="MONTHLY"):
    return SimpleNamespace(
        account_id=account_id or uuid.uuid4(), account_name=name, last_visit_date=last_visit,
        next_action_due=next_action, visit_frequency=frequency,
    )


def _followup(opps=(), actions=(), user=None, today=_WED, hospitals=(), **kwargs):
    mock_repo = MagicMock(spec=ReportingRepository)
    mock_repo.weekly_followup_opportunities.return_value = list(opps)
    mock_repo.weekly_followup_next_actions.return_value = list(actions)
    mock_repo.weekly_followup_planned_customers.return_value = list(hospitals)
    service = ReportingService(repository=mock_repo)
    result = service.weekly_followup(user or _make_current_user("Sales Staff"), today=today, **kwargs)
    return result, mock_repo


class TestWeeklyFollowup:
    def test_defaults_to_viewer(self):
        user = _make_current_user("Sales Staff")
        result, repo = _followup(user=user)
        assert result.user_id == user.id
        repo.weekly_followup_opportunities.assert_called_once_with(user, user.id)

    def test_manager_picks_one_rep(self):
        manager, rep_id = _make_current_user("Area Manager"), uuid.uuid4()
        result, repo = _followup(user=manager, user_id=rep_id)
        assert result.user_id == rep_id
        repo.weekly_followup_opportunities.assert_called_once_with(manager, rep_id)

    def test_week_runs_to_sunday_end_india_time(self):
        sunday_night = _action(datetime(2026, 11, 1, 23, 59, tzinfo=IST))
        monday = _action(datetime(2026, 11, 2, 0, 0, tzinfo=IST))
        result, _ = _followup(actions=[sunday_night, monday])
        assert result.week_end == date(2026, 11, 1)
        assert [a.id for a in result.next_actions_this_week.rows] == [sunday_night.id]
        assert [a.id for a in result.next_actions_later.rows] == [monday.id]
        assert result.next_actions_later.count == 1

    def test_all_is_highest_chance_then_value_with_on_hold_last(self):
        held = _opp(win_probability=Decimal(90), status_code="ON_HOLD")
        held_low = _opp(win_probability=Decimal(20), status_code="ON_HOLD")
        small = _opp(win_probability=Decimal(60), value_lakhs=Decimal(5))
        big = _opp(win_probability=Decimal(60), value_lakhs=Decimal(50))
        low = _opp(win_probability=Decimal(10))
        result, _ = _followup([held_low, low, held, small, big])
        assert [r.opportunity_id for r in result.all_opportunities.rows] == [
            o.opportunity_id for o in (big, small, low, held, held_low)
        ]
        assert result.all_opportunities.count == 5
        assert result.all_opportunities.rows[-1].status_code == "ON_HOLD"

    def test_on_hold_is_in_no_other_list(self):
        held = _opp(
            status_code="ON_HOLD", is_high_priority=True, win_probability=Decimal(90),
            expected_closure_date=date(2026, 10, 1), days_since_contact=60,
        )
        result, _ = _followup([held])
        assert result.all_opportunities.count == 1
        assert result.high_priority.count == result.closing_date_passed.count == result.not_visited.count == 0

    def test_sunday_is_its_own_week_end(self):
        result, _ = _followup(today=date(2026, 11, 1))
        assert result.week_end == date(2026, 11, 1)

    def test_high_priority_or_70_percent(self):
        flagged = _opp(is_high_priority=True, win_probability=Decimal(30))
        likely = _opp(win_probability=Decimal(70))
        neither = _opp(win_probability=Decimal(69))
        result, _ = _followup([flagged, likely, neither])
        # Highest chance first.
        assert [r.opportunity_id for r in result.high_priority.rows] == [likely.opportunity_id, flagged.opportunity_id]

    def test_high_priority_ties_broken_by_value(self):
        small = _opp(win_probability=Decimal(80), value_lakhs=Decimal(5))
        big = _opp(win_probability=Decimal(80), value_lakhs=Decimal(50))
        result, _ = _followup([small, big])
        assert [r.opportunity_id for r in result.high_priority.rows] == [big.opportunity_id, small.opportunity_id]

    def test_closing_date_passed_strictly_before_today_oldest_first(self):
        due_today = _opp(expected_closure_date=_WED)
        recent = _opp(expected_closure_date=date(2026, 10, 20))
        old = _opp(expected_closure_date=date(2026, 9, 1))
        no_date = _opp(expected_closure_date=None)
        result, _ = _followup([due_today, recent, old, no_date])
        rows = result.closing_date_passed.rows
        assert [r.opportunity_id for r in rows] == [old.opportunity_id, recent.opportunity_id]
        assert [r.days_past_closing for r in rows] == [57, 8]

    def test_not_visited_n_days_or_more_most_idle_first(self):
        exactly = _opp(days_since_contact=30)
        longer = _opp(days_since_contact=95)
        short = _opp(days_since_contact=29)
        result, _ = _followup([exactly, longer, short])
        assert [r.opportunity_id for r in result.not_visited.rows] == [longer.opportunity_id, exactly.opportunity_id]
        assert result.idle_days == 30

    def test_idle_days_changes_the_cut(self):
        result, _ = _followup([_opp(days_since_contact=10)], idle_days=7)
        assert result.not_visited.count == 1

    def test_one_opportunity_can_sit_in_several_lists(self):
        opp = _opp(win_probability=Decimal(90), expected_closure_date=date(2026, 10, 1), days_since_contact=60)
        result, _ = _followup([opp])
        assert result.high_priority.count == result.closing_date_passed.count == result.not_visited.count == 1

    def test_each_list_has_its_own_count_and_value(self):
        result, _ = _followup([
            _opp(win_probability=Decimal(75), value_lakhs=Decimal("12.50")),
            _opp(win_probability=Decimal(90), value_lakhs=Decimal("-2.00")),
            _opp(),
        ])
        assert result.high_priority.count == 2
        assert result.high_priority.value_lakhs == Decimal("10.50")
        assert result.not_visited.count == 0
        assert result.not_visited.value_lakhs == Decimal(0)

    def test_next_actions_split_at_end_of_today_india_time(self):
        last_week = _action(datetime(2026, 10, 21, 9, tzinfo=IST))
        late_today = _action(datetime(2026, 10, 28, 23, 30, tzinfo=IST))
        tomorrow = _action(datetime(2026, 10, 29, 0, 0, tzinfo=IST))
        sunday = _action(datetime(2026, 11, 1, 18, tzinfo=IST))
        result, _ = _followup(actions=[last_week, late_today, tomorrow, sunday])
        overdue_ids = [a.id for a in result.overdue_next_actions.rows]
        week_ids = [a.id for a in result.next_actions_this_week.rows]
        assert overdue_ids == [last_week.id, late_today.id]
        assert week_ids == [tomorrow.id, sunday.id]
        assert result.overdue_next_actions.count == result.next_actions_this_week.count == 2

    def test_next_actions_carry_the_close_forms_details(self):
        # D26: the close form needs the creating activity's hospital and
        # Opportunity, and the assignee.
        action = _action(datetime(2026, 10, 27, 9, tzinfo=IST))
        action.activity.account = SimpleNamespace(id=uuid.uuid4(), name="Baby Memorial Hospital")
        action.activity.opportunity = SimpleNamespace(id=uuid.uuid4(), name="SonoScape P40")
        result, _ = _followup(actions=[action])
        row = result.overdue_next_actions.rows[0]
        assert row.activity.account.name == "Baby Memorial Hospital"
        assert row.activity.opportunity.name == "SonoScape P40"
        assert row.assigned_to_user.display_name == "Rep One"


class TestWeeklyFollowupPlannedHospitals:
    def test_asks_for_the_quarter_today_falls_in(self):
        user = _make_current_user("Sales Staff")
        result, repo = _followup(user=user)  # Wed 28 Oct 2026 = FY 2026-27 Q3
        assert result.planning_period == "2026-Q3"
        repo.weekly_followup_planned_customers.assert_called_once_with(user, user.id, "2026-Q3")

    def test_manager_picks_one_rep(self):
        manager, rep_id = _make_current_user("Area Manager"), uuid.uuid4()
        _, repo = _followup(user=manager, user_id=rep_id)
        repo.weekly_followup_planned_customers.assert_called_once_with(manager, rep_id, "2026-Q3")

    def test_never_visited_first_then_longest_since_visit(self):
        # None of the three is behind plan, so only the visit dates order them.
        recent = _hospital("Aster Medcity", last_visit=datetime(2026, 10, 25, 10, tzinfo=UTC))
        older = _hospital("Baby Memorial Hospital", last_visit=datetime(2026, 10, 2, 10, tzinfo=UTC))
        never = _hospital("Meitra Hospital")
        result, _ = _followup(hospitals=[recent, older, never])
        assert [r.account_name for r in result.planned_customers.rows] == [
            "Meitra Hospital", "Baby Memorial Hospital", "Aster Medcity",
        ]
        assert result.planned_customers.count == 3

    def test_same_hospital_on_two_plans_listed_once(self):
        # A rep on an Imaging and a Critical Care plan can plan the same hospital in both.
        shared_id = uuid.uuid4()
        first = _hospital(account_id=shared_id, last_visit=datetime(2026, 10, 20, 10, tzinfo=UTC))
        second = _hospital(account_id=shared_id, last_visit=datetime(2026, 10, 20, 10, tzinfo=UTC))
        result, _ = _followup(hospitals=[first, second])
        assert result.planned_customers.count == 1

    def test_next_action_due_passes_through(self):
        due = datetime(2026, 10, 30, 9, tzinfo=IST)
        result, _ = _followup(hospitals=[_hospital(next_action=due)])
        assert result.planned_customers.rows[0].next_action_due == due
        assert result.planned_customers.rows[0].last_visit_date is None

    def test_no_plan_gives_an_empty_list(self):
        result, _ = _followup()
        assert result.planned_customers.count == 0
        assert result.planned_customers.rows == []


def _behind(frequency, days_ago):
    visit = datetime(2026, 10, 28, 10, tzinfo=IST) - timedelta(days=days_ago)
    result, _ = _followup(hospitals=[_hospital(frequency=frequency, last_visit=visit)])
    return result.planned_customers.rows[0].behind_plan


class TestWeeklyFollowupBehindPlan:
    @pytest.mark.parametrize(
        ("frequency", "allowed"), [("WEEKLY", 7), ("BI_WEEKLY", 14), ("MONTHLY", 31), ("QUARTERLY", 92)]
    )
    def test_behind_only_after_the_last_allowed_day(self, frequency, allowed):
        assert _behind(frequency, allowed) is False
        assert _behind(frequency, allowed + 1) is True

    def test_as_needed_is_never_behind(self):
        assert _behind("AS_NEEDED", 1000) is False
        result, _ = _followup(hospitals=[_hospital(frequency="AS_NEEDED")])
        assert result.planned_customers.rows[0].behind_plan is False

    def test_never_visited_counts_from_the_first_day_of_the_quarter(self):
        # 1 Oct + 31 days = 1 Nov (still in plan); 2 Nov is one day over.
        for day, expected in ((date(2026, 11, 1), False), (date(2026, 11, 2), True)):
            result, _ = _followup(today=day, hospitals=[_hospital()])
            assert result.planned_customers.rows[0].behind_plan is expected

    def test_days_are_counted_by_the_india_date_of_the_visit(self):
        # 20 Oct 20:00 UTC is 21 Oct in India: 7 days before Wed 28 Oct.
        visit = datetime(2026, 10, 20, 20, tzinfo=UTC)
        result, _ = _followup(hospitals=[_hospital(frequency="WEEKLY", last_visit=visit)])
        assert result.planned_customers.rows[0].behind_plan is False

    @pytest.mark.parametrize("weekly_first", [True, False])
    def test_two_plans_use_the_more_frequent(self, weekly_first):
        shared_id = uuid.uuid4()
        visit = datetime(2026, 10, 18, 10, tzinfo=IST)  # 10 days before
        plans = [
            _hospital(account_id=shared_id, frequency=f, last_visit=visit) for f in ("WEEKLY", "MONTHLY")
        ]
        result, _ = _followup(hospitals=plans if weekly_first else plans[::-1])
        row = result.planned_customers.rows[0]
        assert (result.planned_customers.count, row.visit_frequency, row.behind_plan) == (1, "WEEKLY", True)

    def test_behind_plan_customers_come_first(self):
        behind = _hospital("Meitra Hospital", frequency="WEEKLY", last_visit=datetime(2026, 10, 18, tzinfo=IST))
        older_in_plan = _hospital("Aster Medcity", last_visit=datetime(2026, 10, 1, 10, tzinfo=IST))
        never_as_needed = _hospital("Baby Memorial Hospital", frequency="AS_NEEDED")
        result, _ = _followup(hospitals=[older_in_plan, never_as_needed, behind])
        assert [r.account_name for r in result.planned_customers.rows] == [
            "Meitra Hospital", "Baby Memorial Hospital", "Aster Medcity",
        ]
