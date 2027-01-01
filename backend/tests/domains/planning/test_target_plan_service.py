import uuid
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AuthorizationError, ConflictError, NotFoundError, ValidationError
from app.core.periods import period_bounds
from app.domains.notification.service import NotificationService
from app.domains.organization.models import UserProfile
from app.domains.planning.models import BrandVendorTarget, TargetPlan
from app.domains.planning.repository import (
    BrandVendorTargetRepository,
    TargetPlanRepository,
    TargetVsActualRepository,
)
from app.domains.planning.schemas import (
    BrandSplitEntry,
    BrandVendorTargetSet,
    PlanAccountEntry,
    PlanWarningKind,
    TargetPlanCreate,
    TargetPlanUpdate,
    VisitFrequency,
)
from app.domains.planning.service import BrandVendorTargetService, TargetPlanService

SBU_ID = uuid.uuid4()
ZONE_ID = uuid.uuid4()
# The version of a plan the approver's screen loaded (stale-approval check).
PLAN_UPDATED_AT = datetime(2026, 9, 30, 10, 0, tzinfo=UTC)


def _entries(*amounts: str, account_ids: list[uuid.UUID] | None = None) -> list[PlanAccountEntry]:
    """One plan line per amount, each for a fresh hospital (or the given ids)."""
    ids = account_ids or [uuid.uuid4() for _ in amounts]
    return [
        PlanAccountEntry(account_id=i, planned_amount_lakhs=Decimal(a), visit_frequency=VisitFrequency.MONTHLY)
        for i, a in zip(ids, amounts, strict=True)
    ]


def _make_account(account_id: uuid.UUID, *, potential: str = "MEDIUM", name: str | None = None) -> MagicMock:
    account = MagicMock()
    account.id = account_id
    account.name = name or f"Hospital {str(account_id)[:4]}"
    account.business_potential = potential
    return account


def _make_user(role_name: str, **overrides) -> MagicMock:
    zone = MagicMock()
    zone.zone_id = ZONE_ID
    defaults = {"id": uuid.uuid4(), "manager_id": None, "zones": [zone], "sbu_id": SBU_ID}
    defaults.update(overrides)
    user = MagicMock(spec=UserProfile)
    for k, v in defaults.items():
        setattr(user, k, v)
    role = MagicMock()
    role.role_name = role_name
    user.role = role
    return user


def _make_target_plan(**overrides) -> MagicMock:
    defaults = {
        "id": uuid.uuid4(),
        "user_id": uuid.uuid4(),
        "sbu_id": SBU_ID,
        "planning_period": "2026-Q3",
        "target_amount_lakhs": Decimal("50.00"),
        "status": "PENDING_APPROVAL",
        "approved_by": None,
        "approved_at": None,
        "decision_note": None,
        "previous_approved_total_lakhs": None,
        "team_amount_lakhs": None,
        "updated_at": PLAN_UPDATED_AT,
    }
    defaults.update(overrides)
    target_plan = MagicMock(spec=TargetPlan)
    for k, v in defaults.items():
        setattr(target_plan, k, v)
    return target_plan


def _make_repo(**overrides) -> MagicMock:
    repo = MagicMock(spec=TargetPlanRepository)
    repo.db = MagicMock()
    repo.get_by_user_sbu_period.return_value = None
    repo.create.side_effect = lambda obj: obj
    repo.update.side_effect = lambda obj: obj
    # Every hospital exists, is MEDIUM, and is inside the caller's territory,
    # unless a test overrides these.
    repo.get_accounts_by_ids.side_effect = lambda ids: [_make_account(i) for i in ids]
    repo.account_ids_outside_zones.return_value = set()
    repo.find_overlaps.return_value = []
    for k, v in overrides.items():
        setattr(repo, k, v)
    # Revise and approve/reject read through the row-locked variant; tests
    # that stub get_by_id get the same plan back from it.
    if "get_by_id" in overrides and "get_by_id_for_update" not in overrides:
        repo.get_by_id_for_update = overrides["get_by_id"]
    return repo


def _make_brand_repo(*, has_brands: bool = False) -> MagicMock:
    brand_repo = MagicMock()
    brand_repo.has_active_brand.return_value = has_brands
    return brand_repo


def _make_service(
    repo: MagicMock,
    *,
    has_brands: bool = False,
    notification_service: MagicMock | None = None,
    roster_repository: MagicMock | None = None,
) -> TargetPlanService:
    """Tests that don't care about brand splits default to `has_brands=False`
    -- _apply_brand_splits becomes a no-op, preserving pre-Brand-Level-
    Target-Planning behavior for every unrelated test. Only TestBrandSplits
    below passes has_brands=True."""
    return TargetPlanService(
        repository=repo,
        brand_repository=_make_brand_repo(has_brands=has_brands),
        notification_service=notification_service or MagicMock(spec=NotificationService),
        roster_repository=roster_repository or MagicMock(),
    )


class TestCreateTargetPlan:
    def test_creates_pending_approval_row(self):
        repo = _make_repo()
        service = _make_service(repo)
        current_user = _make_user("Sales Staff")
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"))

        result, _warnings = service.create_target_plan(data, current_user=current_user)

        assert result.status == "PENDING_APPROVAL"
        assert result.user_id == current_user.id

    def test_raises_conflict_when_already_set(self):
        repo = _make_repo(get_by_user_sbu_period=MagicMock(return_value=_make_target_plan()))
        service = _make_service(repo)
        current_user = _make_user("Sales Staff")
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"))

        with pytest.raises(ConflictError, match="already have a plan"):
            service.create_target_plan(data, current_user=current_user)


