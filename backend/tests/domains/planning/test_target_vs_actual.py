"""Target vs Actuals (Plan vs Actuals Tracking plan, steps 1 and 3): the date
helpers, the service's arithmetic and visibility rules (against a stubbed
repository), the SBU target service, and the shape of the repository's SQL
(compiled, never run -- the Dev DB is shared)."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AuthorizationError
from app.core.periods import IST, quarter_dates, quarter_of
from app.domains.organization.models import UserProfile
from app.domains.planning import service as service_module
from app.domains.planning.repository import PersonQuarterTargetRepository, TargetVsActualRepository
from app.domains.planning.schemas import QuarterState, RosterStatus, TargetPlanResponse
from app.domains.planning.service import SbuTargetService, TargetVsActualService

SBU_ID = uuid.uuid4()
PERIOD = "2026-Q3"  # 1 Oct - 31 Dec 2026
WIN_START = datetime(2026, 10, 1, tzinfo=IST)
WIN_END = datetime(2027, 1, 1, tzinfo=IST)
IN_QUARTER = date(2026, 11, 1)


# --- date helpers -----------------------------------------------------------


@pytest.mark.parametrize(
    ("period", "start", "end"),
    [
        ("2026-Q1", date(2026, 4, 1), date(2026, 6, 30)),
        ("2026-Q2", date(2026, 7, 1), date(2026, 9, 30)),
        ("2026-Q3", date(2026, 10, 1), date(2026, 12, 31)),
        ("2026-Q4", date(2027, 1, 1), date(2027, 3, 31)),
    ],
)
def test_quarter_dates(period, start, end):
    assert quarter_dates(period) == (start, end)


@pytest.mark.parametrize(
    ("d", "period"),
    [
        (date(2026, 4, 1), "2026-Q1"),
        (date(2026, 9, 30), "2026-Q2"),
        (date(2026, 10, 3), "2026-Q3"),
        (date(2027, 3, 31), "2026-Q4"),
        (date(2027, 1, 1), "2026-Q4"),
    ],
)
def test_quarter_of(d, period):
    assert quarter_of(d) == period


# --- service ----------------------------------------------------------------


def _user_with_role(role_name: str, sbu_id: uuid.UUID | None = SBU_ID) -> MagicMock:
    user = MagicMock(spec=UserProfile)
    user.id = uuid.uuid4()
    user.sbu_id = sbu_id
    user.zone_id = uuid.uuid4()
    user.manager_id = None
    role = MagicMock()
    role.role_name = role_name
    user.role = role
    return user


def _plan(user_id, name, accounts, brand_splits=(), status="APPROVED", total=None, previous=None, team=None):
    plan = MagicMock()
    plan.user_id = user_id
    # The "My team" part of the total; none unless a test gives one.
    plan.team_amount_lakhs = Decimal(team) if team is not None else None
    plan.user.display_name = name
    plan.status = status
    plan.previous_approved_total_lakhs = Decimal(previous) if previous is not None else None
    # The saved total is the sum of the hospitals unless a legacy plan says otherwise.
    plan.target_amount_lakhs = (
        Decimal(total) if total is not None else sum((Decimal(a[2]) for a in accounts), Decimal(0))
    )
    plan.accounts = [
        MagicMock(account_id=aid, planned_amount_lakhs=Decimal(amt), **{"account.name": aname})
        for aid, aname, amt in accounts
    ]
    plan.brand_splits = [
        MagicMock(brand_id=bid, split_amount_lakhs=Decimal(amt), **{"brand.name": bname})
        for bid, bname, amt in brand_splits
    ]
    return plan


def _repo(**overrides) -> MagicMock:
    repo = MagicMock(spec=TargetVsActualRepository)
    repo.roster.return_value = []
    repo.list_plans.return_value = []
    repo.zone_of_accounts.return_value = {}
    repo.won_by_person_account.return_value = []
    repo.won_by_person_brand.return_value = []
    repo.po_received_by_person.return_value = []
    repo.no_po_date_counts.return_value = []
    repo.expected_by_person.return_value = []
    repo.undated_counts.return_value = []
    repo.active_sbu_targets.return_value = {}
    repo.person_targets.return_value = {}
    repo.managers_of.return_value = {}
    # D5: by default everyone's plan counts; a test sets this to name who does.
    repo.counting_owner_ids.side_effect = lambda ids: set(ids)
    repo.summary_totals.return_value = (Decimal(0), Decimal(0), Decimal(0))
    for k, v in overrides.items():
        if k == "roster":
            # Rows are (id, name) or (id, name, role_name); a plain person is an Area Manager.
            v = [row if len(row) == 3 else (*row, "Area Manager") for row in v]
        getattr(repo, k).return_value = v
    return repo


def _brand_repo(person_brands=None, sbu_brands=()) -> MagicMock:
    """Brand targets: per person, and the SBU's own for the General Manager."""
    brands = MagicMock(spec=PersonQuarterTargetRepository)
    brands.brand_amounts_for.return_value = dict(person_brands or {})
    brands.sbu_brand_targets.return_value = list(sbu_brands)
    return brands


def _service(repo, brand_repo=None) -> TargetVsActualService:
    return TargetVsActualService(repo, brand_repo or _brand_repo())


def _run(repo, today: date, monkeypatch, user=None, brand_repo=None):
    monkeypatch.setattr(service_module, "today_ist", lambda: today)
    user = user or _user_with_role("Sales Rep")
    return _service(repo, brand_repo).get_target_vs_actual(SBU_ID, PERIOD, current_user=user)


# --- a person's brand targets (Brand Targets per Person D19, D34) -----------


def test_a_brand_with_only_a_target_still_gets_a_row(monkeypatch):
    rep, sonoscape, edan = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [], [(sonoscape, "SonoScape", "40")], total="40")],
    )
    brands = _brand_repo({rep: [(edan, "EDAN", Decimal("25"))]})

    resp = _run(repo, IN_QUARTER, monkeypatch, brand_repo=brands)

    assert [(b.brand_name, b.target_lakhs, b.planned_lakhs, b.won_lakhs) for b in resp.people[0].brands] == [
        ("EDAN", Decimal("25"), Decimal("0"), Decimal("0.00")),
        ("SonoScape", None, Decimal("40"), Decimal("0.00")),
    ]
    assert [(b.brand_name, b.target_lakhs) for b in resp.brands] == [("SonoScape", None)]  # SBU table unchanged


@pytest.mark.parametrize(("viewer", "shown"), [("General Manager", True), ("Admin", True), ("SBU Manager", False)])
def test_the_general_managers_rows_carry_the_sbu_brand_targets(monkeypatch, viewer, shown):
    gm, edan = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(gm, "Haroon", "General Manager")])
    brands = _brand_repo(sbu_brands=[(edan, "EDAN", Decimal("120"))])

    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role(viewer), brand_repo=brands)

    assert [(b.brand_name, b.target_lakhs) for b in resp.people[0].brands] == (
        [("EDAN", Decimal("120"))] if shown else []
    )


def test_quarter_state_follows_today(monkeypatch):
    assert _run(_repo(), date(2026, 9, 30), monkeypatch).quarter_state == QuarterState.FUTURE
    assert _run(_repo(), date(2026, 10, 1), monkeypatch).quarter_state == QuarterState.CURRENT
    assert _run(_repo(), date(2026, 12, 31), monkeypatch).quarter_state == QuarterState.CURRENT
    assert _run(_repo(), date(2027, 1, 1), monkeypatch).quarter_state == QuarterState.PAST


def test_won_window_is_ist_midnights_of_the_quarter(monkeypatch):
    repo = _repo()
    _run(repo, IN_QUARTER, monkeypatch)
    _, _, start, end = repo.won_by_person_account.call_args.args
    assert start.isoformat() == "2026-10-01T00:00:00+05:30"
    assert end.isoformat() == "2027-01-01T00:00:00+05:30"


def test_owner_credit_unplanned_line_and_percent(monkeypatch):
    rep, h1, h2, other = (uuid.uuid4() for _ in range(4))
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(h1, "Hospital A", "40"), (h2, "Hospital B", "10")])],
        won_by_person_account=[
            (rep, "Asha", h1, None, None, Decimal("10.00")),
            (rep, "Asha", other, None, None, Decimal("5.00")),  # not on her plan
        ],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    asha = resp.people[0]
    assert (asha.planned_lakhs, asha.won_lakhs) == (Decimal("50"), Decimal("15.00"))
    assert asha.percent_of_target == Decimal("30.00")
    unplanned = [h for h in asha.customers if h.account_id is None]
    assert len(unplanned) == 1
    assert (unplanned[0].planned_lakhs, unplanned[0].won_lakhs) == (0, Decimal("5.00"))