class TestGeneralManagerWithNothingToPlan:
    """Target Plan Fixes D16: a General Manager who passed the whole SBU target
    on can't start a plan for that quarter."""

    @staticmethod
    def _roster_repo(gm: MagicMock, sbu_target: str, nishad_target: str) -> MagicMock:
        arun, nishad = uuid.uuid4(), uuid.uuid4()
        roster_repo = MagicMock(spec=TargetVsActualRepository)
        roster_repo.roster.return_value = [
            (gm.id, "Haroon", "General Manager"),
            (arun, "Arun", "Area Manager"),
            (nishad, "Nishad", "Area Manager"),
        ]
        roster_repo.list_plans.return_value = []
        roster_repo.counting_owner_ids.side_effect = lambda ids: set(ids)
        roster_repo.active_sbu_targets.return_value = {SBU_ID: Decimal(sbu_target)}
        roster_repo.person_targets.return_value = {arun: Decimal("60"), nishad: Decimal(nishad_target)}
        return roster_repo

    def test_cannot_start_a_plan_when_the_whole_target_is_passed_on(self):
        gm = _make_user("General Manager", sbu_id=None)
        repo = _make_repo()
        service = _make_service(repo, roster_repository=self._roster_repo(gm, "100", "40"))
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q4", accounts=_entries("5"))

        with pytest.raises(ValidationError, match="nothing left for you to plan"):
            service.create_target_plan(data, current_user=gm)

        repo.create.assert_not_called()

    def test_can_start_a_plan_when_part_of_the_target_is_left(self):
        gm = _make_user("General Manager", sbu_id=None)
        service = _make_service(_make_repo(), roster_repository=self._roster_repo(gm, "100", "35"))
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q4", accounts=_entries("5"))

        result, _warnings = service.create_target_plan(data, current_user=gm)

        assert result.status == "PENDING_APPROVAL"

    def test_other_roles_are_not_checked(self):
        roster_repo = MagicMock(spec=TargetVsActualRepository)
        service = _make_service(_make_repo(), roster_repository=roster_repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q4", accounts=_entries("5"))

        service.create_target_plan(data, current_user=_make_user("SBU Manager"))

        roster_repo.roster.assert_not_called()


class TestTeamAmount:
    """Target Plan Fixes D2: the manager's "My team" amount."""

    def test_create_adds_the_team_amount_to_the_plan_total(self):
        repo = _make_repo(has_direct_reports=MagicMock(return_value=True))
        service = _make_service(repo)
        manager = _make_user("Area Manager")
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"), team_amount_lakhs=Decimal("30")
        )

        result, _warnings = service.create_target_plan(data, current_user=manager)

        assert result.target_amount_lakhs == Decimal("80")
        assert result.team_amount_lakhs == Decimal("30")
        repo.has_direct_reports.assert_called_once_with(manager.id, SBU_ID)

    def test_create_without_the_amount_leaves_it_empty(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"))

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.target_amount_lakhs == Decimal("50")
        assert result.team_amount_lakhs is None
        repo.has_direct_reports.assert_not_called()

    def test_someone_with_no_reports_cannot_set_it(self):
        repo = _make_repo(has_direct_reports=MagicMock(return_value=False))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"), team_amount_lakhs=Decimal("10")
        )

        with pytest.raises(ValidationError, match="people reporting to them"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))

    @pytest.mark.parametrize("role_name", ["Admin", "General Manager"])
    def test_admin_and_general_manager_cannot_set_it(self, role_name):
        repo = _make_repo(has_direct_reports=MagicMock(return_value=True))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"), team_amount_lakhs=Decimal("10")
        )

        with pytest.raises(ValidationError, match="Admin and General Manager"):
            service.create_target_plan(data, current_user=_make_user(role_name))

    def test_negative_amount_is_refused_by_the_schema(self):
        with pytest.raises(ValueError):
            TargetPlanCreate(
                sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"), team_amount_lakhs=Decimal("-1")
            )

    def test_submit_judges_the_combined_total(self):
        """Hospitals at ₹0 plus a team amount is a plan above zero."""
        repo = _make_repo(has_direct_reports=MagicMock(return_value=True))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("0"), team_amount_lakhs=Decimal("25")
        )

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Area Manager"))

        assert result.target_amount_lakhs == Decimal("25")
        assert result.status == "PENDING_APPROVAL"

    def test_revision_recomputes_the_total_and_can_clear_the_amount(self):
        owner = _make_user("Area Manager")
        target_plan = _make_target_plan(user_id=owner.id, team_amount_lakhs=Decimal("30"))
        repo = _make_repo(
            get_by_id=MagicMock(return_value=target_plan), has_direct_reports=MagicMock(return_value=True)
        )
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id,
            TargetPlanUpdate(accounts=_entries("60"), team_amount_lakhs=Decimal("20"), change_note="More team"),
            current_user=owner,
        )
        assert result.target_amount_lakhs == Decimal("80")
        assert result.team_amount_lakhs == Decimal("20")

        result, _warnings = service.update_target_plan(
            target_plan.id,
            TargetPlanUpdate(accounts=_entries("60"), change_note="Dropped"),
            current_user=owner,
        )
        assert result.target_amount_lakhs == Decimal("60")
        assert result.team_amount_lakhs is None

    def test_brand_split_must_cover_hospitals_plus_team_amount(self):
        brand_id = uuid.uuid4()
        repo = _make_repo(has_direct_reports=MagicMock(return_value=True))
        service = _make_service(repo, has_brands=True)
        manager = _make_user("Area Manager")

        def make(split):
            return TargetPlanCreate(
                sbu_id=SBU_ID,
                planning_period="2026-Q3",
                accounts=_entries("50"),
                team_amount_lakhs=Decimal("30"),
                brand_splits=[
                    BrandSplitEntry(
                        brand_id=brand_id,
                        split_amount_lakhs=Decimal(split),
                        team_split_amount_lakhs=Decimal("30"),
                    )
                ],
            )

        with pytest.raises(ValidationError, match="plan total"):
            service.create_target_plan(make("50"), current_user=manager)
        result, _warnings = service.create_target_plan(make("80"), current_user=manager)
        assert result.target_amount_lakhs == Decimal("80")


class TestMyTeamBrandSplit:
    """Brand Targets per Person D12, D23: the "My Team" part of each brand."""

    @staticmethod
    def _plan(*team_parts: str | None, submit: bool = True) -> TargetPlanCreate:
        """Customers ₹50 plus "My team" ₹30, over two brands of ₹40 each."""
        return TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            team_amount_lakhs=Decimal("30"),
            brand_splits=[
                BrandSplitEntry(
                    brand_id=uuid.uuid4(),
                    split_amount_lakhs=Decimal("40"),
                    team_split_amount_lakhs=None if part is None else Decimal(part),
                )
                for part in team_parts
            ],
            submit=submit,
        )

    @staticmethod
    def _service():
        repo = _make_repo(has_direct_reports=MagicMock(return_value=True))
        return repo, _make_service(repo, has_brands=True)

    def test_submit_saves_each_brands_team_part(self):
        repo, service = self._service()

        service.create_target_plan(self._plan("25", "5"), current_user=_make_user("Area Manager"))

        _plan, saved = repo.replace_brand_splits.call_args[0]
        assert [(amount, team) for _brand, amount, team in saved] == [
            (Decimal("40"), Decimal("25")),
            (Decimal("40"), Decimal("5")),
        ]

    @pytest.mark.parametrize("parts", [("25", "0"), ("40", "5")])
    def test_submit_refuses_team_parts_that_dont_add_up(self, parts):
        repo, service = self._service()

        with pytest.raises(ValidationError, match="My Team"):
            service.create_target_plan(self._plan(*parts), current_user=_make_user("Area Manager"))

        repo.replace_brand_splits.assert_not_called()

    def test_an_app_loaded_before_stage_2_is_told_to_refresh(self):
        repo, service = self._service()

        with pytest.raises(ValidationError, match="Refresh the app"):
            service.create_target_plan(self._plan(None, None), current_user=_make_user("Area Manager"))

        repo.replace_brand_splits.assert_not_called()

    def test_a_draft_may_be_incomplete(self):
        repo, service = self._service()

        service.create_target_plan(self._plan("10", None, submit=False), current_user=_make_user("Area Manager"))

        _plan, saved = repo.replace_brand_splits.call_args[0]
        assert [team for _brand, _amount, team in saved] == [Decimal("10"), None]

    def test_team_part_above_the_brand_figure_is_refused_by_the_schema(self):
        with pytest.raises(ValueError, match="My Team"):
            BrandSplitEntry(
                brand_id=uuid.uuid4(), split_amount_lakhs=Decimal("10"), team_split_amount_lakhs=Decimal("11")
            )


class TestUpdateTargetPlan:
    def test_owner_can_revise_own_target(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("75"), change_note="Revised"), current_user=owner
        )

        assert result.target_amount_lakhs == Decimal("75")
        assert result.status == "PENDING_APPROVAL"

    def test_revising_an_approved_target_resets_to_pending(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id, status="APPROVED", approved_by=uuid.uuid4(), approved_at="2026-09-01"
        )
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("80"), change_note="Revised"), current_user=owner
        )

        assert result.status == "PENDING_APPROVAL"
        assert result.approved_by is None
        assert result.approved_at is None

    def test_revising_a_rejected_target_resets_to_pending(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id,
            status="REJECTED",
            approved_by=uuid.uuid4(),
            approved_at="2026-09-01",
            decision_note="Too low for this territory",
        )
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("80"), change_note="Revised"), current_user=owner
        )

        assert result.status == "PENDING_APPROVAL"
        assert result.approved_by is None
        assert result.approved_at is None
        assert result.decision_note is None

    def test_non_owner_cannot_revise(self):
        owner = _make_user("Sales Staff")
        other = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="only revise your own"):
            service.update_target_plan(
                target_plan.id, TargetPlanUpdate(accounts=_entries("99"), change_note="Revised"), current_user=other
            )

    def test_raises_not_found(self):
        repo = _make_repo(get_by_id=MagicMock(return_value=None))
        service = _make_service(repo)

        with pytest.raises(NotFoundError, match="This plan no longer exists"):
            service.update_target_plan(
                uuid.uuid4(),
                TargetPlanUpdate(accounts=_entries("1"), change_note="Revised"),
                current_user=_make_user("Sales Staff"),
            )


class TestApproveOrRejectTargetPlan:
    def test_resolved_manager_can_approve(self):
        manager = _make_user("Area Manager")
        subordinate = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate  # get_approver_id looks up subordinate.manager_id
        service = _make_service(repo)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.status == "APPROVED"
        assert result.approved_by == manager.id

    def test_unrelated_peer_cannot_approve(self):
        subordinate = _make_user("Sales Staff", manager_id=uuid.uuid4())
        peer = _make_user("Area Manager")  # a different manager, not subordinate's own
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="authorized"):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=peer, expected_updated_at=PLAN_UPDATED_AT
            )

    def test_sales_staff_cannot_approve_a_peer(self):
        subordinate = _make_user("Sales Staff", manager_id=uuid.uuid4())
        another_staff = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="authorized"):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=another_staff, expected_updated_at=PLAN_UPDATED_AT
            )

    def test_admin_can_approve_a_subordinate_target(self):
        subordinate = _make_user("Area Manager", manager_id=uuid.uuid4())
        admin = _make_user("Admin")
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=admin, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.status == "APPROVED"
        assert result.approved_by == admin.id

    def test_gm_cannot_approve_their_own_target(self):
        """Top-of-chain case: GM has no manager_id, so get_approver_id returns
        None -- and the Admin/GM overlay override must not let GM approve
        themselves either (resolved 2026-09-16: nobody approves their own row)."""
        gm = _make_user("General Manager", manager_id=None)
        target_plan = _make_target_plan(user_id=gm.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = gm  # get_approver_id(gm.id) -> gm.manager_id -> None
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="authorized"):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=gm, expected_updated_at=PLAN_UPDATED_AT
            )

    def test_admin_can_approve_the_gms_own_target(self):
        """The other half of the top-of-chain case: since GM can't approve
        themselves, the only path left is another Admin/GM user who isn't
        the row's own owner -- in practice, the separate Admin account."""
        gm = _make_user("General Manager", manager_id=None)
        admin = _make_user("Admin")
        target_plan = _make_target_plan(user_id=gm.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = gm
        service = _make_service(repo)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=admin, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.status == "APPROVED"
        assert result.approved_by == admin.id

    def test_reject_sets_status_rejected(self):
        manager = _make_user("Area Manager")
        subordinate = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="REJECTED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.status == "REJECTED"

    def test_reject_with_note_persists_it_on_the_row(self):
        manager = _make_user("Area Manager")
        subordinate = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=subordinate.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        result = service.approve_or_reject_target_plan(
            target_plan.id,
            status="REJECTED",
            current_user=manager,
            note="Too low for this territory",
            expected_updated_at=PLAN_UPDATED_AT,
        )

        assert result.decision_note == "Too low for this territory"


class TestStaleApproval:
    """BR-PL-08: the approver decides only on the latest version, and only
    while it's waiting for approval (/code-review 2026-09-29)."""

    def _setup(self, **plan_overrides):
        manager = _make_user("Area Manager")
        owner = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=owner.id, **plan_overrides)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        return _make_service(repo), repo, target_plan, manager

    @pytest.mark.parametrize("status", ["APPROVED", "REJECTED"])
    def test_changed_since_loaded_is_refused(self, status):
        service, repo, target_plan, manager = self._setup(updated_at=PLAN_UPDATED_AT + timedelta(minutes=5))

        with pytest.raises(ConflictError, match="changed this plan while you were reviewing"):
            service.approve_or_reject_target_plan(
                target_plan.id, status=status, current_user=manager, expected_updated_at=PLAN_UPDATED_AT
            )
        repo.update.assert_not_called()

    @pytest.mark.parametrize("current_status", ["APPROVED", "REJECTED"])
    def test_already_decided_is_refused(self, current_status):
        service, repo, target_plan, manager = self._setup(status=current_status)

        with pytest.raises(ConflictError, match="no longer waiting for approval"):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
            )
        repo.update.assert_not_called()

    def test_same_moment_in_indian_time_is_accepted(self):
        service, _repo, target_plan, manager = self._setup()
        ist = PLAN_UPDATED_AT.astimezone(timezone(timedelta(hours=5, minutes=30)))

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=ist
        )

        assert result.status == "APPROVED"

    def test_every_revision_moves_updated_at(self):
        """A hospital-only edit changes no plan column, so updated_at must be
        set explicitly or the approver's check would miss it."""
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        service.update_target_plan(
            target_plan.id,
            TargetPlanUpdate(accounts=_entries("50"), change_note="Swapped a hospital"),
            current_user=owner,
        )

        assert target_plan.updated_at is not PLAN_UPDATED_AT
        repo.db.refresh.assert_called_once_with(target_plan, ["updated_at"])

    def test_revise_and_decide_both_take_the_row_lock(self):
        """So a save and an approval landing at the same instant can't both
        pass their checks (/code-review 2026-09-30)."""
        manager = _make_user("Area Manager")
        owner = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=owner.id)
        repo = _make_repo(get_by_id_for_update=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        service = _make_service(repo)

        service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("50"), change_note="Added one"), current_user=owner
        )
        target_plan.updated_at = PLAN_UPDATED_AT
        service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        assert repo.get_by_id_for_update.call_count == 2
        repo.get_by_id.assert_not_called()