def test_legacy_plan_without_hospitals_counts_in_full(monkeypatch):
    # Saved before hospital-wise planning: a total and a brand split, no hospital lines.
    rep, brand = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Rudra")],
        list_plans=[_plan(rep, "Rudra", [], brand_splits=[(brand, "SonoScape", "10")], total="10")],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    rudra = resp.people[0]
    assert rudra.planned_lakhs == resp.planned_lakhs == Decimal("10")
    assert resp.brands[0].planned_lakhs == Decimal("10")  # tile, person and brand table agree
    lines = [(h.account_name, h.planned_lakhs) for h in rudra.customers]
    assert lines == [("Not assigned to a customer", Decimal("10"))]
    assert [(z.zone_name, z.planned_lakhs) for z in resp.zones] == [(None, Decimal("10"))]


def test_partly_assigned_plan_shows_only_the_remainder(monkeypatch):
    rep, h1 = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(rep, "Asha")], list_plans=[_plan(rep, "Asha", [(h1, "Hospital A", "40")], total="50")])
    asha = _run(repo, IN_QUARTER, monkeypatch).people[0]
    assert asha.planned_lakhs == Decimal("50")
    assert [h.planned_lakhs for h in asha.customers] == [Decimal("40"), Decimal("10")]


# --- roster -----------------------------------------------------------------


def test_roster_member_without_a_plan_gets_a_not_started_row(monkeypatch):
    rep = uuid.uuid4()
    resp = _run(_repo(roster=[(rep, "Ravi")]), IN_QUARTER, monkeypatch)
    [ravi] = resp.people
    assert ravi.plan_status == RosterStatus.NOT_STARTED
    assert (ravi.planned_lakhs, ravi.won_lakhs, ravi.percent_of_target) == (Decimal(0), Decimal(0), None)
    assert (resp.roster_count, resp.not_submitted_count) == (1, 1)


def test_only_the_general_manager_row_is_flagged_for_the_same_as_sbu_target_wording(monkeypatch):
    # Quarter and Year views: the GM has no personal target, so the screen
    # reads "Same as SBU target" for them (Basheer, 4 Nov).
    gm, rep = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(gm, "Haroon", "General Manager"), (rep, "Asha", "Area Manager")])
    monkeypatch.setattr(service_module, "today_ist", lambda: IN_QUARTER)
    user = _user_with_role("General Manager", sbu_id=None)
    quarter = _service(repo).get_target_vs_actual(SBU_ID, PERIOD, current_user=user)
    assert {p.display_name: p.is_general_manager for p in quarter.people} == {"Haroon": True, "Asha": False}
    year = _service(repo).get_target_vs_actual_year(SBU_ID, 2026, current_user=user)
    assert {p.display_name: p.is_general_manager for p in year.people} == {"Haroon": True, "Asha": False}


def test_owner_outside_the_roster_has_no_row_but_still_counts_in_totals(monkeypatch):
    # Someone from another SBU, or since deactivated, who won an Opportunity here.
    outsider = uuid.uuid4()
    repo = _repo(
        won_by_person_account=[(outsider, "Ravi", uuid.uuid4(), None, None, Decimal("7.00"))],
        po_received_by_person=[(outsider, "Ravi", Decimal("3.00"))],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert resp.people == []
    assert (resp.won_lakhs, resp.po_received_lakhs) == (Decimal("7.00"), Decimal("3.00"))
    assert resp.roster_count == 0


@pytest.mark.parametrize("status", ["DRAFT", "REJECTED"])
def test_draft_and_rejected_plans_show_status_only(monkeypatch, status):
    rep, acc, brand = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "Hospital A", "40")], [(brand, "Philips", "40")], status=status)],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    [asha] = resp.people
    assert asha.plan_status == RosterStatus(status)
    # The manager can read the draft through RLS; the screen must not show its figures.
    assert asha.planned_lakhs == Decimal(0)
    assert asha.customers == [] and asha.brands == []
    assert resp.planned_lakhs == Decimal(0)
    assert resp.brands == [] and resp.zones == []
    assert resp.not_submitted_count == 1


def test_rejected_revision_counts_nothing_but_keeps_its_last_approved_total(monkeypatch):
    # Target Plan Fixes D10: approved at 30, revised to 45, revision rejected --
    # it counts 0 until sent again; 30 is shown as text only.
    rep, acc, brand = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Vivek")],
        list_plans=[
            _plan(
                rep, "Vivek", [(acc, "Hospital A", "45")], [(brand, "Philips", "45")], status="REJECTED", previous="30"
            )
        ],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    [vivek] = resp.people
    assert vivek.plan_status == RosterStatus.REJECTED
    assert (vivek.planned_lakhs, vivek.previous_approved_total_lakhs) == (Decimal("0"), Decimal("30"))
    # The rejected revision's hospitals and brands never show, and nothing is counted.
    assert vivek.customers == []
    assert vivek.brands == [] and resp.brands == []
    assert resp.planned_lakhs == Decimal("0")
    assert resp.not_submitted_count == 1


@pytest.mark.parametrize("own, expected", [(False, None), (True, Decimal("30"))])
def test_a_drafts_last_approved_total_goes_only_to_its_owner(monkeypatch, own, expected):
    # As the Team Plans roster does: someone else's draft carries no figure.
    viewer = _user_with_role("SBU Manager")
    owner_id = viewer.id if own else uuid.uuid4()
    repo = _repo(
        roster=[(owner_id, "Vivek")],
        list_plans=[_plan(owner_id, "Vivek", [(uuid.uuid4(), "Hospital A", "45")], status="DRAFT", previous="30")],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=viewer)
    [vivek] = resp.people
    assert vivek.previous_approved_total_lakhs == expected


def test_waiting_and_approved_plans_count_and_are_submitted(monkeypatch):
    a, b, c = (uuid.uuid4() for _ in range(3))
    repo = _repo(
        roster=[(a, "Asha"), (b, "Bala"), (c, "Chitra")],
        list_plans=[
            _plan(a, "Asha", [(uuid.uuid4(), "H1", "40")], status="APPROVED"),
            _plan(b, "Bala", [(uuid.uuid4(), "H2", "10")], status="PENDING_APPROVAL"),
        ],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert [p.plan_status for p in resp.people] == [
        RosterStatus.APPROVED,
        RosterStatus.PENDING_APPROVAL,
        RosterStatus.NOT_STARTED,
    ]
    assert resp.planned_lakhs == Decimal("50")
    assert (resp.roster_count, resp.not_submitted_count) == (3, 1)


def test_revised_plan_carries_the_previous_approved_total(monkeypatch):
    rep = uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(uuid.uuid4(), "H1", "60")], status="PENDING_APPROVAL", previous="45")],
    )
    asha = _run(repo, IN_QUARTER, monkeypatch).people[0]
    assert (asha.planned_lakhs, asha.previous_approved_total_lakhs) == (Decimal("60"), Decimal("45"))


# --- PO received and Won ----------------------------------------------------


def test_po_received_is_separate_from_won_and_percent_uses_won_only(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "100")])],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("20.00"))],
        po_received_by_person=[(rep, "Asha", Decimal("55.00"))],
        no_po_date_counts=[(rep, "Asha", 2)],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    asha = resp.people[0]
    assert (asha.po_received_lakhs, asha.won_lakhs) == (Decimal("55.00"), Decimal("20.00"))
    assert asha.percent_of_target == Decimal("20.00")
    assert (asha.no_po_date_count, resp.no_po_date_count) == (2, 2)
    assert resp.po_received_lakhs == Decimal("55.00")
    q_start, q_end = repo.po_received_by_person.call_args.args[2:]
    assert (q_start, q_end) == (date(2026, 10, 1), date(2026, 12, 31))


@pytest.mark.parametrize(
    ("today", "include_open"), [(IN_QUARTER, True), (date(2026, 9, 1), False), (date(2027, 2, 1), False)]
)
def test_open_opportunities_without_po_date_count_only_in_the_current_quarter(monkeypatch, today, include_open):
    repo = _repo()
    _run(repo, today, monkeypatch)
    assert repo.no_po_date_counts.call_args.kwargs == {"include_open": include_open}


# --- SBU, company and team rows ---------------------------------------------


def test_staff_get_no_summary_rows(monkeypatch):
    repo = _repo(active_sbu_targets={SBU_ID: Decimal("500")})
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("Sales Rep"))
    assert resp.sbu_row is None and resp.company_row is None and resp.team_row is None
    repo.active_sbu_targets.assert_not_called()
    repo.summary_totals.assert_not_called()