class TestOwnSbu:
    def test_sales_staff_cannot_plan_another_sbu(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=uuid.uuid4(), planning_period="2026-Q3", accounts=_entries("10"))

        with pytest.raises(AuthorizationError, match="your own SBU"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))
        repo.create.assert_not_called()

    @pytest.mark.parametrize("role_name", ["Admin", "General Manager"])
    def test_admin_and_gm_may_plan_any_sbu(self, role_name):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=uuid.uuid4(), planning_period="2026-Q3", accounts=_entries("10"))

        result, _warnings = service.create_target_plan(data, current_user=_make_user(role_name, sbu_id=None))

        assert result.status == "PENDING_APPROVAL"


class TestAmountPrecision:
    def test_hospital_amount_with_three_decimals_is_refused(self):
        with pytest.raises(ValueError):
            _entries("1.005")

    def test_brand_split_with_three_decimals_is_refused(self):
        with pytest.raises(ValueError):
            BrandSplitEntry(brand_id=uuid.uuid4(), split_amount_lakhs=Decimal("1.005"))


class TestListPendingApprovalForApprover:
    def test_non_overlay_caller_does_not_request_orphaned_rows(self):
        manager = _make_user("Area Manager")
        repo = _make_repo(list_pending_approval_for_approver=MagicMock(return_value=[]))
        service = _make_service(repo)

        service.list_pending_approval_for_approver(manager)

        repo.list_pending_approval_for_approver.assert_called_once_with(
            manager.id, include_orphaned=False
        )

    def test_admin_caller_requests_orphaned_rows_too(self):
        admin = _make_user("Admin")
        repo = _make_repo(list_pending_approval_for_approver=MagicMock(return_value=[]))
        service = _make_service(repo)

        service.list_pending_approval_for_approver(admin)

        repo.list_pending_approval_for_approver.assert_called_once_with(
            admin.id, include_orphaned=True
        )

    def test_gm_caller_requests_orphaned_rows_too(self):
        gm = _make_user("General Manager")
        repo = _make_repo(list_pending_approval_for_approver=MagicMock(return_value=[]))
        service = _make_service(repo)

        service.list_pending_approval_for_approver(gm)

        repo.list_pending_approval_for_approver.assert_called_once_with(
            gm.id, include_orphaned=True
        )


class TestGetBrandRollups:
    """/code-review 2026-09-23: committed_total is already narrowed by the
    caller's own RLS visibility, not the true team total, so this must stay
    Admin/GM only -- matching the Brand Target Tracking screen it feeds."""

    def test_admin_can_fetch_rollups(self):
        brand_id = uuid.uuid4()
        repo = _make_repo(get_brand_rollups=MagicMock(return_value={brand_id: Decimal("50")}))
        service = _make_service(repo)
        admin = _make_user("Admin")

        totals = service.get_brand_rollups([brand_id], "2026-Q3", current_user=admin)

        assert totals == {brand_id: Decimal("50")}
        repo.get_brand_rollups.assert_called_once_with([brand_id], "2026-Q3")

    def test_sales_staff_cannot_fetch_rollups(self):
        repo = _make_repo()
        service = _make_service(repo)
        staff = _make_user("Sales Staff")

        with pytest.raises(AuthorizationError, match="Admin/GM"):
            service.get_brand_rollups([uuid.uuid4()], "2026-Q3", current_user=staff)

        repo.get_brand_rollups.assert_not_called()


class TestGetBrandWon:
    """D20, D33."""

    def test_asks_for_the_quarter_by_its_indian_dates(self):
        brand_id = uuid.uuid4()
        repo = _make_repo(won_by_brand=MagicMock(return_value={brand_id: Decimal("120")}))
        service = _make_service(repo)

        totals = service.get_brand_won([brand_id], "2026-Q3", current_user=_make_user("General Manager"))

        assert totals == {brand_id: Decimal("120")}
        repo.won_by_brand.assert_called_once_with(
            [brand_id], *period_bounds(date(2026, 10, 1), date(2026, 12, 31))
        )

    def test_no_figure_before_targets_started(self):
        repo = _make_repo()
        service = _make_service(repo)

        assert service.get_brand_won([uuid.uuid4()], "2026-Q2", current_user=_make_user("Admin")) is None
        repo.won_by_brand.assert_not_called()

    def test_sales_staff_cannot_see_it(self):
        repo = _make_repo()
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="Admin/GM"):
            service.get_brand_won([uuid.uuid4()], "2026-Q3", current_user=_make_user("Sales Staff"))

        repo.won_by_brand.assert_not_called()


class TestListTeamTargets:
    def test_delegates_to_repository(self):
        rows = [_make_target_plan(), _make_target_plan()]
        repo = _make_repo(list_by_sbu_and_period=MagicMock(return_value=rows))
        service = _make_service(repo)

        viewer = _make_user("Area Manager")

        result = service.list_team_targets(SBU_ID, "2026-Q3", current_user=viewer)

        assert result == rows
        repo.list_by_sbu_and_period.assert_called_once_with(SBU_ID, "2026-Q3", viewer_id=viewer.id)