def test_area_manager_gets_their_team_against_their_own_target(monkeypatch):
    # Plan step 6c (Basheer, 2026-10-09): the team's own totals, never the
    # SBU-wide figures; measured against the Area Manager's own target, not
    # the SBU target (Annual Target Planning D49, D34).
    rep, acc = uuid.uuid4(), uuid.uuid4()
    am = _user_with_role("Area Manager")
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "100")])],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("30.00"))],
        po_received_by_person=[(rep, "Asha", Decimal("40.00"))],
        active_sbu_targets={SBU_ID: Decimal("999")},
        person_targets={am.id: Decimal("150"), rep: Decimal("90")},
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=am)
    repo.active_sbu_targets.assert_not_called()
    assert [p.target_lakhs for p in resp.people] == [Decimal("90")]
    row = resp.team_row
    assert (row.target_lakhs, row.planned_lakhs, row.po_received_lakhs, row.won_lakhs) == (
        Decimal("150"),
        resp.planned_lakhs,
        resp.po_received_lakhs,
        resp.won_lakhs,
    )
    assert row.won_lakhs == Decimal("30.00")
    assert row.percent_of_target == Decimal("20.00")
    assert resp.sbu_row is None and resp.company_row is None
    repo.summary_totals.assert_not_called()


def test_a_reps_plan_does_not_count_under_a_manager_whose_figure_counts(monkeypatch):
    # Target Plan Fixes D5, D8: Fazal's figure (100 hospitals + 40 "My team")
    # is what counts; his rep's own 100 is shown but not added. Fazal's Won is
    # his team's: his own 10 plus the rep's 30.
    fazal, rep, h_fazal, h_rep = (uuid.uuid4() for _ in range(4))
    repo = _repo(
        roster=[(fazal, "Fazal"), (rep, "Fahad")],
        list_plans=[
            _plan(fazal, "Fazal", [(h_fazal, "Hospital A", "100")], total="140", team="40"),
            _plan(rep, "Fahad", [(h_rep, "Hospital B", "100")]),
        ],
        won_by_person_account=[
            (fazal, "Fazal", h_fazal, None, None, Decimal("10.00")),
            (rep, "Fahad", h_rep, None, None, Decimal("30.00")),
        ],
        managers_of={fazal: None, rep: fazal},
    )
    repo.counting_owner_ids.side_effect = lambda ids: {fazal} & set(ids)
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert resp.planned_lakhs == Decimal("140")
    by_name = {p.display_name: p for p in resp.people}
    boss, fahad = by_name["Fazal"], by_name["Fahad"]
    assert (boss.planned_lakhs, boss.won_lakhs, boss.own_won_lakhs) == (
        Decimal("140"),
        Decimal("40.00"),
        Decimal("10.00"),
    )
    assert boss.likely_finish_lakhs == boss.won_lakhs + boss.expected_lakhs
    assert boss.percent_of_target == Decimal("28.57")
    # The By customer table adds up to the manager's figure and team Won.
    lines = {c.account_name: (c.planned_lakhs, c.won_lakhs) for c in boss.customers}
    assert lines == {"Hospital A": (Decimal("100"), Decimal("10.00")), "My team": (Decimal("40"), Decimal("30.00"))}
    # The rep's own row still shows their own plan and Won.
    assert (fahad.planned_lakhs, fahad.won_lakhs, fahad.own_won_lakhs) == (Decimal("100"), Decimal("30.00"), None)


def test_a_deactivated_reps_won_stays_in_their_managers_row(monkeypatch):
    # D13: the rep is off the roster (deactivated), so they get no row of their
    # own, but what they won is still their manager's team Won.
    fazal, gone, h_fazal, h_gone = (uuid.uuid4() for _ in range(4))
    repo = _repo(
        roster=[(fazal, "Fazal")],
        list_plans=[_plan(fazal, "Fazal", [(h_fazal, "Hospital A", "100")], total="140", team="40")],
        won_by_person_account=[(gone, "Fahad", h_gone, None, None, Decimal("30.00"))],
        managers_of={fazal: None, gone: fazal},
    )
    repo.counting_owner_ids.side_effect = lambda ids: {fazal} & set(ids)
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert [p.display_name for p in resp.people] == ["Fazal"]
    assert (resp.people[0].won_lakhs, resp.people[0].own_won_lakhs) == (Decimal("30.00"), Decimal("0.00"))


def test_roster_marks_a_manager_with_no_figure_and_does_not_count_the_reps(monkeypatch):
    # D6: Fazal hasn't sent a figure, so his rep's plan doesn't count either.
    fazal, rep = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(fazal, "Fazal"), (rep, "Fahad")],
        list_plans=[_plan(rep, "Fahad", [(uuid.uuid4(), "H1", "100")])],
        managers_of={fazal: None, rep: fazal},
        person_targets={fazal: Decimal("120")},
    )
    repo.counting_owner_ids.side_effect = lambda ids: {fazal} & set(ids)
    resp = _roster(repo, monkeypatch)
    by_name = {p.display_name: p for p in resp.people}
    assert by_name["Fazal"].figure_not_sent and not by_name["Fahad"].figure_not_sent
    assert by_name["Fazal"].target_lakhs == Decimal("120") and by_name["Fahad"].target_lakhs is None
    assert (by_name["Fahad"].counts, by_name["Fahad"].counted_lakhs) == (False, Decimal(0))
    assert (resp.total_lakhs, resp.not_sent_manager_count) == (Decimal(0), 1)


def test_roster_adds_up_the_reps_plans_against_the_managers_team_figure(monkeypatch):
    # D9: only plans waiting or approved are added; a draft is left out.
    fazal, r1, r2, r3 = (uuid.uuid4() for _ in range(4))
    repo = _repo(
        roster=[(fazal, "Fazal"), (r1, "Fahad"), (r2, "Gopika"), (r3, "Hari")],
        list_plans=[
            _plan(fazal, "Fazal", [(uuid.uuid4(), "H0", "100")], total="140", team="40"),
            _plan(r1, "Fahad", [(uuid.uuid4(), "H1", "100")]),
            _plan(r2, "Gopika", [(uuid.uuid4(), "H2", "30")], status="PENDING_APPROVAL"),
            _plan(r3, "Hari", [(uuid.uuid4(), "H3", "50")], status="DRAFT"),
        ],
        managers_of={fazal: None, r1: fazal, r2: fazal, r3: fazal},
    )
    repo.counting_owner_ids.side_effect = lambda ids: {fazal} & set(ids)
    resp = _roster(repo, monkeypatch)
    by_name = {p.display_name: p for p in resp.people}
    assert by_name["Fazal"].reps_total_lakhs == Decimal("130")
    assert not by_name["Fazal"].figure_not_sent
    assert all(by_name[n].reps_total_lakhs is None for n in ("Fahad", "Gopika", "Hari"))
    assert resp.total_lakhs == Decimal("140")


def test_roster_adds_up_the_reps_plans_brand_by_brand(monkeypatch):
    # D17: the same plans as the reps' total; a draft is left out.
    fazal, r1, r2, r3 = (uuid.uuid4() for _ in range(4))
    edan, maquet = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(fazal, "Fazal"), (r1, "Fahad"), (r2, "Gopika"), (r3, "Hari")],
        list_plans=[
            _plan(fazal, "Fazal", [], total="40", team="40"),
            _plan(r1, "Fahad", [], total="30", brand_splits=[(maquet, "Maquet", "10"), (edan, "EDAN", "20")]),
            _plan(r2, "Gopika", [], total="15", brand_splits=[(edan, "EDAN", "15")], status="PENDING_APPROVAL"),
            _plan(r3, "Hari", [], total="50", brand_splits=[(edan, "EDAN", "50")], status="DRAFT"),
        ],
        managers_of={fazal: None, r1: fazal, r2: fazal, r3: fazal},
    )
    repo.counting_owner_ids.side_effect = lambda ids: {fazal} & set(ids)
    resp = _roster(repo, monkeypatch)
    by_name = {p.display_name: p for p in resp.people}
    assert [(b.brand_name, b.amount_lakhs) for b in by_name["Fazal"].reps_brand_totals] == [
        ("EDAN", Decimal("35")),
        ("Maquet", Decimal("10")),
    ]
    assert by_name["Fahad"].reps_brand_totals is None


def test_each_person_carries_who_they_report_to(monkeypatch):
    # D76 (Basheer, 2026-10-24): a manager's team is listed under them, as
    # their targets are a share of the manager's.
    am, rep = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(am, "Basheer K"), (rep, "Shruthi")], managers_of={rep: am, am: None})
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert {p.display_name: p.manager_id for p in resp.people} == {"Basheer K": None, "Shruthi": am}
    assert set(repo.managers_of.call_args.args[0]) == {am, rep}