class TestDeleteTargetPlan:
    def test_owner_can_delete_own(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        service.delete_target_plan(target_plan.id, current_user=owner)

        repo.delete.assert_called_once_with(target_plan)

    def test_non_owner_non_overlay_cannot_delete(self):
        owner = _make_user("Sales Staff")
        other = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        with pytest.raises(AuthorizationError, match="only delete your own"):
            service.delete_target_plan(target_plan.id, current_user=other)


class TestBrandSplits:
    """docs/Brand-Level-Target-Planning-Implementation-Plan.md decisions #1
    and #3 -- splitting is mandatory whenever the SBU has an active brand
    (enforced server-side, not just the frontend's dialog gate -- /code-
    review 2026-09-23), splits must sum to exactly the total, and a
    split-only revision on an APPROVED plan resets approval the same as a
    total change."""

    def test_create_with_matching_split_sum_succeeds(self):
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        current_user = _make_user("Sales Staff")
        brand_a, brand_b = uuid.uuid4(), uuid.uuid4()
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            brand_splits=[
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("30")),
                BrandSplitEntry(brand_id=brand_b, split_amount_lakhs=Decimal("20")),
            ],
        )

        service.create_target_plan(data, current_user=current_user)

        repo.replace_brand_splits.assert_called_once()
        _called_target_plan_id, called_splits = repo.replace_brand_splits.call_args[0]
        assert sorted(called_splits) == sorted(
            [(brand_a, Decimal("30"), None), (brand_b, Decimal("20"), None)]
        )

    def test_create_with_mismatched_split_sum_raises(self):
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        current_user = _make_user("Sales Staff")
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            brand_splits=[BrandSplitEntry(brand_id=uuid.uuid4(), split_amount_lakhs=Decimal("30"))],
        )

        with pytest.raises(ValidationError, match="must sum to exactly the plan total"):
            service.create_target_plan(data, current_user=current_user)

        repo.replace_brand_splits.assert_not_called()

    def test_create_with_no_splits_raises_when_sbu_has_brands(self):
        """Server-side enforcement of decision #1 -- previously only the
        frontend's dialogBrands.length gate stopped this; a direct API call
        with no brand_splits used to silently skip the rule entirely."""
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        current_user = _make_user("Sales Staff")
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"))

        with pytest.raises(ValidationError, match="brand split is required"):
            service.create_target_plan(data, current_user=current_user)

        repo.replace_brand_splits.assert_not_called()

    def test_create_with_duplicate_brand_id_raises(self):
        """Without this check, a duplicate brand_id would pass the sum
        check and then crash replace_brand_splits with an unhandled
        IntegrityError on the uq_target_plan_brand_split constraint
        (/code-review 2026-09-23)."""
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        current_user = _make_user("Sales Staff")
        brand_a = uuid.uuid4()
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            brand_splits=[
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("25")),
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("25")),
            ],
        )

        with pytest.raises(ValidationError, match="can only appear once"):
            service.create_target_plan(data, current_user=current_user)

        repo.replace_brand_splits.assert_not_called()

    def test_create_without_splits_is_a_noop_when_sbu_has_no_active_brand(self):
        repo = _make_repo()
        service = _make_service(repo, has_brands=False)
        current_user = _make_user("Sales Staff")
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"))

        service.create_target_plan(data, current_user=current_user)

        repo.replace_brand_splits.assert_not_called()

    def test_update_with_mismatched_split_sum_raises_and_does_not_replace(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo, has_brands=True)
        data = TargetPlanUpdate(
            accounts=_entries("75"),
            change_note="Revised",
            brand_splits=[BrandSplitEntry(brand_id=uuid.uuid4(), split_amount_lakhs=Decimal("74"))],
        )

        with pytest.raises(ValidationError, match="must sum to exactly the plan total"):
            service.update_target_plan(target_plan.id, data, current_user=owner)

        repo.replace_brand_splits.assert_not_called()

    def test_update_that_changes_hospitals_without_resending_splits_raises(self):
        """Closes the "stale splits after an amount-only revision" gap
        (/code-review 2026-09-23) -- since splits are now mandatory on every
        call for a brand-having SBU, an update can no longer change the
        amount while silently leaving the old splits (now mismatched)
        in place."""
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo, has_brands=True)
        data = TargetPlanUpdate(accounts=_entries("75"), change_note="Revised")

        with pytest.raises(ValidationError, match="brand split is required"):
            service.update_target_plan(target_plan.id, data, current_user=owner)

        repo.replace_brand_splits.assert_not_called()

    def test_split_only_revision_on_approved_plan_resets_to_pending(self):
        """Same total, re-shuffled split -- must still reset approval,
        confirmed 2026-09-23: the split is part of what the manager
        approved."""
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id,
            status="APPROVED",
            approved_by=uuid.uuid4(),
            approved_at="2026-09-01",
            target_amount_lakhs=Decimal("50"),
        )
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo, has_brands=True)
        brand_a, brand_b = uuid.uuid4(), uuid.uuid4()
        data = TargetPlanUpdate(
            accounts=_entries("50"),
            change_note="Revised",
            brand_splits=[
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("10")),
                BrandSplitEntry(brand_id=brand_b, split_amount_lakhs=Decimal("40")),
            ],
        )

        result, _warnings = service.update_target_plan(target_plan.id, data, current_user=owner)

        assert result.status == "PENDING_APPROVAL"
        assert result.approved_by is None
        assert result.approved_at is None
        repo.replace_brand_splits.assert_called_once()


# A quarter that never ends while the tests run: an ended quarter is refused (D51).
OPEN_PERIOD = "2099-Q1"


def _make_brand_vendor_target(**overrides) -> MagicMock:
    defaults = {
        "id": uuid.uuid4(),
        "brand_id": uuid.uuid4(),
        "planning_period": OPEN_PERIOD,
        "vendor_target_amount_lakhs": Decimal("100.00"),
    }
    defaults.update(overrides)
    vendor_target = MagicMock(spec=BrandVendorTarget)
    for k, v in defaults.items():
        setattr(vendor_target, k, v)
    return vendor_target


class TestBrandVendorTargetService:
    """docs/Brand-Level-Target-Planning-Implementation-Plan.md decision #2
    -- only Admin/GM record the vendor's own brand target."""

    def test_admin_can_set_vendor_target(self):
        repo = MagicMock(spec=BrandVendorTargetRepository)
        repo.get_by_brand_period.return_value = None
        repo.create.side_effect = lambda obj: obj
        service = BrandVendorTargetService(repository=repo)
        admin = _make_user("Admin")
        data = BrandVendorTargetSet(
            brand_id=uuid.uuid4(), planning_period=OPEN_PERIOD, vendor_target_amount_lakhs=Decimal("100")
        )

        result = service.set_vendor_target(data, current_user=admin)

        assert result.vendor_target_amount_lakhs == Decimal("100")

    def test_sales_staff_cannot_set_vendor_target(self):
        repo = MagicMock(spec=BrandVendorTargetRepository)
        service = BrandVendorTargetService(repository=repo)
        staff = _make_user("Sales Staff")
        data = BrandVendorTargetSet(
            brand_id=uuid.uuid4(), planning_period=OPEN_PERIOD, vendor_target_amount_lakhs=Decimal("100")
        )

        with pytest.raises(AuthorizationError, match="Admin/GM"):
            service.set_vendor_target(data, current_user=staff)

        repo.create.assert_not_called()

    def test_setting_an_existing_period_upserts_instead_of_duplicating(self):
        existing = _make_brand_vendor_target(vendor_target_amount_lakhs=Decimal("80"))
        repo = MagicMock(spec=BrandVendorTargetRepository)
        repo.get_by_brand_period.return_value = existing
        repo.update.side_effect = lambda obj: obj
        service = BrandVendorTargetService(repository=repo)
        gm = _make_user("General Manager")
        data = BrandVendorTargetSet(
            brand_id=existing.brand_id,
            planning_period=existing.planning_period,
            vendor_target_amount_lakhs=Decimal("120"),
        )

        result = service.set_vendor_target(data, current_user=gm)

        assert result.vendor_target_amount_lakhs == Decimal("120")
        repo.create.assert_not_called()
        repo.update.assert_called_once_with(existing)

    def test_a_typed_quarter_is_marked_set_by_hand(self):
        """Annual Target Planning D70/D71: the yearly re-split leaves it alone."""
        existing = _make_brand_vendor_target(vendor_target_amount_lakhs=Decimal("80"))
        existing.set_by_hand = False
        repo = MagicMock(spec=BrandVendorTargetRepository)
        repo.get_by_brand_period.return_value = existing
        repo.update.side_effect = lambda obj: obj
        service = BrandVendorTargetService(repository=repo)
        data = BrandVendorTargetSet(
            brand_id=existing.brand_id,
            planning_period=existing.planning_period,
            vendor_target_amount_lakhs=Decimal("95"),
        )

        result = service.set_vendor_target(data, current_user=_make_user("General Manager"))

        assert result.set_by_hand is True

    def test_an_ended_quarter_cannot_be_changed(self):
        """D51/D73: 2026-Q1 ended (and is before the first saved quarter)."""
        repo = MagicMock(spec=BrandVendorTargetRepository)
        service = BrandVendorTargetService(repository=repo)
        data = BrandVendorTargetSet(
            brand_id=uuid.uuid4(), planning_period="2026-Q1", vendor_target_amount_lakhs=Decimal("50")
        )

        with pytest.raises(ValidationError, match="quarter has ended"):
            service.set_vendor_target(data, current_user=_make_user("Admin"))

        repo.create.assert_not_called()
        repo.update.assert_not_called()


class TestPlanNotifications:
    """Annual Target Planning D18/D19: who submitted, and approved or
    rejected -- nothing from the plan itself."""

    def test_submitting_notifies_the_owners_manager(self):
        manager_id = uuid.uuid4()
        owner = _make_user("Sales Staff", manager_id=manager_id)
        repo = _make_repo()
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        plan, _warnings = service.create_target_plan(
            TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50")),
            current_user=owner,
        )

        notifications.notify_plan_submitted.assert_called_once_with(
            recipient_user_id=manager_id, target_plan_id=plan.id, actor_id=owner.id
        )

    def test_a_draft_notifies_no_one(self):
        owner = _make_user("Sales Staff", manager_id=uuid.uuid4())
        repo = _make_repo()
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        service.create_target_plan(
            TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50"), submit=False),
            current_user=owner,
        )

        notifications.notify_plan_submitted.assert_not_called()

    def test_no_manager_notifies_no_one(self):
        """D18: a rep with no manager above them notifies no one."""
        owner = _make_user("General Manager", manager_id=None)
        repo = _make_repo()
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        service.create_target_plan(
            TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("50")),
            current_user=owner,
        )

        notifications.notify_plan_submitted.assert_not_called()

    def test_revising_notifies_the_manager_again(self):
        manager_id = uuid.uuid4()
        owner = _make_user("Sales Staff", manager_id=manager_id)
        target_plan = _make_target_plan(user_id=owner.id, status="APPROVED")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("60"), change_note="Revised"), current_user=owner
        )

        notifications.notify_plan_submitted.assert_called_once_with(
            recipient_user_id=manager_id, target_plan_id=target_plan.id, actor_id=owner.id
        )

    @pytest.mark.parametrize("status", ["APPROVED", "REJECTED"])
    def test_deciding_notifies_the_owner(self, status):
        manager = _make_user("Area Manager")
        owner = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=owner.id, status="PENDING_APPROVAL")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        service.approve_or_reject_target_plan(
            target_plan.id, status=status, current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        notifications.notify_plan_decided.assert_called_once_with(
            recipient_user_id=owner.id,
            target_plan_id=target_plan.id,
            actor_id=manager.id,
            approved=status == "APPROVED",
        )

    def test_a_refused_decision_notifies_no_one(self):
        manager = _make_user("Area Manager")
        owner = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=owner.id, status="APPROVED")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        notifications = MagicMock(spec=NotificationService)
        service = _make_service(repo, notification_service=notifications)

        with pytest.raises(ConflictError):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
            )

        notifications.notify_plan_decided.assert_not_called()


class TestHospitalLines:
    """Hospital-Wise Target Planning: the target is the sum of the hospitals."""

    def test_target_is_the_sum_of_hospital_amounts(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("30", "0", "12.50"))

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.target_amount_lakhs == Decimal("42.50")
        repo.replace_accounts.assert_called_once()
        _plan, lines = repo.replace_accounts.call_args[0]
        assert [amount for _id, amount, _freq, _obj in lines] == [Decimal("30"), Decimal("0"), Decimal("12.50")]
        assert {freq for _id, _amount, freq, _obj in lines} == {"MONTHLY"}

    def test_all_zero_total_is_refused(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("0", "0"))

        with pytest.raises(ValidationError, match="total must be above zero"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))
        repo.create.assert_not_called()

    def test_duplicate_hospital_is_refused(self):
        repo = _make_repo()
        service = _make_service(repo)
        same = uuid.uuid4()
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10", "20", account_ids=[same, same])
        )

        with pytest.raises(ValidationError, match="only appear once"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))
        repo.create.assert_not_called()

    def test_unknown_hospital_is_refused(self):
        repo = _make_repo(get_accounts_by_ids=MagicMock(return_value=[]))
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10"))

        with pytest.raises(ValidationError, match="don't exist"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))

    def test_empty_hospital_list_is_rejected_by_the_schema(self):
        with pytest.raises(ValueError):
            TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=[])

    def test_negative_amount_is_rejected_by_the_schema(self):
        with pytest.raises(ValueError):
            _entries("-1")