def test_managers_of_reads_the_reporting_line():
    db = MagicMock()
    a, m = uuid.uuid4(), uuid.uuid4()
    db.execute.return_value.all.return_value = [(a, m)]
    assert TargetVsActualRepository(db).managers_of([a]) == {a: m}
    assert "manager_id" in str(db.execute.call_args.args[0])
    assert TargetVsActualRepository(MagicMock()).managers_of([]) == {}


def test_area_manager_team_row_without_a_target_has_no_percent(monkeypatch):
    resp = _run(_repo(), IN_QUARTER, monkeypatch, user=_user_with_role("Area Manager"))
    assert resp.team_row.target_lakhs is None
    assert resp.team_row.percent_of_target is None


def test_area_manager_of_another_sbu_gets_no_team_row(monkeypatch):
    repo = _repo(active_sbu_targets={SBU_ID: Decimal("150")})
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("Area Manager", sbu_id=uuid.uuid4()))
    assert resp.team_row is None
    repo.active_sbu_targets.assert_not_called()


@pytest.mark.parametrize("role", ["SBU Manager", "General Manager"])
def test_managers_above_area_get_no_team_row(monkeypatch, role):
    resp = _run(_repo(), IN_QUARTER, monkeypatch, user=_user_with_role(role))
    assert resp.team_row is None


def test_sbu_manager_gets_their_own_sbus_row_only(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "100")])],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("50.00"))],
        active_sbu_targets={SBU_ID: Decimal("200")},
        summary_totals=(Decimal("100"), Decimal("0"), Decimal("50.00")),
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    assert resp.sbu_row.target_lakhs == Decimal("200")
    assert resp.sbu_row.planned_lakhs == Decimal("100")
    assert resp.sbu_row.percent_of_target == Decimal("25.00")  # against the SBU target, not the plans
    assert resp.company_row is None
    assert repo.summary_totals.call_args.kwargs == {"sbu_id": SBU_ID}


def test_sbu_row_is_sbu_wide_not_the_callers_team(monkeypatch):
    # The GM's own Won Opportunity is outside an SBU Manager's team rows, but
    # the SBU row must still match what the GM sees (code review 2026-10-06).
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("10.00"))],
        active_sbu_targets={SBU_ID: Decimal("200")},
        summary_totals=(Decimal("0"), Decimal("0"), Decimal("60.00")),  # 10 + GM's 50
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    assert resp.won_lakhs == Decimal("10.00")  # headline: the caller's view
    assert resp.sbu_row.won_lakhs == Decimal("60.00")  # SBU row: the whole SBU
    assert resp.sbu_row.percent_of_target == Decimal("30.00")


def test_sbu_manager_of_another_sbu_gets_no_sbu_row(monkeypatch):
    other_sbu_manager = _user_with_role("SBU Manager", sbu_id=uuid.uuid4())
    resp = _run(_repo(), IN_QUARTER, monkeypatch, user=other_sbu_manager)
    assert resp.sbu_row is None


def test_sbu_row_without_a_target_has_no_percent(monkeypatch):
    resp = _run(_repo(), IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    assert resp.sbu_row.target_lakhs is None
    assert resp.sbu_row.percent_of_target is None


@pytest.mark.parametrize("role", ["General Manager", "Admin"])
def test_gm_and_admin_get_sbu_and_company_rows(monkeypatch, role):
    repo = _repo(active_sbu_targets={SBU_ID: Decimal("200"), uuid.uuid4(): Decimal("300")})
    repo.summary_totals.side_effect = lambda *a, sbu_id: (
        (Decimal("100"), Decimal("40"), Decimal("30")) if sbu_id else (Decimal("400"), Decimal("150"), Decimal("100"))
    )
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role(role, sbu_id=None))
    assert resp.sbu_row.target_lakhs == Decimal("200")
    assert resp.sbu_row.won_lakhs == Decimal("30")
    row = resp.company_row
    assert (row.target_lakhs, row.planned_lakhs, row.po_received_lakhs, row.won_lakhs) == (
        Decimal("500"),
        Decimal("400"),
        Decimal("150"),
        Decimal("100"),
    )
    assert row.percent_of_target == Decimal("20.00")


def test_company_target_waits_until_every_sbu_has_one(monkeypatch):
    repo = _repo(active_sbu_targets={SBU_ID: Decimal("200"), uuid.uuid4(): None})
    resp = _run(repo, IN_QUARTER, monkeypatch, user=_user_with_role("General Manager", sbu_id=None))
    assert resp.company_row.target_lakhs is None
    assert resp.company_row.percent_of_target is None


# --- expected, zones, brands ------------------------------------------------


def test_current_quarter_expected_has_no_lower_bound_on_closing_date(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "100")])],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("20.00"))],
        expected_by_person=[(rep, "Asha", Decimal("30.456"))],
        undated_counts=[(rep, "Asha", 2)],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    # No lower bound on the closing date in the current quarter: late ones count.
    assert repo.expected_by_person.call_args.args[2:] == (None, date(2026, 12, 31))
    asha = resp.people[0]
    assert asha.expected_lakhs == Decimal("30.46")
    assert asha.likely_finish_lakhs == Decimal("50.46")
    assert asha.undated_opportunity_count == 2
    assert resp.expected_lakhs == Decimal("30.46")


def test_future_quarter_expected_is_bounded_both_sides(monkeypatch):
    repo = _repo()
    _run(repo, date(2026, 9, 1), monkeypatch)
    assert repo.expected_by_person.call_args.args[2:] == (date(2026, 10, 1), date(2026, 12, 31))


def test_past_quarter_has_no_expected_and_finish_equals_won(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "100")])],
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("80.00"))],
    )
    resp = _run(repo, date(2027, 2, 1), monkeypatch)
    repo.expected_by_person.assert_not_called()
    assert resp.expected_lakhs is None
    assert resp.people[0].expected_lakhs is None
    assert resp.likely_finish_lakhs == Decimal("80.00")


def test_zone_totals_use_the_hospitals_zone(monkeypatch):
    rep, acc, north = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        list_plans=[_plan(rep, "Asha", [(acc, "A", "40")])],
        zone_of_accounts={acc: (north, "North Kerala")},
        won_by_person_account=[(rep, "Asha", acc, north, "North Kerala", Decimal("10.00"))],
    )
    zones = _run(repo, IN_QUARTER, monkeypatch).zones
    assert [(z.zone_name, z.planned_lakhs, z.won_lakhs) for z in zones] == [
        ("North Kerala", Decimal("40"), Decimal("10.00"))
    ]


def test_brand_planned_vs_won(monkeypatch):
    rep, acc, brand = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        list_plans=[_plan(rep, "Asha", [(acc, "A", "40")], brand_splits=[(brand, "Philips", "25")])],
        won_by_person_brand=[(rep, brand, "Philips", Decimal("9.00"))],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert [(b.brand_name, b.planned_lakhs, b.won_lakhs) for b in resp.brands] == [
        ("Philips", Decimal("25"), Decimal("9.00"))
    ]
    assert resp.people[0].brands[0].won_lakhs == Decimal("9.00")


# --- split credit (BR-FIN-09) -----------------------------------------------


def test_shared_win_lands_on_each_sharers_own_plan_or_unplanned(monkeypatch):
    # A 10 L win at Hospital A, 60/40: Asha planned A, Vivek didn't.
    asha, vivek, acc, north, brand = (uuid.uuid4() for _ in range(5))
    repo = _repo(
        roster=[(asha, "Asha"), (vivek, "Vivek")],
        list_plans=[_plan(asha, "Asha", [(acc, "A", "20")]), _plan(vivek, "Vivek", [(uuid.uuid4(), "B", "20")])],
        zone_of_accounts={acc: (north, "North Kerala")},
        won_by_person_account=[
            (asha, "Asha", acc, north, "North Kerala", Decimal("6.00")),
            (vivek, "Vivek", acc, north, "North Kerala", Decimal("4.00")),
        ],
        won_by_person_brand=[(asha, brand, "Philips", Decimal("6.00")), (vivek, brand, "Philips", Decimal("4.00"))],
        po_received_by_person=[(asha, "Asha", Decimal("6.00")), (vivek, "Vivek", Decimal("4.00"))],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    a, v = resp.people
    assert [(h.account_name, h.won_lakhs) for h in a.customers] == [("A", Decimal("6.00"))]
    assert ("Unplanned", Decimal("4.00")) in [(h.account_name, h.won_lakhs) for h in v.customers]
    assert (a.po_received_lakhs, v.po_received_lakhs) == (Decimal("6.00"), Decimal("4.00"))
    # Group figures count the Opportunity once, at full value.
    assert (resp.won_lakhs, resp.po_received_lakhs) == (Decimal("10.00"), Decimal("10.00"))
    assert [(z.zone_name, z.won_lakhs) for z in resp.zones if z.zone_name == "North Kerala"] == [
        ("North Kerala", Decimal("10.00"))
    ]
    assert [(b.brand_name, b.won_lakhs) for b in resp.brands] == [("Philips", Decimal("10.00"))]


def test_shares_round_per_row_but_totals_add_back_to_the_full_value(monkeypatch):
    # 10 L three ways: each row shows 3.33, the total stays 10.00, not 9.99.
    people = [(uuid.uuid4(), n) for n in ("Asha", "Bindu", "Vivek")]
    third = Decimal(10) / 3
    repo = _repo(
        roster=people,
        won_by_person_account=[(u, n, uuid.uuid4(), None, None, third) for u, n in people],
        expected_by_person=[(u, n, third) for u, n in people],
    )
    resp = _run(repo, IN_QUARTER, monkeypatch)
    assert [p.won_lakhs for p in resp.people] == [Decimal("3.33")] * 3
    assert [p.expected_lakhs for p in resp.people] == [Decimal("3.33")] * 3
    assert (resp.won_lakhs, resp.expected_lakhs) == (Decimal("10.00"), Decimal("10.00"))


# --- Year view (Annual Target Planning D31, D66, D78-D80) --------------------

Q3_START = datetime(2026, 10, 1, tzinfo=IST)


def _by_period(values: dict, default):
    """side_effect for a repo method whose last positional arg is the period."""
    return lambda *a, **k: values.get(a[-1], default)


def _by_window(q3, q4):
    """side_effect for a repo method called with the quarter's start
    (datetime or date) as its third positional arg."""

    def pick(*a, **k):
        start = a[2]
        return q3 if start in (Q3_START, date(2026, 10, 1)) else q4

    return pick


def _run_year(repo, today: date, monkeypatch, user=None, fiscal_year=2026):
    monkeypatch.setattr(service_module, "today_ist", lambda: today)
    user = user or _user_with_role("Sales Rep")
    return _service(repo).get_target_vs_actual_year(SBU_ID, fiscal_year, current_user=user)


def test_year_counts_fy_2026_27_from_oct_dec(monkeypatch):
    # D66: Apr-Sep 2026 had no targets, so those plans never count.
    repo = _repo()
    resp = _run_year(repo, IN_QUARTER, monkeypatch)
    assert [c.args[2] for c in repo.list_plans.call_args_list] == ["2026-Q3", "2026-Q4"]
    assert resp.first_counted_period == "2026-Q3"


def test_later_years_count_all_four_quarters(monkeypatch):
    repo = _repo()
    resp = _run_year(repo, date(2027, 5, 1), monkeypatch, fiscal_year=2027)
    assert [c.args[2] for c in repo.list_plans.call_args_list] == [f"2027-Q{n}" for n in range(1, 5)]
    assert resp.first_counted_period == "2027-Q1"


def test_year_before_targets_counts_nothing(monkeypatch):
    repo = _repo()
    resp = _run_year(repo, IN_QUARTER, monkeypatch, fiscal_year=2025)
    repo.list_plans.assert_not_called()
    assert resp.first_counted_period is None and resp.people == [] and resp.won_lakhs == Decimal(0)


def test_year_skips_what_the_year_view_leaves_out(monkeypatch):
    # D79, D80: no Expected, undated counts, zones or brands.
    repo = _repo()
    _run_year(repo, IN_QUARTER, monkeypatch)
    for method in (
        "expected_by_person",
        "undated_counts",
        "zone_of_accounts",
        "won_by_person_brand",
    ):
        getattr(repo, method).assert_not_called()


def test_a_quarter_so_far_without_a_target_leaves_the_year_target_unset(monkeypatch):
    # Today in Jan-Mar 2027: both counted quarters are "so far". Jan-Mar has
    # no SBU target, so from it on there is no target so far (D81).
    repo = _repo()
    repo.active_sbu_targets.side_effect = _by_period({"2026-Q3": {SBU_ID: Decimal("280")}}, {SBU_ID: None})
    repo.summary_totals.side_effect = lambda period, *a, sbu_id: {
        "2026-Q3": (Decimal("100"), Decimal("60"), Decimal("50.00")),
        "2026-Q4": (Decimal("120"), Decimal("40"), Decimal("30.00")),
    }[period]
    resp = _run_year(repo, date(2027, 2, 1), monkeypatch, user=_user_with_role("SBU Manager"))
    row = resp.sbu_row
    assert (row.target_lakhs, row.planned_lakhs, row.po_received_lakhs, row.won_lakhs, row.percent_of_target) == (
        None,
        Decimal("220"),
        Decimal("100"),
        Decimal("80.00"),
        None,
    )
    assert resp.company_row is None and resp.team_row is None


def test_company_year_target_waits_for_every_quarter_so_far(monkeypatch):
    # D81: Jan-Mar's company target is unset (another SBU has none), so the
    # year's company target is too -- not Oct-Dec's alone.
    other = uuid.uuid4()
    repo = _repo()
    repo.active_sbu_targets.side_effect = _by_period(
        {"2026-Q3": {SBU_ID: Decimal("200"), other: Decimal("100")}}, {SBU_ID: Decimal("200"), other: None}
    )
    gm = _user_with_role("General Manager", sbu_id=None)
    resp = _run_year(repo, date(2027, 2, 1), monkeypatch, user=gm)
    assert resp.sbu_row.target_lakhs == Decimal("400")
    assert resp.company_row.target_lakhs is None and resp.company_row.percent_of_target is None


def test_person_with_a_quarter_so_far_without_a_target_has_no_year_target(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Vivek")], won_by_person_account=[(rep, "Vivek", acc, None, None, Decimal("20.00"))]
    )
    repo.person_targets.side_effect = _by_period({"2026-Q3": {rep: Decimal("90")}}, {})
    (p,) = _run_year(repo, date(2027, 2, 1), monkeypatch).people
    assert (p.target_lakhs, p.percent_of_target, p.won_lakhs) == (None, None, Decimal("40.00"))


def test_person_year_po_received_adds_up_the_quarters_so_far(monkeypatch):
    # Simpler Table D4: a person's PO received so far, as Won already is.
    rep = uuid.uuid4()
    repo = _repo(roster=[(rep, "Vivek")])
    repo.po_received_by_person.side_effect = _by_window(
        [(rep, "Vivek", Decimal("30.00"))], [(rep, "Vivek", Decimal("12.50"))]
    )
    (p,) = _run_year(repo, date(2027, 2, 1), monkeypatch).people
    assert p.po_received_lakhs == Decimal("42.50")


def test_person_year_po_received_still_adds_up_when_a_quarter_has_no_target(monkeypatch):
    # A missing target (D81) leaves the year target unset, not PO received.
    rep = uuid.uuid4()
    repo = _repo(roster=[(rep, "Vivek")])
    repo.person_targets.side_effect = _by_period({"2026-Q3": {rep: Decimal("90")}}, {})
    repo.po_received_by_person.side_effect = _by_window(
        [(rep, "Vivek", Decimal("30.00"))], [(rep, "Vivek", Decimal("12.50"))]
    )
    (p,) = _run_year(repo, date(2027, 2, 1), monkeypatch).people
    assert (p.target_lakhs, p.po_received_lakhs) == (None, Decimal("42.50"))


def test_person_year_po_received_leaves_out_a_quarter_still_to_come(monkeypatch):
    rep = uuid.uuid4()
    repo = _repo(roster=[(rep, "Vivek")])
    repo.po_received_by_person.side_effect = _by_window(
        [(rep, "Vivek", Decimal("30.00"))], [(rep, "Vivek", Decimal("12.50"))]
    )
    (p,) = _run_year(repo, IN_QUARTER, monkeypatch).people
    assert p.po_received_lakhs == Decimal("30.00")


def test_person_upcoming_quarter_without_a_target_keeps_the_year_target(monkeypatch):
    # D81 is about quarters so far: Jan-Mar still to come adds nothing.
    rep = uuid.uuid4()
    repo = _repo(roster=[(rep, "Vivek")])
    repo.person_targets.side_effect = _by_period({"2026-Q3": {rep: Decimal("90")}}, {})
    (p,) = _run_year(repo, IN_QUARTER, monkeypatch).people
    assert p.target_lakhs == Decimal("90")


def test_upcoming_quarter_is_left_out_of_every_so_far_figure(monkeypatch):
    # Today in Oct-Dec: Jan-Mar is still to come.
    repo = _repo()
    repo.active_sbu_targets.side_effect = _by_period(
        {"2026-Q3": {SBU_ID: Decimal("280")}, "2026-Q4": {SBU_ID: Decimal("300")}}, {}
    )
    repo.summary_totals.side_effect = lambda period, *a, sbu_id: {
        "2026-Q3": (Decimal("100"), Decimal("0"), Decimal("50.00")),
        "2026-Q4": (Decimal("120"), Decimal("0"), Decimal("0")),
    }[period]
    resp = _run_year(repo, IN_QUARTER, monkeypatch, user=_user_with_role("SBU Manager"))
    assert resp.sbu_row.target_lakhs == Decimal("280")  # so far: Oct-Dec only
    assert (resp.sbu_row.planned_lakhs, resp.sbu_row.won_lakhs) == (Decimal("100"), Decimal("50.00"))


def _vivek_two_quarters():
    """Vivek's target 90 (Oct-Dec) and 96 (Jan-Mar); Won 45 and 7."""
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(rep, "Vivek")])
    repo.person_targets.side_effect = _by_period({"2026-Q3": {rep: Decimal("90")}, "2026-Q4": {rep: Decimal("96")}}, {})
    repo.won_by_person_account.side_effect = _by_window(
        [(rep, "Vivek", acc, None, None, Decimal("45.00"))], [(rep, "Vivek", acc, None, None, Decimal("7.00"))]
    )
    return repo