class TestTerritory:
    def test_sales_staff_hospital_outside_territory_is_refused(self):
        outside_id = uuid.uuid4()
        repo = _make_repo(account_ids_outside_zones=MagicMock(return_value={outside_id}))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10", account_ids=[outside_id])
        )

        with pytest.raises(ValidationError, match="outside your territory"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))
        repo.account_ids_outside_zones.assert_called_once_with([outside_id], [ZONE_ID])
        repo.create.assert_not_called()

    def test_area_manager_is_territory_limited_too(self):
        outside_id = uuid.uuid4()
        repo = _make_repo(account_ids_outside_zones=MagicMock(return_value={outside_id}))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10", account_ids=[outside_id])
        )

        with pytest.raises(ValidationError, match="outside your territory"):
            service.create_target_plan(data, current_user=_make_user("Area Manager"))

    def test_caller_with_no_zones_cannot_plan_any_hospital(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10"))

        with pytest.raises(ValidationError, match="outside your territory"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff", zones=[]))
        repo.account_ids_outside_zones.assert_not_called()

    @pytest.mark.parametrize("role_name", ["SBU Manager", "General Manager", "Admin"])
    def test_unrestricted_roles_skip_the_territory_check(self, role_name):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10"))

        service.create_target_plan(data, current_user=_make_user(role_name, zones=[]))

        repo.account_ids_outside_zones.assert_not_called()

    def test_eligible_accounts_pass_the_callers_zones(self):
        repo = _make_repo(list_eligible_accounts=MagicMock(return_value=[]))
        service = _make_service(repo)

        service.list_eligible_accounts("shifa", current_user=_make_user("Sales Staff"))

        repo.list_eligible_accounts.assert_called_once_with(search="shifa", zone_ids=[ZONE_ID])

    def test_eligible_accounts_unrestricted_for_sbu_manager(self):
        repo = _make_repo(list_eligible_accounts=MagicMock(return_value=[]))
        service = _make_service(repo)

        service.list_eligible_accounts(None, current_user=_make_user("SBU Manager"))

        repo.list_eligible_accounts.assert_called_once_with(search=None, zone_ids=None)


class TestDrafts:
    def test_create_with_submit_false_saves_a_draft(self):
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10"), submit=False)

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.status == "DRAFT"

    def test_editing_a_draft_needs_no_change_note_and_stays_draft(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="DRAFT")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("20"), submit=False), current_user=owner
        )

        assert result.status == "DRAFT"
        assert result.target_amount_lakhs == Decimal("20")

    def test_submitting_a_draft_moves_it_to_pending_without_a_note(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="DRAFT")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("20")), current_user=owner
        )

        assert result.status == "PENDING_APPROVAL"

    def test_draft_may_have_a_zero_total(self):
        """Basheer, 2026-09-28: a half-finished draft may not have amounts
        yet -- the above-zero rule applies on submit only."""
        repo = _make_repo()
        service = _make_service(repo)
        data = TargetPlanCreate(sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("0", "0"), submit=False)

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.status == "DRAFT"
        assert result.target_amount_lakhs == Decimal("0")

    def test_draft_keeps_an_unbalanced_brand_split(self):
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        brand_a = uuid.uuid4()
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            brand_splits=[BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("30"))],
            submit=False,
        )

        result, _warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.status == "DRAFT"
        _plan_id, called_splits = repo.replace_brand_splits.call_args[0]
        assert called_splits == [(brand_a, Decimal("30"), None)]

    def test_draft_may_have_no_brand_split_yet(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="DRAFT")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo, has_brands=True)

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("20"), submit=False), current_user=owner
        )

        assert result.status == "DRAFT"
        _plan_id, called_splits = repo.replace_brand_splits.call_args[0]
        assert called_splits == []

    def test_draft_still_refuses_a_duplicate_brand(self):
        repo = _make_repo()
        service = _make_service(repo, has_brands=True)
        brand_a = uuid.uuid4()
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("50"),
            brand_splits=[
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("10")),
                BrandSplitEntry(brand_id=brand_a, split_amount_lakhs=Decimal("10")),
            ],
            submit=False,
        )

        with pytest.raises(ValidationError, match="can only appear once"):
            service.create_target_plan(data, current_user=_make_user("Sales Staff"))

    @pytest.mark.parametrize(
        ("amount", "split", "message"),
        [
            ("20", "5", "must sum to exactly the plan total"),
            ("0", "0", "total must be above zero"),
        ],
    )
    def test_submitting_a_draft_enforces_the_brand_split_and_total(self, amount, split, message):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="DRAFT")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo, has_brands=True)
        data = TargetPlanUpdate(
            accounts=_entries(amount),
            brand_splits=[BrandSplitEntry(brand_id=uuid.uuid4(), split_amount_lakhs=Decimal(split))],
        )

        with pytest.raises(ValidationError, match=message):
            service.update_target_plan(target_plan.id, data, current_user=owner)

    def test_submitted_plan_cannot_go_back_to_draft(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="APPROVED")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        with pytest.raises(ValidationError, match="back into a draft"):
            service.update_target_plan(
                target_plan.id,
                TargetPlanUpdate(accounts=_entries("20"), change_note="x", submit=False),
                current_user=owner,
            )

    def test_draft_cannot_be_approved(self):
        manager = _make_user("Area Manager")
        subordinate = _make_user("Sales Staff", manager_id=manager.id)
        target_plan = _make_target_plan(user_id=subordinate.id, status="DRAFT")
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = subordinate
        service = _make_service(repo)

        with pytest.raises(ValidationError, match="still a draft"):
            service.approve_or_reject_target_plan(
                target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
            )
        repo.update.assert_not_called()


class TestChangeNote:
    @pytest.mark.parametrize("status", ["PENDING_APPROVAL", "APPROVED", "REJECTED"])
    def test_revising_a_submitted_plan_requires_a_note(self, status):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status=status)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        with pytest.raises(ValidationError, match="short note"):
            service.update_target_plan(
                target_plan.id, TargetPlanUpdate(accounts=_entries("20"), change_note="   "), current_user=owner
            )
        repo.update.assert_not_called()

    def test_note_is_stored_on_the_plan(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="APPROVED", change_note=None)
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        service = _make_service(repo)

        result, _warnings = service.update_target_plan(
            target_plan.id,
            TargetPlanUpdate(accounts=_entries("20"), change_note="  Added Baby Memorial  "),
            current_user=owner,
        )

        assert result.change_note == "Added Baby Memorial"
        assert result.status == "PENDING_APPROVAL"