def test_person_row_is_target_so_far_won_so_far_and_percent(monkeypatch):
    # Today in Oct-Dec: Jan-Mar is still to come, so it adds nothing.
    resp = _run_year(_vivek_two_quarters(), IN_QUARTER, monkeypatch)
    (p,) = resp.people
    assert (p.target_lakhs, p.won_lakhs, p.percent_of_target) == (Decimal("90"), Decimal("45.00"), Decimal("50.00"))
    assert resp.won_lakhs == Decimal("45.00")


def test_person_row_adds_up_every_quarter_so_far(monkeypatch):
    (p,) = _run_year(_vivek_two_quarters(), date(2027, 2, 1), monkeypatch).people
    assert (p.target_lakhs, p.won_lakhs) == (Decimal("186"), Decimal("52.00"))


def test_person_percent_can_pass_100(monkeypatch):
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Vivek")],
        person_targets={rep: Decimal("10")},
        won_by_person_account=[(rep, "Vivek", acc, None, None, Decimal("50.00"))],
    )
    (p,) = _run_year(repo, date(2027, 2, 1), monkeypatch).people
    assert (p.target_lakhs, p.won_lakhs, p.percent_of_target) == (Decimal("20"), Decimal("100.00"), Decimal("500.00"))


def test_person_without_any_target_has_no_percent(monkeypatch):
    rep = uuid.uuid4()
    (p,) = _run_year(_repo(roster=[(rep, "Vivek")]), IN_QUARTER, monkeypatch).people
    assert p.target_lakhs is None and p.percent_of_target is None


def test_year_area_manager_table_follows_the_team_row(monkeypatch):
    am = _user_with_role("Area Manager")
    rep, acc = uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(rep, "Asha")],
        person_targets={am.id: Decimal("160")},
        won_by_person_account=[(rep, "Asha", acc, None, None, Decimal("20.00"))],
    )
    resp = _run_year(repo, date(2027, 2, 1), monkeypatch, user=am)
    assert resp.won_lakhs == Decimal("40.00")
    assert resp.team_row.target_lakhs == Decimal("320")
    assert resp.sbu_row is None
    repo.summary_totals.assert_not_called()


def test_year_rep_gets_no_summary_rows(monkeypatch):
    resp = _run_year(_repo(), IN_QUARTER, monkeypatch)
    assert resp.sbu_row is None and resp.company_row is None and resp.team_row is None


@pytest.mark.parametrize(("role", "has_company"), [("General Manager", True), ("SBU Manager", False)])
def test_year_company_row_only_for_gm_and_admin(monkeypatch, role, has_company):
    repo = _repo(active_sbu_targets={SBU_ID: Decimal("200")})
    resp = _run_year(
        repo, date(2027, 2, 1), monkeypatch, user=_user_with_role(role, sbu_id=None if has_company else SBU_ID)
    )
    assert (resp.company_row is not None) is has_company
    if has_company:
        assert resp.company_row.target_lakhs == Decimal("400")


def test_year_that_has_not_started_comes_back_empty_with_its_start_date(monkeypatch):
    # D6: FY 2027-28 starts 1 Apr 2027; nothing is fetched before then.
    repo = _repo(roster=[(uuid.uuid4(), "Vivek")])
    resp = _run_year(repo, IN_QUARTER, monkeypatch, fiscal_year=2027)
    assert (resp.not_started, resp.starts_on) == (True, date(2027, 4, 1))
    assert resp.people == [] and resp.won_lakhs == Decimal(0)
    assert resp.sbu_row is None and resp.company_row is None and resp.team_row is None
    repo.list_plans.assert_not_called()


def test_year_is_started_from_its_first_day(monkeypatch):
    resp = _run_year(_repo(), date(2027, 4, 1), monkeypatch, fiscal_year=2027)
    assert (resp.not_started, resp.starts_on) == (False, date(2027, 4, 1))


def test_year_in_progress_is_not_flagged_as_not_started(monkeypatch):
    assert _run_year(_repo(), IN_QUARTER, monkeypatch).not_started is False


# --- Target Planning roster (Target-Coverage-Roster plan) -------------------


def _roster(repo, monkeypatch, user=None):
    # The stubbed plans aren't ORM rows; tag each row's plan with the stub's id.
    monkeypatch.setattr(
        service_module,
        "TargetPlanResponse",
        SimpleNamespace(model_validate=lambda p: TargetPlanResponse.model_construct(id=p.id)),
    )
    user = user or _user_with_role("SBU Manager")
    return _service(repo).get_roster(SBU_ID, PERIOD, current_user=user)


def test_roster_lists_everyone_by_name_with_not_started_rows(monkeypatch):
    a, b = uuid.uuid4(), uuid.uuid4()
    plan = _plan(b, "asha", [(uuid.uuid4(), "H1", "40")], status="APPROVED")
    resp = _roster(_repo(roster=[(a, "Bala"), (b, "asha")], list_plans=[plan]), monkeypatch)
    assert [(p.display_name, p.plan_status) for p in resp.people] == [
        ("asha", RosterStatus.APPROVED),
        ("Bala", RosterStatus.NOT_STARTED),
    ]
    assert resp.people[0].plan.id is plan.id and resp.people[1].plan is None
    assert (resp.total_lakhs, resp.roster_count, resp.not_submitted_count) == (Decimal("40"), 2, 1)


def test_roster_rows_carry_who_they_report_to(monkeypatch):
    # D76: Team Plans lists a manager's team under them, like Target vs Actuals.
    am, rep = uuid.uuid4(), uuid.uuid4()
    repo = _repo(roster=[(am, "Basheer K"), (rep, "Shruthi")], managers_of={rep: am, am: None})
    resp = _roster(repo, monkeypatch)
    assert {p.display_name: p.manager_id for p in resp.people} == {"Basheer K": None, "Shruthi": am}


def test_roster_hides_someone_elses_draft_but_shows_your_own(monkeypatch):
    me = _user_with_role("SBU Manager")
    rep = uuid.uuid4()
    theirs = _plan(rep, "Ravi", [(uuid.uuid4(), "H1", "40")], status="DRAFT", previous="20")
    mine = _plan(me.id, "Me", [(uuid.uuid4(), "H2", "15")], status="DRAFT")
    resp = _roster(_repo(roster=[(rep, "Ravi"), (me.id, "Me")], list_plans=[theirs, mine]), monkeypatch, user=me)
    by_name = {p.display_name: p for p in resp.people}
    ravi, own = by_name["Ravi"], by_name["Me"]
    assert ravi.plan_status == RosterStatus.DRAFT
    assert (ravi.plan, ravi.previous_approved_total_lakhs, ravi.counted_lakhs) == (None, None, Decimal(0))
    assert own.plan.id is mine.id and own.counted_lakhs == Decimal(0)
    assert (resp.total_lakhs, resp.not_submitted_count) == (Decimal(0), 2)


def test_roster_counts_a_rejected_plan_as_nothing_even_after_an_approval(monkeypatch):
    # D10 on Target Planning too: approved at 30, revised to 45, rejected.
    vivek, nisha = uuid.uuid4(), uuid.uuid4()
    revision = _plan(vivek, "Vivek", [(uuid.uuid4(), "H1", "45")], status="REJECTED", previous="30")
    first_try = _plan(nisha, "Nisha", [(uuid.uuid4(), "H2", "25")], status="REJECTED")
    resp = _roster(_repo(roster=[(vivek, "Vivek"), (nisha, "Nisha")], list_plans=[revision, first_try]), monkeypatch)
    by_name = {p.display_name: p for p in resp.people}
    # The row still shows the plan asked for; nothing counts, and the last
    # approved total (30) is only carried for the text beside it.
    assert by_name["Vivek"].plan.id is revision.id
    assert (by_name["Vivek"].counted_lakhs, by_name["Vivek"].previous_approved_total_lakhs) == (
        Decimal("0"),
        Decimal("30"),
    )
    # A rejected first plan counts nothing and isn't submitted.
    assert by_name["Nisha"].counted_lakhs == Decimal(0)
    assert (resp.total_lakhs, resp.not_submitted_count) == (Decimal("0"), 2)


def test_roster_lists_a_former_member_after_the_team_and_outside_n_of_m(monkeypatch):
    # Moved SBU or deactivated: their plan still counts, so they get a row
    # (after the team) the total can be traced to -- but not in "N of M".
    asha, outsider = uuid.uuid4(), uuid.uuid4()
    plan = _plan(outsider, "Aaron", [(uuid.uuid4(), "H1", "12")], status="PENDING_APPROVAL")
    resp = _roster(_repo(roster=[(asha, "Asha")], list_plans=[plan]), monkeypatch)
    assert [(p.display_name, p.on_team) for p in resp.people] == [("Asha", True), ("Aaron", False)]
    assert resp.people[1].plan.id is plan.id and resp.people[1].counted_lakhs == Decimal("12")
    assert (resp.total_lakhs, resp.roster_count, resp.not_submitted_count) == (Decimal("12"), 1, 1)


def test_roster_leaves_out_a_former_members_private_draft(monkeypatch):
    outsider = uuid.uuid4()
    plan = _plan(outsider, "Ravi", [(uuid.uuid4(), "H1", "12")], status="DRAFT")
    resp = _roster(_repo(list_plans=[plan]), monkeypatch)
    assert resp.people == []
    assert (resp.total_lakhs, resp.roster_count) == (Decimal(0), 0)


def test_roster_and_target_vs_actuals_agree_on_people_statuses_and_total(monkeypatch):
    a, b, c, d, outsider = (uuid.uuid4() for _ in range(5))
    repo = _repo(
        roster=[(a, "Asha"), (b, "Bala"), (c, "Chitra"), (d, "Dev")],
        list_plans=[
            _plan(a, "Asha", [(uuid.uuid4(), "H1", "40")], status="APPROVED"),
            _plan(b, "Bala", [(uuid.uuid4(), "H2", "45")], status="REJECTED", previous="30"),
            _plan(c, "Chitra", [(uuid.uuid4(), "H3", "9")], status="DRAFT"),
            _plan(outsider, "Ravi", [], status="PENDING_APPROVAL", total="5"),
        ],
    )
    card = _run(repo, IN_QUARTER, monkeypatch)
    roster = _roster(repo, monkeypatch)
    team = [p for p in roster.people if p.on_team]
    assert [(p.display_name, p.plan_status) for p in team] == [(p.display_name, p.plan_status) for p in card.people]
    assert [p.counted_lakhs for p in team] == [p.planned_lakhs for p in card.people]
    # The former member's row is what makes the rows add up to the total.
    assert sum((p.counted_lakhs for p in roster.people), Decimal(0)) == roster.total_lakhs
    # Asha 40 + former member 5; Bala's rejected plan counts nothing (D10).
    assert roster.total_lakhs == card.planned_lakhs == Decimal("45")
    assert (roster.roster_count, roster.not_submitted_count) == (card.roster_count, card.not_submitted_count)


# --- D16: the General Manager plans only what he has not passed on ----------


def _gm_roster(monkeypatch, sbu_target, passed_on, gm_plan=None):
    gm, arun, nishad = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    repo = _repo(
        roster=[(gm, "Haroon", "General Manager"), (arun, "Arun"), (nishad, "Nishad")],
        active_sbu_targets={SBU_ID: sbu_target},
        person_targets={arun: Decimal(passed_on[0]), nishad: Decimal(passed_on[1])},
        list_plans=[
            _plan(arun, "Arun", [(uuid.uuid4(), "H1", "55")], status="APPROVED"),
            _plan(nishad, "Nishad", [(uuid.uuid4(), "H2", "40")], status="PENDING_APPROVAL"),
            *([_plan(gm, "Haroon", [(uuid.uuid4(), "H3", "5")], status=gm_plan)] if gm_plan else []),
        ],
    )
    user = _user_with_role("General Manager", sbu_id=None)
    return repo, _roster(repo, monkeypatch, user=user), user


def test_gm_who_passed_on_the_whole_target_has_nothing_to_plan_and_is_not_counted(monkeypatch):
    repo, roster, user = _gm_roster(monkeypatch, Decimal("100"), ("60", "40"))
    haroon = next(p for p in roster.people if p.display_name == "Haroon")
    assert (haroon.nothing_to_plan, haroon.plan_status) == (True, RosterStatus.NOT_STARTED)
    assert (roster.roster_count, roster.not_submitted_count) == (2, 0)
    # Target vs Actuals card says the same.
    card = _service(repo).get_target_vs_actual(SBU_ID, PERIOD, current_user=user)
    assert (card.roster_count, card.not_submitted_count) == (2, 0)
    # He still has his row on the card.
    assert "Haroon" in [p.display_name for p in card.people]


def test_gm_with_part_of_the_target_left_is_still_expected_to_plan(monkeypatch):
    _, roster, _ = _gm_roster(monkeypatch, Decimal("100"), ("60", "30"))
    haroon = next(p for p in roster.people if p.display_name == "Haroon")
    assert haroon.nothing_to_plan is False
    assert (roster.roster_count, roster.not_submitted_count) == (3, 1)


def test_gm_with_no_sbu_target_set_is_still_expected_to_plan(monkeypatch):
    _, roster, _ = _gm_roster(monkeypatch, None, ("60", "40"))
    assert next(p for p in roster.people if p.display_name == "Haroon").nothing_to_plan is False
    assert (roster.roster_count, roster.not_submitted_count) == (3, 1)


@pytest.mark.parametrize("plan_status", ["DRAFT", "REJECTED"])
def test_gm_with_an_unsent_plan_is_flagged_but_still_counts_as_not_submitted(monkeypatch, plan_status):
    # His row shows the Draft/Rejected chip, so the totals must not say nothing
    # is expected; the flag lets the plan pop-up warn before he sends it.
    _, roster, _ = _gm_roster(monkeypatch, Decimal("100"), ("60", "40"), gm_plan=plan_status)
    haroon = next(p for p in roster.people if p.display_name == "Haroon")
    assert (haroon.nothing_to_plan, haroon.plan_status) == (True, RosterStatus(plan_status))
    assert (roster.roster_count, roster.not_submitted_count) == (3, 1)


def test_gm_who_already_has_a_plan_shows_as_normal(monkeypatch):
    _, roster, _ = _gm_roster(monkeypatch, Decimal("100"), ("60", "40"), gm_plan="PENDING_APPROVAL")
    haroon = next(p for p in roster.people if p.display_name == "Haroon")
    assert (haroon.nothing_to_plan, haroon.plan_status) == (False, RosterStatus.PENDING_APPROVAL)
    assert (roster.roster_count, roster.not_submitted_count) == (3, 0)


# --- SBU target service -----------------------------------------------------


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        ("SBU Manager", True),
        ("General Manager", True),
        ("Area Manager", False),  # Annual Target Planning D34
        ("Sales Rep", False),
        ("Marketing User", False),
    ],
)
def test_who_may_read_sbu_targets(role, allowed):
    repo = MagicMock(spec=TargetVsActualRepository)
    repo.active_sbu_targets.return_value = {}
    service = SbuTargetService(repo)
    if allowed:
        assert service.list_by_period(PERIOD, current_user=_user_with_role(role)) == []
    else:
        with pytest.raises(AuthorizationError):
            service.list_by_period(PERIOD, current_user=_user_with_role(role))


def test_sbu_manager_reads_only_their_own_sbus_target():
    other = uuid.uuid4()
    repo = MagicMock(spec=TargetVsActualRepository)
    repo.active_sbu_targets.return_value = {SBU_ID: Decimal("200"), other: None}
    sbu_mgr = SbuTargetService(repo).list_by_period(PERIOD, current_user=_user_with_role("SBU Manager"))
    assert [(t.sbu_id, t.target_amount_lakhs) for t in sbu_mgr] == [(SBU_ID, Decimal("200"))]
    gm = SbuTargetService(repo).list_by_period(PERIOD, current_user=_user_with_role("General Manager", None))
    assert {t.sbu_id for t in gm} == {SBU_ID, other}


# --- repository SQL ---------------------------------------------------------


def _sql_of(method: str, *args) -> str:
    db = MagicMock()
    db.execute.return_value.all.return_value = []
    getattr(TargetVsActualRepository(db), method)(*args)
    stmt = db.execute.call_args.args[0]
    return str(stmt.compile(compile_kwargs={"literal_binds": True}))