class TestWarnings:
    @pytest.mark.parametrize(
        "potential, expected_kind",
        [
            ("HIGH", PlanWarningKind.HIGH_POTENTIAL_ZERO),
            ("MEDIUM", PlanWarningKind.RATED_POTENTIAL_ZERO),
            ("LOW", PlanWarningKind.RATED_POTENTIAL_ZERO),
            ("NOT_CLASSIFIED", None),
        ],
    )
    def test_hospital_at_zero_is_warned_by_its_rating(self, potential, expected_kind):
        """BR-PL-06: High -> the strong warning, Medium/Low -> the mild one,
        Not rated -> none. A non-zero hospital of the same rating never warns."""
        zero_id, paid_id = uuid.uuid4(), uuid.uuid4()
        accounts = {
            zero_id: _make_account(zero_id, potential=potential, name="Aster MIMS"),
            paid_id: _make_account(paid_id, potential=potential),
        }
        repo = _make_repo()
        repo.get_accounts_by_ids.side_effect = lambda ids: [accounts[i] for i in ids]
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("0", "10", account_ids=[zero_id, paid_id])
        )

        _plan, warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        if expected_kind is None:
            assert warnings == []
        else:
            assert [(w.kind, w.account_name) for w in warnings] == [(expected_kind, "Aster MIMS")]

    def test_same_sbu_overlap_is_warned_with_colleague_name(self):
        account_id = uuid.uuid4()
        repo = _make_repo(find_overlaps=MagicMock(return_value=[(account_id, "Anil K")]))
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID, planning_period="2026-Q3", accounts=_entries("10", account_ids=[account_id])
        )

        _plan, warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        repo.find_overlaps.assert_called_once_with([account_id], SBU_ID, "2026-Q3")
        assert [(w.kind, w.colleague_name) for w in warnings] == [(PlanWarningKind.SAME_SBU_OVERLAP, "Anil K")]

    def test_warnings_never_block_the_save(self):
        high_id = uuid.uuid4()
        repo = _make_repo(find_overlaps=MagicMock(return_value=[(high_id, "Anil K")]))
        repo.get_accounts_by_ids.side_effect = lambda ids: [_make_account(high_id, potential="HIGH")]
        service = _make_service(repo)
        data = TargetPlanCreate(
            sbu_id=SBU_ID,
            planning_period="2026-Q3",
            accounts=_entries("0", "5", account_ids=[high_id, uuid.uuid4()]),
        )
        repo.get_accounts_by_ids.side_effect = lambda ids: [
            _make_account(i, potential="HIGH" if i == high_id else "LOW") for i in ids
        ]

        result, warnings = service.create_target_plan(data, current_user=_make_user("Sales Staff"))

        assert result.status == "PENDING_APPROVAL"
        assert {w.kind for w in warnings} == {PlanWarningKind.HIGH_POTENTIAL_ZERO, PlanWarningKind.SAME_SBU_OVERLAP}

    def test_live_overlap_check(self):
        account_id = uuid.uuid4()
        repo = _make_repo(find_overlaps=MagicMock(return_value=[(account_id, "Anil K")]))
        service = _make_service(repo)

        warnings = service.check_overlaps([account_id], SBU_ID, "2026-Q3", current_user=_make_user("Sales Staff"))

        assert warnings[0].colleague_name == "Anil K"

    def test_live_overlap_check_skips_hospitals_outside_the_callers_territory(self):
        inside_id, outside_id = uuid.uuid4(), uuid.uuid4()
        repo = _make_repo(account_ids_outside_zones=MagicMock(return_value={outside_id}))
        service = _make_service(repo)

        service.check_overlaps([inside_id, outside_id], SBU_ID, "2026-Q3", current_user=_make_user("Sales Staff"))

        repo.find_overlaps.assert_called_once_with([inside_id], SBU_ID, "2026-Q3")

    def test_live_overlap_check_returns_nothing_without_a_territory(self):
        repo = _make_repo()
        service = _make_service(repo)

        warnings = service.check_overlaps(
            [uuid.uuid4()], SBU_ID, "2026-Q3", current_user=_make_user("Sales Staff", zones=[])
        )

        assert warnings == []
        repo.find_overlaps.assert_not_called()

    def test_live_overlap_check_unrestricted_for_sbu_manager(self):
        account_id = uuid.uuid4()
        repo = _make_repo()
        service = _make_service(repo)

        service.check_overlaps([account_id], SBU_ID, "2026-Q3", current_user=_make_user("SBU Manager"))

        repo.account_ids_outside_zones.assert_not_called()
        repo.find_overlaps.assert_called_once_with([account_id], SBU_ID, "2026-Q3")


class TestPreviousApprovedTotal:
    """BR-PL-05: the last approved total is kept while a revision is in
    flight, so the screen can warn when the revised plan is below it."""

    def _approver_setup(self, target_plan, owner):
        manager = _make_user("Area Manager")
        owner.manager_id = manager.id
        repo = _make_repo(get_by_id=MagicMock(return_value=target_plan))
        repo.db.get.return_value = owner
        return _make_service(repo), manager

    def test_revising_an_approved_plan_remembers_the_approved_total(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="APPROVED", target_amount_lakhs=Decimal("40"))
        service = _make_service(_make_repo(get_by_id=MagicMock(return_value=target_plan)))

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("32"), change_note="Lost a hospital"), current_user=owner
        )

        assert result.target_amount_lakhs == Decimal("32")
        assert result.previous_approved_total_lakhs == Decimal("40")

    @pytest.mark.parametrize("status", ["PENDING_APPROVAL", "REJECTED"])
    def test_second_revision_keeps_the_benchmark_from_the_last_approval(self, status):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id,
            status=status,
            target_amount_lakhs=Decimal("32"),
            previous_approved_total_lakhs=Decimal("40"),
        )
        service = _make_service(_make_repo(get_by_id=MagicMock(return_value=target_plan)))

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("35"), change_note="Added one"), current_user=owner
        )

        assert result.previous_approved_total_lakhs == Decimal("40")

    def test_editing_a_draft_never_sets_it(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(user_id=owner.id, status="DRAFT", target_amount_lakhs=Decimal("40"))
        service = _make_service(_make_repo(get_by_id=MagicMock(return_value=target_plan)))

        result, _warnings = service.update_target_plan(
            target_plan.id, TargetPlanUpdate(accounts=_entries("10"), submit=False), current_user=owner
        )

        assert result.previous_approved_total_lakhs is None

    def test_approving_clears_it(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id, status="PENDING_APPROVAL", previous_approved_total_lakhs=Decimal("40")
        )
        service, manager = self._approver_setup(target_plan, owner)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="APPROVED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.previous_approved_total_lakhs is None

    def test_rejecting_keeps_it(self):
        owner = _make_user("Sales Staff")
        target_plan = _make_target_plan(
            user_id=owner.id, status="PENDING_APPROVAL", previous_approved_total_lakhs=Decimal("40")
        )
        service, manager = self._approver_setup(target_plan, owner)

        result = service.approve_or_reject_target_plan(
            target_plan.id, status="REJECTED", current_user=manager, expected_updated_at=PLAN_UPDATED_AT
        )

        assert result.previous_approved_total_lakhs == Decimal("40")