def test_expected_counts_only_active_and_weights_by_probability():
    sql = _sql_of("expected_by_person", _user_with_role("Admin"), SBU_ID, None, date(2026, 12, 31))
    assert "'ACTIVE'" in sql
    assert "win_probability" in sql
    assert "expected_closure_date <=" in sql


@pytest.mark.parametrize(
    ("method", "args"),
    [
        ("won_by_person_account", (WIN_START, WIN_END)),
        ("won_by_person_brand", (WIN_START, WIN_END)),
        ("expected_by_person", (None, date(2026, 12, 31))),
        ("po_received_by_person", (date(2026, 10, 1), date(2026, 12, 31))),
    ],
)
def test_per_person_figures_credit_split_shares_or_the_owner(method, args):
    # BR-FIN-09: split rows, else the owner at 100 %; the person joined and
    # scoped is the credited one, not the owner.
    sql = _sql_of(method, _user_with_role("Admin"), SBU_ID, *args)
    assert "FROM split" in sql
    assert "split_percentage" in sql
    # The split rows are only this SBU's, and "has no split" is checked
    # against each Opportunity's own split rows.
    assert "FROM split JOIN opportunity ON opportunity.id = split.opportunity_id" in sql
    assert "split.opportunity_id = opportunity.id" in sql
    assert "NOT (EXISTS" in sql
    assert "user_profile.id = credit.user_id" in sql
    assert "* credit.pct" in sql
    # The owner is only credited when they have no split rows (never at 0 %).
    assert "split.user_id = opportunity.owner_id" not in sql
    assert " 0 AS anon" not in sql


def test_won_by_person_is_status_won():
    sql = _sql_of("won_by_person_account", _user_with_role("Admin"), SBU_ID, WIN_START, WIN_END)
    assert "'WON'" in sql


def test_sales_rep_is_scoped_to_own_credit():
    rep = _user_with_role("Sales Rep")
    sql = _sql_of("won_by_person_account", rep, SBU_ID, WIN_START, WIN_END)
    assert "user_profile.id = credit.user_id" in sql
    assert rep.id.hex in sql.replace("-", "")


def test_missing_date_counts_stay_with_the_owner():
    for method, args in (
        ("undated_counts", ()),
        ("no_po_date_counts", (WIN_START, WIN_END)),
    ):
        db = MagicMock()
        db.execute.return_value.all.return_value = []
        repo = TargetVsActualRepository(db)
        if method == "no_po_date_counts":
            repo.no_po_date_counts(_user_with_role("Admin"), SBU_ID, *args, include_open=True)
        else:
            repo.undated_counts(_user_with_role("Admin"), SBU_ID)
        sql = str(db.execute.call_args.args[0].compile(compile_kwargs={"literal_binds": True}))
        assert "split" not in sql
        assert "user_profile.id = opportunity.owner_id" in sql


def test_brand_won_skips_lines_without_a_product():
    sql = _sql_of("won_by_person_brand", _user_with_role("Admin"), SBU_ID, WIN_START, WIN_END)
    assert "JOIN product" in sql
    assert "JOIN brand" in sql


def test_po_received_is_by_po_date_and_excludes_lost():
    sql = _sql_of("po_received_by_person", _user_with_role("Admin"), SBU_ID, date(2026, 10, 1), date(2026, 12, 31))
    assert "po_date >= '2026-10-01'" in sql
    assert "po_date <= '2026-12-31'" in sql
    assert "!= 'LOST'" in sql


def _no_po_date_sql(include_open: bool) -> str:
    db = MagicMock()
    db.execute.return_value.all.return_value = []
    TargetVsActualRepository(db).no_po_date_counts(
        _user_with_role("Admin"), SBU_ID, WIN_START, WIN_END, include_open=include_open
    )
    return str(db.execute.call_args.args[0].compile(compile_kwargs={"literal_binds": True}))


def test_no_po_date_counts_open_past_order_and_won_in_quarter():
    sql = _no_po_date_sql(include_open=True)
    assert "po_date IS NULL" in sql
    assert "display_order >= 70" in sql
    assert "'WON'" in sql
    assert "closed_at >=" in sql


def test_no_po_date_counts_outside_current_quarter_are_won_in_quarter_only():
    sql = _no_po_date_sql(include_open=False)
    assert "display_order >= 70" not in sql
    assert "closed_at >=" in sql


def test_active_sbu_targets_come_from_the_brand_total_function():
    # Brand figures are Admin/GM-only under RLS, so the SBU total is read
    # through cabio_app_sbu_targets() (migration 0062, D47, D26).
    db = MagicMock()
    db.execute.return_value.all.return_value = [SimpleNamespace(sbu_id=SBU_ID, target_amount_lakhs=Decimal("12.5"))]
    assert TargetVsActualRepository(db).active_sbu_targets(PERIOD) == {SBU_ID: Decimal("12.5")}
    stmt, params = db.execute.call_args.args
    assert "cabio_app_sbu_targets(:period)" in str(stmt)
    assert params == {"period": PERIOD}


def test_person_targets_are_for_the_sbu_and_quarter():
    sql = _sql_of("person_targets", SBU_ID, PERIOD)
    assert "FROM person_quarter_target" in sql
    assert f"'{PERIOD}'" in sql
    assert SBU_ID.hex in sql.replace("-", "")


def _summary_sql(sbu_id) -> str:
    db = MagicMock()
    db.execute.return_value.one.return_value = (0, 0, 0)
    TargetVsActualRepository(db).summary_totals(
        PERIOD, date(2026, 10, 1), date(2026, 12, 31), WIN_START, WIN_END, sbu_id=sbu_id
    )
    assert db.execute.call_count == 1  # one round trip
    return str(db.execute.call_args.args[0].compile(compile_kwargs={"literal_binds": True})).replace("-", "")


def test_summary_totals_are_not_narrowed_to_the_callers_team():
    sql = _summary_sql(SBU_ID)
    # No owner scope by the caller; only the counting rule (D5), decided by
    # the reporting line: the GM, no manager, or a manager who is Admin/GM.
    assert "user_profile.manager_id IS NULL" in sql
    # The two roles come from a set, so their order varies from run to run.
    assert any(f"role_name IN ({r})" in sql for r in ("'General Manager', 'Admin'", "'Admin', 'General Manager'"))
    assert "user_profile.id = " not in sql
    assert SBU_ID.hex in sql
    # D10: a rejected plan counts nothing, so the SQL no longer mentions it.
    assert "'REJECTED'" not in sql and "previous_approved_total_lakhs" not in sql
    assert "FILTER (WHERE" in sql



def test_company_summary_totals_cover_every_sbu():
    sql = _summary_sql(None)
    assert "opportunity.sbu_id =" not in sql
    assert "target_plan.sbu_id =" not in sql


def test_roster_is_active_non_admin_members_plus_the_gm():
    sql = _sql_of("roster", _user_with_role("Admin"), SBU_ID)
    assert "is_active IS NOT false" in sql
    assert "role_name != 'Admin'" in sql
    assert "'General Manager'" in sql
    assert SBU_ID.hex in sql.replace("-", "")


def test_roster_for_sales_rep_hides_colleagues():
    # Hide-check: a rep's roster is narrowed to their own row.
    rep = _user_with_role("Sales Rep")
    sql = _sql_of("roster", rep, SBU_ID).replace("-", "")
    assert f"user_profile.id = '{rep.id.hex}'" in sql


def _plans_sql(user) -> str:
    db = MagicMock()
    db.scalars.return_value.all.return_value = []
    TargetVsActualRepository(db).list_plans(user, SBU_ID, PERIOD)
    stmt = db.scalars.call_args.args[0]
    return str(stmt.compile(compile_kwargs={"literal_binds": True})).replace("-", "")


def test_plans_listed_in_every_status_and_joined_to_owner():
    # Draft and rejected plans are fetched for their status; the service hides their figures.
    sql = _plans_sql(_user_with_role("Admin"))
    assert "JOIN user_profile" in sql
    assert "target_plan.status IN" not in sql


def test_plans_for_admin_are_not_narrowed_by_owner():
    admin = _user_with_role("Admin")
    assert admin.id.hex not in _plans_sql(admin)


def test_plans_for_sales_rep_hide_colleagues():
    rep = _user_with_role("Sales Rep")
    assert rep.id.hex in _plans_sql(rep)


def test_plans_for_sbu_manager_are_narrowed_to_their_sbu():
    manager = _user_with_role("SBU Manager")
    sql = _plans_sql(manager)
    assert "user_profile.sbu_id" in sql
    assert manager.id.hex in sql
