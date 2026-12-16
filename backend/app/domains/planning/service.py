import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import func

from app.core.exceptions import AuthorizationError, ConflictError, NotFoundError, ValidationError
from app.core.periods import period_bounds, quarter_dates, quarter_of, today_ist
from app.domains.account.models import Account
from app.domains.notification.service import NotificationService
from app.domains.organization.models import UserProfile
from app.domains.planning.models import (
    BrandAnnualTarget,
    BrandVendorTarget,
    PersonQuarterTarget,
    PersonQuarterTargetBrand,
    SbuSeasonalPattern,
    TargetPlan,
)
from app.domains.planning.repository import (
    SUBMITTED_PLAN_STATUSES,
    AnnualTargetRepository,
    BrandVendorTargetRepository,
    PersonQuarterTargetRepository,
    TargetPlanRepository,
    TargetVsActualRepository,
)
from app.domains.planning.schemas import (
    BrandAnnualTargetQuarter,
    BrandAnnualTargetRow,
    BrandAnnualTargetSet,
    BrandSplitEntry,
    BrandVendorTargetSet,
    PersonBrandAmountResponse,
    PersonQuarterTargetSet,
    PlanAccountEntry,
    PlanWarning,
    PlanWarningKind,
    QuarterState,
    RosterStatus,
    SbuSeasonalPatternSet,
    SbuTargetResponse,
    SeasonalPattern,
    TargetPlanCreate,
    TargetPlanResponse,
    TargetPlanUpdate,
    TargetRosterPerson,
    TargetRosterResponse,
    TargetVsActualBrand,
    TargetVsActualCustomer,
    TargetVsActualPerson,
    TargetVsActualResponse,
    TargetVsActualSummaryRow,
    TargetVsActualYearPerson,
    TargetVsActualYearResponse,
    TargetVsActualZone,
    TeamTargetPerson,
    TeamTargetsResponse,
)
from app.domains.reference.models import Brand
from app.domains.reference.repository import BrandRepository

_OVERLAY_ROLES = ("Admin", "General Manager")
# Who may read SBU targets (Annual Target Planning D26, D34) -- matches
# cabio_app_sbu_targets() (migration 0062).
_SBU_TARGET_READ_ROLES = ("Admin", "General Manager", "SBU Manager")

# Who may plan any hospital, not just their own territory. Same role set as
# account/service.py's _ZONE_ASSIGNMENT_EXEMPT_ROLES and master_data.py's
# _ZONE_SEARCH_UNRESTRICTED_ROLES (each module keeps its own copy, per
# existing convention). Everyone else is limited to hospitals under their
# user_zone rows; with none, they can't plan any hospital.
_TERRITORY_UNRESTRICTED_ROLES = {"Admin", "General Manager", "SBU Manager"}

# BR-PL-06: which warning a hospital planned at zero gets, by its Business
# Potential. NOT_CLASSIFIED is absent on purpose -- no warning.
_ZERO_WARNING_BY_POTENTIAL = {
    "HIGH": PlanWarningKind.HIGH_POTENTIAL_ZERO,
    "MEDIUM": PlanWarningKind.RATED_POTENTIAL_ZERO,
    "LOW": PlanWarningKind.RATED_POTENTIAL_ZERO,
}


def _territory_zone_ids(current_user: UserProfile) -> list[uuid.UUID] | None:
    """None = unrestricted; otherwise the caller's assigned zones (possibly empty)."""
    if current_user.role.role_name in _TERRITORY_UNRESTRICTED_ROLES:
        return None
    return [uz.zone_id for uz in current_user.zones]


def _require_admin_or_gm(current_user: UserProfile) -> None:
    if current_user.role.role_name not in _OVERLAY_ROLES:
        raise AuthorizationError("Only Admin/GM may do this.")


class TargetPlanService:
    def __init__(
        self,
        repository: TargetPlanRepository,
        brand_repository: BrandRepository,
        notification_service: NotificationService,
        roster_repository: TargetVsActualRepository,
    ):
        self.repository = repository
        self.brand_repository = brand_repository
        self.notification_service = notification_service
        self.roster_repository = roster_repository

    def _check_something_to_plan(self, sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile) -> None:
        """D16: a General Manager who has passed the whole SBU target on has
        nothing left to plan. Uses the roster's own calculation, so the screen
        and this check always agree."""
        if current_user.role.role_name != "General Manager":
            return
        roster = _build_roster(self.roster_repository, current_user, sbu_id, planning_period)
        if any(e.user_id == current_user.id and e.nothing_to_plan for e in roster):
            raise ValidationError(
                "You have passed the whole target on, so there is nothing left for you to plan "
                "in this quarter."
            )

    def _notify_submitted(self, target_plan: TargetPlan, current_user: UserProfile) -> None:
        """D18: the owner's own manager hears a plan was submitted or revised;
        no one does when the owner has no manager (D69)."""
        approver_id = self.get_approver_id(target_plan.user_id)
        if approver_id is not None:
            self.notification_service.notify_plan_submitted(
                recipient_user_id=approver_id,
                target_plan_id=target_plan.id,
                actor_id=current_user.id,
            )

    def get_approver_id(self, user_id: uuid.UUID) -> uuid.UUID | None:
        """Resolved purely from the real reporting line -- no role-name check.

        Whatever the org chart says today (Area Manager -> GM, 2 hops) or
        says later (Area Manager -> SBU Manager -> GM, 3 hops) falls out of
        this same one-line lookup automatically, since it's reading
        user_profile.manager_id, not reimplementing the hierarchy. Returns
        None for whoever sits at the very top of the chain (today: GM,
        manager_id is NULL) -- that case is handled by the Admin/GM
        self-exclusion in approve_or_reject_target_plan below, not here.
        """
        user = self.repository.db.get(UserProfile, user_id)
        return user.manager_id if user else None

    def list_by_user(self, user_id: uuid.UUID) -> list[TargetPlan]:
        return self.repository.list_by_user(user_id)

    def list_pending_approval_for_approver(self, current_user: UserProfile) -> list[TargetPlan]:
        """Admin/GM additionally see whoever has no manager at all (today,
        only GM) -- the same overlay-override tier that's already allowed
        to act on that row via approve_or_reject_target_plan below, now
        actually able to find it in their own queue."""
        is_overlay = current_user.role.role_name in _OVERLAY_ROLES
        return self.repository.list_pending_approval_for_approver(
            current_user.id, include_orphaned=is_overlay
        )

    def list_team_targets(
        self, sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile
    ) -> list[TargetPlan]:
        """Every submitted target in the SBU for the period -- the per-person
        breakdown behind the rollup banner. RLS on target_plan_read already
        narrows this to what the caller may see (their own SBU, their own
        reports, or unrestricted for Admin/GM); this adds the
        sbu_id/planning_period filter on top, and hides other people's DRAFTs
        (RLS would let a manager read them)."""
        return self.repository.list_by_sbu_and_period(sbu_id, planning_period, viewer_id=current_user.id)

    def list_eligible_accounts(self, search: str | None, *, current_user: UserProfile) -> list[Account]:
        return self.repository.list_eligible_accounts(search=search, zone_ids=_territory_zone_ids(current_user))

    def check_overlaps(
        self, account_ids: list[uuid.UUID], sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile
    ) -> list[PlanWarning]:
        """Live same-SBU overlap check for the plan dialog, before saving.
        Only hospitals the caller could actually plan are checked, so this
        can't be used to find out who covers hospitals outside their own
        territory (/code-review 2026-09-29)."""
        zone_ids = _territory_zone_ids(current_user)
        if zone_ids is not None:
            if not zone_ids:
                return []
            outside = self.repository.account_ids_outside_zones(account_ids, zone_ids)
            account_ids = [i for i in account_ids if i not in outside]
            if not account_ids:
                return []
        accounts_by_id = {a.id: a for a in self.repository.get_accounts_by_ids(account_ids)}
        return self._overlap_warnings(accounts_by_id, sbu_id, planning_period)

    def _check_team_amount(
        self, team_amount: Decimal | None, *, sbu_id: uuid.UUID, current_user: UserProfile
    ) -> None:
        """Target Plan Fixes D2: the "My team" amount is offered only to
        someone with people reporting to them in this SBU, and never to Admin
        or General Manager (their managers' figures already count apart)."""
        if team_amount is None:
            return
        if current_user.role.role_name in _OVERLAY_ROLES:
            raise ValidationError("Admin and General Manager don't set a \"My team\" amount.")
        if not self.repository.has_direct_reports(current_user.id, sbu_id):
            raise ValidationError("A \"My team\" amount is only for someone with people reporting to them.")

    def _validate_accounts(
        self,
        entries: list[PlanAccountEntry],
        *,
        current_user: UserProfile,
        submit: bool,
        team_amount: Decimal | None = None,
    ) -> tuple[Decimal, dict[uuid.UUID, Account]]:
        """Hospital-Wise Target Planning rules, checked before anything is
        written: no duplicate hospital, every hospital exists, every hospital
        is in the caller's territory (unless unrestricted), and -- on submit
        only -- the total (= the target) is above zero. A draft may still be
        at zero while its amounts are being filled in (Basheer, 2026-09-28).
        Individual amounts may be zero -- a hospital can be on the plan for
        visits only."""
        account_ids = [e.account_id for e in entries]
        if len(account_ids) != len(set(account_ids)):
            raise ValidationError("Each customer can only appear once in the plan.")

        accounts_by_id = {a.id: a for a in self.repository.get_accounts_by_ids(account_ids)}
        missing = set(account_ids) - set(accounts_by_id)
        if missing:
            raise ValidationError(f"{len(missing)} customer(s) in the plan don't exist.")

        zone_ids = _territory_zone_ids(current_user)
        if zone_ids is not None:
            outside = (
                self.repository.account_ids_outside_zones(account_ids, zone_ids) if zone_ids else set(account_ids)
            )
            if outside:
                names = ", ".join(sorted(accounts_by_id[i].name for i in outside))
                raise ValidationError(f"These customers are outside your territory: {names}.")

        # The plan's total is the hospitals plus the manager's "My team"
        # amount, if any (Target Plan Fixes D2).
        total = sum((e.planned_amount_lakhs for e in entries), start=Decimal("0")) + (team_amount or Decimal("0"))
        if submit and total <= 0:
            raise ValidationError("The plan's total must be above zero -- enter an amount for at least one customer.")
        return total, accounts_by_id

    def _overlap_warnings(
        self, accounts_by_id: dict[uuid.UUID, Account], sbu_id: uuid.UUID, planning_period: str
    ) -> list[PlanWarning]:
        overlaps = self.repository.find_overlaps(list(accounts_by_id), sbu_id, planning_period)
        return [
            PlanWarning(
                kind=PlanWarningKind.SAME_SBU_OVERLAP,
                account_id=account_id,
                account_name=accounts_by_id[account_id].name,
                colleague_name=colleague,
            )
            for account_id, colleague in overlaps
            if account_id in accounts_by_id
        ]

    def _build_warnings(
        self,
        entries: list[PlanAccountEntry],
        accounts_by_id: dict[uuid.UUID, Account],
        target_plan: TargetPlan,
    ) -> list[PlanWarning]:
        """Non-blocking: a rated hospital planned at zero (BR-PL-06 -- High is
        the stronger kind, Medium/Low the milder one, Not rated none), and
        any hospital a same-SBU colleague has also planned this period."""
        warnings = [
            PlanWarning(
                kind=_ZERO_WARNING_BY_POTENTIAL[potential],
                account_id=e.account_id,
                account_name=accounts_by_id[e.account_id].name,
            )
            for e in entries
            if e.planned_amount_lakhs == 0
            and (potential := accounts_by_id[e.account_id].business_potential) in _ZERO_WARNING_BY_POTENTIAL
        ]
        warnings += self._overlap_warnings(accounts_by_id, target_plan.sbu_id, target_plan.planning_period)
        return warnings

    def _replace_accounts(
        self, target_plan: TargetPlan, entries: list[PlanAccountEntry], *, current_user: UserProfile
    ) -> None:
        self.repository.replace_accounts(
            target_plan,
            [(e.account_id, e.planned_amount_lakhs, e.visit_frequency.value, e.strategic_objective) for e in entries],
            user_id=current_user.id,
        )

    @staticmethod
    def _check_no_duplicate_brands(splits: list[BrandSplitEntry]) -> None:
        brand_ids = [s.brand_id for s in splits]
        if len(brand_ids) != len(set(brand_ids)):
            raise ValidationError("Each brand can only appear once in the split.")

    def _apply_brand_splits(
        self,
        target_plan: TargetPlan,
        splits: list[BrandSplitEntry] | None,
        *,
        submit: bool,
        current_user: UserProfile,
    ) -> None:
        """Brand-Level Target Planning decision #1: splitting is mandatory,
        enforced here (not just the frontend's dialogBrands.length gate, per
        /code-review 2026-09-23 -- a non-UI caller, or a click that beat the
        brand-list fetch, could previously bypass it entirely). If the SBU
        has no active brand at all, this feature doesn't apply yet and any
        `splits` argument is ignored. Otherwise splits are required on every
        create/update call, not optional-once-set -- this also closes the
        "amount changed, stale splits left behind" gap the same review
        found, since a caller can no longer update the amount without
        resending a matching split.

        Brand Targets per Person D12, D23: on submit the "My Team" parts must
        also add up to the plan's "My team" amount, which leaves the rest of
        the brands adding up to the customers' total."""
        if not self.brand_repository.has_active_brand(target_plan.sbu_id):
            return
        if not submit:
            # A draft keeps whatever split has been entered so far, balanced
            # or not (even none) -- the full rule below applies on submit, so
            # an approver never sees an unbalanced split (Basheer, 2026-09-28).
            self._check_no_duplicate_brands(splits or [])
            self._save_brand_splits(target_plan, splits or [], current_user=current_user)
            return
        if not splits:
            raise ValidationError(
                "This SBU has active brands -- a brand split is required and must sum to the plan total."
            )
        self._check_no_duplicate_brands(splits)
        total = sum((s.split_amount_lakhs for s in splits), start=Decimal("0"))
        if total != target_plan.target_amount_lakhs:
            raise ValidationError(
                f"Brand splits must sum to exactly the plan total: "
                f"splits total {total}, plan total is {target_plan.target_amount_lakhs}."
            )
        team_total = sum((s.team_split_amount_lakhs or _ZERO for s in splits), start=_ZERO)
        team_amount = target_plan.team_amount_lakhs or _ZERO
        # Only an app loaded before Stage 2 sends "My team" with no brand part.
        if team_amount and all(s.team_split_amount_lakhs is None for s in splits):
            raise ValidationError("Refresh the app to split your \"My team\" amount by brand, then submit again.")
        if team_total != team_amount:
            raise ValidationError(
                f"\"My Team\" brand figures must add up to the \"My team\" amount: "
                f"they total {team_total}, \"My team\" is {team_amount}."
            )
        self._save_brand_splits(target_plan, splits, current_user=current_user)

    def _save_brand_splits(
        self, target_plan: TargetPlan, splits: list[BrandSplitEntry], *, current_user: UserProfile
    ) -> None:
        self.repository.replace_brand_splits(
            target_plan,
            [(s.brand_id, s.split_amount_lakhs, s.team_split_amount_lakhs) for s in splits],
            user_id=current_user.id,
        )

    def create_target_plan(
        self, data: TargetPlanCreate, *, current_user: UserProfile
    ) -> tuple[TargetPlan, list[PlanWarning]]:
        """The target is the SUM of the hospitals' planned amounts. submit=False
        saves a DRAFT that stays private to its owner until submitted."""
        if current_user.role.role_name not in _OVERLAY_ROLES and data.sbu_id != current_user.sbu_id:
            raise AuthorizationError("You can only set a plan for your own SBU.")
        existing = self.repository.get_by_user_sbu_period(
            current_user.id, data.sbu_id, data.planning_period
        )
        if existing:
            raise ConflictError(
                f"You already have a plan for {data.planning_period} in this SBU."
            )
        self._check_something_to_plan(data.sbu_id, data.planning_period, current_user=current_user)
        self._check_team_amount(data.team_amount_lakhs, sbu_id=data.sbu_id, current_user=current_user)
        total, accounts_by_id = self._validate_accounts(
            data.accounts, current_user=current_user, submit=data.submit, team_amount=data.team_amount_lakhs
        )

        target_plan = TargetPlan(
            user_id=current_user.id,
            sbu_id=data.sbu_id,
            planning_period=data.planning_period,
            target_amount_lakhs=total,
            team_amount_lakhs=data.team_amount_lakhs,
            status="PENDING_APPROVAL" if data.submit else "DRAFT",
            created_by=current_user.id,
            updated_by=current_user.id,
        )
        target_plan = self.repository.create(target_plan)
        self._replace_accounts(target_plan, data.accounts, current_user=current_user)
        self._apply_brand_splits(
            target_plan, data.brand_splits, submit=data.submit, current_user=current_user
        )
        if data.submit:
            self._notify_submitted(target_plan, current_user)
        return target_plan, self._build_warnings(data.accounts, accounts_by_id, target_plan)

    def update_target_plan(
        self, target_plan_id: uuid.UUID, data: TargetPlanUpdate, *, current_user: UserProfile
    ) -> tuple[TargetPlan, list[PlanWarning]]:
        """Owner revising their own plan (decision #5). A revision to an
        already-decided (APPROVED or REJECTED) target always needs a fresh
        sign-off -- resets status back to PENDING_APPROVAL and clears the
        prior decision, so a corrected plan reappears in the approver's
        queue instead of staying stuck on the old decision. This reset fires
        on every call to this method regardless of which fields actually
        changed, so a hospital- or brand-split-only revision (same total)
        resets approval exactly the same as a total change -- confirmed
        2026-09-23, since the split is part of what the manager approved.

        Drafts (Hospital-Wise Target Planning): editing a DRAFT needs no
        change note, and submit=False keeps it a DRAFT. Once a plan has been
        submitted, every revision needs a change note, and it can't go back
        to DRAFT."""
        target_plan = self.repository.get_by_id_for_update(target_plan_id)
        if not target_plan:
            raise NotFoundError("This plan no longer exists — reload the page.")
        if target_plan.user_id != current_user.id:
            raise AuthorizationError("You can only revise your own plan.")

        was_draft = target_plan.status == "DRAFT"
        change_note = (data.change_note or "").strip() or None
        if not was_draft and not data.submit:
            raise ValidationError("A submitted plan can't be turned back into a draft.")
        if not was_draft and change_note is None:
            raise ValidationError("Please add a short note saying why the plan changed.")
        self._check_team_amount(data.team_amount_lakhs, sbu_id=target_plan.sbu_id, current_user=current_user)
        total, accounts_by_id = self._validate_accounts(
            data.accounts, current_user=current_user, submit=data.submit, team_amount=data.team_amount_lakhs
        )

        # BR-PL-05: remember what the approver last signed off, before the
        # total is overwritten. Only an APPROVED plan sets it -- re-revising a
        # PENDING/REJECTED plan keeps the benchmark from the last approval.
        if target_plan.status == "APPROVED":
            target_plan.previous_approved_total_lakhs = target_plan.target_amount_lakhs
        target_plan.target_amount_lakhs = total
        target_plan.team_amount_lakhs = data.team_amount_lakhs
        if change_note is not None:
            target_plan.change_note = change_note
        if data.submit and target_plan.status in ("APPROVED", "REJECTED", "DRAFT"):
            target_plan.status = "PENDING_APPROVAL"
            target_plan.approved_by = None
            target_plan.approved_at = None
            target_plan.decision_note = None
        target_plan.updated_by = current_user.id
        # Set explicitly (AuditMixin has no onupdate): a hospital-only or
        # split-only revision changes no plan column, but the approver's
        # stale-version check below still has to see it as a new version.
        target_plan.updated_at = func.now()
        target_plan = self.repository.update(target_plan)
        self.repository.db.refresh(target_plan, ["updated_at"])
        self._replace_accounts(target_plan, data.accounts, current_user=current_user)
        self._apply_brand_splits(
            target_plan, data.brand_splits, submit=data.submit, current_user=current_user
        )
        # Every submitted save is waiting for approval, a first submit and a
        # revision alike (D18).
        if data.submit:
            self._notify_submitted(target_plan, current_user)
        return target_plan, self._build_warnings(data.accounts, accounts_by_id, target_plan)

    def approve_or_reject_target_plan(
        self,
        target_plan_id: uuid.UUID,
        *,
        status: str,
        current_user: UserProfile,
        expected_updated_at: datetime,
        note: str | None = None,
    ) -> TargetPlan:
        """Nobody approves their own row, full stop -- not just a GM special
        case. The resolved approver is the owner's own manager
        (get_approver_id); Admin/GM may additionally act as the unrestricted
        overlay tier used everywhere else in this app, but never on their own
        target. Since get_approver_id returns None for whoever sits at the
        top of the chain (no manager_id), the only path left to approve that
        person's target is another Admin/GM user who isn't them -- in
        practice, the separate Admin account.

        The approver decides only on the version they were shown, and only
        while it's waiting for approval (BR-PL-08, /code-review 2026-09-29):
        `expected_updated_at` is the plan's updated_at as the approver's
        screen loaded it; if the rep has saved since, this refuses with a
        409 so the screen can reload the latest version."""
        target_plan = self.repository.get_by_id_for_update(target_plan_id)
        if not target_plan:
            raise NotFoundError("This plan no longer exists — reload the page.")
        if target_plan.status == "DRAFT":
            raise ValidationError("This plan is still a draft -- it can't be approved or rejected until submitted.")

        is_self = current_user.id == target_plan.user_id
        is_resolved_approver = current_user.id == self.get_approver_id(target_plan.user_id)
        is_overlay_override = current_user.role.role_name in _OVERLAY_ROLES and not is_self

        if is_self or not (is_resolved_approver or is_overlay_override):
            raise AuthorizationError(
                "You aren't authorized to approve or reject this plan."
            )
        if target_plan.status != "PENDING_APPROVAL":
            raise ConflictError(
                "This plan is no longer waiting for approval — it has already been decided. "
                "Please check the latest version below."
            )
        if target_plan.updated_at != expected_updated_at:
            raise ConflictError(
                "The rep changed this plan while you were reviewing it. "
                "Please check the latest version below and review again."
            )

        target_plan.status = status
        target_plan.approved_by = current_user.id
        target_plan.approved_at = datetime.now(UTC)
        target_plan.decision_note = note
        if status == "APPROVED":
            # BR-PL-05: the new approval is now the benchmark; a rejection
            # keeps the old one for the next revision.
            target_plan.previous_approved_total_lakhs = None
        target_plan.updated_by = current_user.id
        target_plan = self.repository.update(target_plan)
        # D19: the owner hears the decision; the note stays on the plan screen.
        self.notification_service.notify_plan_decided(
            recipient_user_id=target_plan.user_id,
            target_plan_id=target_plan.id,
            actor_id=current_user.id,
            approved=status == "APPROVED",
        )
        return target_plan

    def delete_target_plan(self, target_plan_id: uuid.UUID, *, current_user: UserProfile) -> None:
        target_plan = self.repository.get_by_id(target_plan_id)
        if not target_plan:
            raise NotFoundError("This plan no longer exists — reload the page.")
        if target_plan.user_id != current_user.id and current_user.role.role_name not in _OVERLAY_ROLES:
            raise AuthorizationError("You can only delete your own plan.")
        self.repository.delete(target_plan)

    def get_brand_rollups(
        self, brand_ids: list[uuid.UUID], planning_period: str, *, current_user: UserProfile
    ) -> dict[uuid.UUID, Decimal]:
        """Admin/GM only (/code-review 2026-09-23) -- committed_total is a
        cross-person aggregate that's already narrowed by the caller's own
        RLS visibility, not the true team total, so an unrestricted caller
        would see a confidently-labeled but silently-partial number. The
        Brand Target Tracking screen this feeds is Admin/GM-only for the
        same reason. One GROUP-BY query for every brand at once (same
        /code-review pass) instead of N single-brand round trips."""
        _require_admin_or_gm(current_user)
        return self.repository.get_brand_rollups(brand_ids, planning_period)

    def get_brand_won(
        self, brand_ids: list[uuid.UUID], planning_period: str, *, current_user: UserProfile
    ) -> dict[uuid.UUID, Decimal] | None:
        """Everyone's Won per brand in the quarter (D20); Admin/GM only, as
        get_brand_rollups. None before targets started (D33): ₹0 or a part
        figure could be read as the brand's real sales."""
        _require_admin_or_gm(current_user)
        if planning_period < FIRST_SAVED_PERIOD:
            return None
        start_dt, end_dt = period_bounds(*quarter_dates(planning_period))
        return self.repository.won_by_brand(brand_ids, start_dt, end_dt)


class BrandVendorTargetService:
    def __init__(self, repository: BrandVendorTargetRepository):
        self.repository = repository

    def set_vendor_target(
        self, data: BrandVendorTargetSet, *, current_user: UserProfile
    ) -> BrandVendorTarget:
        """One brand quarter typed by hand (D70): upsert, marked so that
        working the brand's year out again leaves it alone (D71). Only from
        the quarter in progress on (D46a, D51)."""
        _require_admin_or_gm(current_user)
        if quarter_locked(data.planning_period):
            raise ValidationError("That quarter has ended, so its target can't be changed.")
        existing = self.repository.get_by_brand_period(data.brand_id, data.planning_period)
        if existing:
            existing.vendor_target_amount_lakhs = data.vendor_target_amount_lakhs
            existing.set_by_hand = True
            existing.updated_by = current_user.id
            return self.repository.update(existing)

        vendor_target = BrandVendorTarget(
            brand_id=data.brand_id,
            planning_period=data.planning_period,
            vendor_target_amount_lakhs=data.vendor_target_amount_lakhs,
            set_by_hand=True,
            created_by=current_user.id,
            updated_by=current_user.id,
        )
        return self.repository.create(vendor_target)

    def list_by_period(self, planning_period: str) -> list[BrandVendorTarget]:
        return self.repository.list_by_period(planning_period)


_ZERO = Decimal("0")
_CENT = Decimal("0.01")
# A plan that has not been sent (or was sent back): counts nothing yet.
_NOT_SENT_STATUSES = (RosterStatus.NOT_STARTED, RosterStatus.DRAFT, RosterStatus.REJECTED)


def _percent_of_target(won: Decimal, target: Decimal | None) -> Decimal | None:
    return (won / target * 100).quantize(_CENT) if target else None


@dataclass
class _RosterEntry:
    """One person's plan status for a quarter, and what of it counts."""

    user_id: uuid.UUID
    display_name: str
    # False for a plan owner outside the roster (another SBU's person, someone
    # since deactivated): no row, but their plan still counts in the totals.
    on_roster: bool
    # The General Manager has no personal target: the screen reads "Same as
    # SBU target" for them (Basheer, 4 Nov).
    is_general_manager: bool = False
    status: RosterStatus = RosterStatus.NOT_STARTED
    plan: TargetPlan | None = None
    # The plan's own total while waiting or approved, else 0 -- what the
    # person's own row shows, whether or not it counts in the totals.
    own_figure: Decimal = _ZERO
    # D5: False for a rep under a manager -- the plan stays visible, but the
    # manager's figure is what counts.
    counts: bool = True
    # What adds to the totals: own_figure if the plan counts, else 0.
    counted: Decimal = _ZERO
    # D16: the General Manager has passed the whole SBU target on, so there is
    # nothing left for him to plan.
    nothing_to_plan: bool = False

    @property
    def submitted(self) -> bool:
        return self.status in SUBMITTED_PLAN_STATUSES

    @property
    def expected(self) -> bool:
        """On the roster and expected to send a plan (a plan he already started still shows)."""
        return self.on_roster and not (self.nothing_to_plan and self.status == RosterStatus.NOT_STARTED)


def _not_submitted(roster: list[_RosterEntry]) -> int:
    """The N in "N of M haven't submitted" -- one definition for both screens."""
    return sum(1 for e in roster if e.expected and not e.submitted)


def _roster_count(roster: list[_RosterEntry]) -> int:
    """The M in "N of M haven't submitted" -- one definition for both screens."""
    return sum(1 for e in roster if e.expected)


def _build_roster(
    repo: TargetVsActualRepository, current_user: UserProfile, sbu_id: uuid.UUID, planning_period: str
) -> list[_RosterEntry]:
    """Who is on the quarter's roster and what each plan counts for. Shared by
    Target vs Actuals and the Target Planning roster so the two screens list
    the same people, statuses and totals (Target-Coverage-Roster plan)."""
    entries: dict[uuid.UUID, _RosterEntry] = {}
    for user_id, name, role_name in repo.roster(current_user, sbu_id):
        is_gm = role_name == "General Manager"
        entries[user_id] = _RosterEntry(user_id, name, on_roster=True, is_general_manager=is_gm)
    for plan in repo.list_plans(current_user, sbu_id, planning_period):
        entry = entries.get(plan.user_id)
        if entry is None:
            entry = entries[plan.user_id] = _RosterEntry(plan.user_id, plan.user.display_name, on_roster=False)
        entry.status = RosterStatus(plan.status)
        entry.plan = plan
        # A draft or rejected plan counts nothing until it is sent again
        # (Target Plan Fixes D10); the last approved figure is text only.
        if entry.status in SUBMITTED_PLAN_STATUSES:
            entry.own_figure = plan.target_amount_lakhs
    # D5: only a manager's figure counts, not the reps' plans under it.
    counting = repo.counting_owner_ids(list(entries))
    for entry in entries.values():
        entry.counts = entry.user_id in counting
        entry.counted = entry.own_figure if entry.counts else _ZERO
    # D16: the General Manager plans only what he has not passed on (the SBU
    # target less his managers' targets); at ₹0 there is nothing to plan. Also
    # true for his draft or rejected plan, so the plan pop-up can warn before he
    # sends it; a plan already sent or approved is left alone.
    general_managers = [
        e
        for e in entries.values()
        if e.on_roster and e.is_general_manager and e.status in _NOT_SENT_STATUSES
    ]
    if general_managers:
        sbu_target = repo.active_sbu_targets(planning_period).get(sbu_id)
        if sbu_target:
            targets = repo.person_targets(sbu_id, planning_period)
            managers = [e for e in entries.values() if e.on_roster and e.counts and not e.is_general_manager]
            passed_on = sum((targets.get(e.user_id, _ZERO) for e in managers), _ZERO)
            for gm in general_managers:
                gm.nothing_to_plan = passed_on >= sbu_target
    return list(entries.values())


class _PersonAcc:
    """Running figures for one person while the response is assembled."""

    def __init__(self, user_id: uuid.UUID, display_name: str):
        self.user_id = user_id
        self.display_name = display_name
        self.plan_status = RosterStatus.NOT_STARTED
        self.is_general_manager = False
        self.previous_approved_total: Decimal | None = None
        self.po_received = _ZERO
        self.no_po_date = 0
        # The plan's saved total. Plans saved before hospital-wise planning
        # carry a total (and brand splits) with no hospital lines, so this
        # can exceed the sum of the hospitals; the difference is `unassigned`.
        self.plan_total = _ZERO
        # The "My team" part of plan_total (a manager's plan); not tied to a
        # hospital, so it is neither a customer line nor "not assigned".
        self.team_amount = _ZERO
        # D5: whether this plan adds to the totals (a manager's does, a rep's
        # under a manager doesn't).
        self.counts = False
        # D8: for a manager, their reps' Won and the reps themselves.
        self.team: list[_PersonAcc] = []
        self.customers: dict[uuid.UUID, list] = {}  # account_id -> [name, planned, won]
        self.unplanned_won = _ZERO
        self.brands: dict[uuid.UUID, list] = {}  # brand_id -> [name, planned, won]
        self.expected: Decimal | None = None
        self.undated = 0

    @property
    def customer_planned(self) -> Decimal:
        return sum((h[1] for h in self.customers.values()), _ZERO)

    @property
    def unassigned(self) -> Decimal:
        """Planned amount tied to neither a hospital nor "My team" (legacy plans)."""
        return max(self.plan_total - self.team_amount - self.customer_planned, _ZERO)

    @property
    def planned(self) -> Decimal:
        return self.customer_planned + self.unassigned + self.team_amount

    @property
    def counted_planned(self) -> Decimal:
        """What this plan adds to the totals (D5)."""
        return self.planned if self.counts else _ZERO

    @property
    def won(self) -> Decimal:
        """Their own Won."""
        return sum((h[2] for h in self.customers.values()), _ZERO) + self.unplanned_won

    @property
    def team_won(self) -> Decimal:
        """Their reps' Won (D8); 0 for someone with no reps."""
        return sum((r.won for r in self.team), _ZERO)


class SbuTargetService:
    """The SBU's quarterly target: its brands' quarterly total, never typed
    (Annual Target Planning D47, D53, D55). Admin, GM and the SBU's own SBU
    Manager see it (D26); Area Managers no longer do (D34)."""

    def __init__(self, repository: TargetVsActualRepository):
        self.repository = repository

    def list_by_period(self, planning_period: str, *, current_user: UserProfile) -> list[SbuTargetResponse]:
        role_name = current_user.role.role_name
        if role_name not in _SBU_TARGET_READ_ROLES:
            raise AuthorizationError("Only SBU Managers and above may see SBU targets.")
        targets = self.repository.active_sbu_targets(planning_period)
        return [
            SbuTargetResponse(sbu_id=sbu_id, planning_period=planning_period, target_amount_lakhs=amount)
            for sbu_id, amount in targets.items()
            if role_name in _OVERLAY_ROLES or sbu_id == current_user.sbu_id
        ]


# --- Annual Target Planning Part 1 -----------------------------------------

# D46a, D38: brand quarters are worked out and saved from Oct-Dec 2026 on;
# earlier quarters keep the figures typed in by hand.
FIRST_SAVED_PERIOD = "2026-Q3"


def quarter_locked(planning_period: str) -> bool:
    """A brand quarter before 2026-Q3 (D46a) or already ended (D51): never
    worked out again, and can't be typed by hand (D70)."""
    return planning_period < FIRST_SAVED_PERIOD or quarter_dates(planning_period)[1] < today_ist()


def brand_year_quarters(year_start_month: int, start_year: int) -> list[tuple[int, str]]:
    """The four quarters of a brand year, in order, as (calendar quarter's
    first month, Cabio period). Each brand quarter is exactly one Cabio
    quarter, as brand years start in Jan, Apr, Jul or Oct only (D40)."""
    quarters = []
    year, month = start_year, year_start_month
    for _ in range(4):
        quarters.append((month, quarter_of(date(year, month, 1))))
        year, month = (year + 1, month - 9) if month == 10 else (year, month + 3)
    return quarters


def stretched_amount(vendor_amount: Decimal, stretch_pct: Decimal) -> Decimal:
    """The brand's own figure plus Cabio's stretch on it (D24)."""
    return (vendor_amount * (1 + stretch_pct / 100)).quantize(_CENT, rounding=ROUND_HALF_UP)


def split_brand_year(stretched: Decimal, pct_by_month: dict[int, Decimal], months: list[int]) -> list[Decimal]:
    """Spread a stretched brand year over its quarters by the seasonal
    pattern (D25, D41), rounded to paise; the last quarter with a share
    takes the rounding remainder, so the quarters add back to the year."""
    amounts = [(stretched * pct_by_month[m] / 100).quantize(_CENT, rounding=ROUND_HALF_UP) for m in months]
    last = max((i for i, m in enumerate(months) if pct_by_month[m] > 0), default=len(months) - 1)
    amounts[last] = stretched - sum(a for i, a in enumerate(amounts) if i != last)
    return amounts


def _own_pattern(annual: BrandAnnualTarget | None) -> SeasonalPattern | None:
    if annual is None or annual.pct_jan_mar is None:
        return None
    return SeasonalPattern(
        pct_jan_mar=annual.pct_jan_mar,
        pct_apr_jun=annual.pct_apr_jun,
        pct_jul_sep=annual.pct_jul_sep,
        pct_oct_dec=annual.pct_oct_dec,
    )


def _sbu_pattern(pattern: SbuSeasonalPattern | None) -> SeasonalPattern | None:
    return None if pattern is None else SeasonalPattern.model_validate(pattern, from_attributes=True)


class AnnualTargetService:
    """Brand yearly figures, stretch and seasonal split, saved as the brand's
    quarterly targets (D23-D25, D40, D46, D46a, D50, D51). Admin/GM only."""

    def __init__(self, repository: AnnualTargetRepository):
        self.repository = repository

    def set_year_start(self, brand_id: uuid.UUID, year_start_month: int, *, current_user: UserProfile) -> Brand:
        _require_admin_or_gm(current_user)
        brand = self.repository.get_brand(brand_id)
        if brand is None:
            raise NotFoundError("Brand not found.")
        if year_start_month != brand.year_start_month and self.repository.brand_has_annual(brand_id):
            # Its saved quarters were worked out from the old start month.
            raise ConflictError("This brand already has a yearly figure; its year start can't be changed now.")
        brand.year_start_month = year_start_month
        self.repository.db.flush()
        return brand

    def list_annual(
        self, sbu_id: uuid.UUID, calendar_year: int, *, current_user: UserProfile
    ) -> list[BrandAnnualTargetRow]:
        """Each active brand's year starting in calendar_year (D43)."""
        _require_admin_or_gm(current_user)
        brands = self.repository.list_active_brands(sbu_id)
        annual_by_brand = {a.brand_id: a for a in self.repository.list_annual(sbu_id, calendar_year)}
        sbu_pattern = _sbu_pattern(self.repository.get_pattern(sbu_id, calendar_year))
        quarters_by_brand = {b.id: brand_year_quarters(b.year_start_month, calendar_year) for b in brands}
        saved = self.repository.vendor_targets(
            [b.id for b in brands], sorted({p for qs in quarters_by_brand.values() for _, p in qs})
        )
        with_annual = self.repository.brands_with_annual([b.id for b in brands])
        return [
            self._row(
                b,
                calendar_year,
                annual_by_brand.get(b.id),
                sbu_pattern,
                quarters_by_brand[b.id],
                saved,
                has_any_annual=b.id in with_annual,
            )
            for b in brands
        ]

    def set_annual(self, data: BrandAnnualTargetSet, *, current_user: UserProfile) -> BrandAnnualTargetRow:
        _require_admin_or_gm(current_user)
        brand = self.repository.get_brand(data.brand_id)
        if brand is None:
            raise NotFoundError("Brand not found.")
        sbu_pattern = _sbu_pattern(self.repository.get_pattern(brand.sbu_id, data.start_year))
        if data.pattern is None and sbu_pattern is None:
            raise ValidationError(
                f"Set the SBU's seasonal pattern for {data.start_year} first, or give this brand its own."
            )
        own = data.pattern.by_month() if data.pattern else dict.fromkeys((1, 4, 7, 10))
        annual = self.repository.get_annual(data.brand_id, data.start_year)
        if annual is None:
            annual = BrandAnnualTarget(brand_id=data.brand_id, start_year=data.start_year, created_by=current_user.id)
            self.repository.db.add(annual)
        annual.vendor_amount_lakhs = data.vendor_amount_lakhs
        annual.stretch_pct = data.stretch_pct
        annual.pct_jan_mar, annual.pct_apr_jun, annual.pct_jul_sep, annual.pct_oct_dec = (
            own[1], own[4], own[7], own[10]
        )
        annual.updated_by = current_user.id
        self.repository.db.flush()

        quarters = brand_year_quarters(brand.year_start_month, data.start_year)
        self._save_quarters(annual, quarters, data.pattern or sbu_pattern, current_user)
        saved = self.repository.vendor_targets([brand.id], [p for _, p in quarters])
        return self._row(brand, data.start_year, annual, sbu_pattern, quarters, saved, has_any_annual=True)

    def get_pattern(self, sbu_id: uuid.UUID, year: int, *, current_user: UserProfile) -> SbuSeasonalPattern | None:
        _require_admin_or_gm(current_user)
        return self.repository.get_pattern(sbu_id, year)

    def set_pattern(self, data: SbuSeasonalPatternSet, *, current_user: UserProfile) -> SbuSeasonalPattern:
        """Upsert, then save again the quarters of every brand of that SBU and
        year that follows the SBU's pattern (D50); a brand with its own
        pattern is left alone."""
        _require_admin_or_gm(current_user)
        pattern = self.repository.get_pattern(data.sbu_id, data.year)
        if pattern is None:
            pattern = SbuSeasonalPattern(sbu_id=data.sbu_id, year=data.year, created_by=current_user.id)
            self.repository.db.add(pattern)
        pattern.pct_jan_mar, pattern.pct_apr_jun = data.pct_jan_mar, data.pct_apr_jun
        pattern.pct_jul_sep, pattern.pct_oct_dec = data.pct_jul_sep, data.pct_oct_dec
        pattern.updated_by = current_user.id
        self.repository.db.flush()

        for annual in self.repository.list_following_sbu_pattern(data.sbu_id, data.year):
            brand = self.repository.get_brand(annual.brand_id)
            quarters = brand_year_quarters(brand.year_start_month, annual.start_year)
            self._save_quarters(annual, quarters, data, current_user)
        return pattern

    def _save_quarters(
        self,
        annual: BrandAnnualTarget,
        quarters: list[tuple[int, str]],
        pattern: SeasonalPattern,
        current_user: UserProfile,
    ) -> None:
        """Save the brand's quarters into brand_vendor_target -- only from
        2026-Q3 on (D46a), only quarters not yet ended (D51), and not a
        quarter typed by hand (D71). The others keep their pattern share, so
        the four may no longer add up to the year (D72)."""
        stretched = stretched_amount(annual.vendor_amount_lakhs, annual.stretch_pct)
        amounts = split_brand_year(stretched, pattern.by_month(), [m for m, _ in quarters])
        for (_, period), amount in zip(quarters, amounts, strict=True):
            if quarter_locked(period):
                continue
            existing = self.repository.get_vendor_target(annual.brand_id, period)
            if existing and existing.set_by_hand:
                continue
            if existing:
                existing.vendor_target_amount_lakhs = amount
                existing.updated_by = current_user.id
            else:
                self.repository.db.add(
                    BrandVendorTarget(
                        brand_id=annual.brand_id,
                        planning_period=period,
                        vendor_target_amount_lakhs=amount,
                        created_by=current_user.id,
                        updated_by=current_user.id,
                    )
                )
        self.repository.db.flush()

    @staticmethod
    def _row(
        brand: Brand,
        start_year: int,
        annual: BrandAnnualTarget | None,
        sbu_pattern: SeasonalPattern | None,
        quarters: list[tuple[int, str]],
        saved: dict[tuple[uuid.UUID, str], tuple[Decimal, bool]],
        *,
        has_any_annual: bool,
    ) -> BrandAnnualTargetRow:
        own = _own_pattern(annual)
        months = [m for m, _ in quarters]
        # Brands Billing to Cabio: the brand's own figure split evenly (D54, D68).
        billing = (
            split_brand_year(annual.vendor_amount_lakhs, dict.fromkeys(months, Decimal("25")), months)
            if annual
            else [None] * len(quarters)
        )
        return BrandAnnualTargetRow(
            brand_id=brand.id,
            brand_name=brand.name,
            sbu_id=brand.sbu_id,
            year_start_month=brand.year_start_month,
            has_any_annual=has_any_annual,
            start_year=start_year,
            vendor_amount_lakhs=annual.vendor_amount_lakhs if annual else None,
            stretch_pct=annual.stretch_pct if annual else None,
            stretched_lakhs=stretched_amount(annual.vendor_amount_lakhs, annual.stretch_pct) if annual else None,
            own_pattern=own,
            effective_pattern=own or sbu_pattern,
            quarters=[
                BrandAnnualTargetQuarter(
                    planning_period=p,
                    saved_lakhs=saved[(brand.id, p)][0] if (brand.id, p) in saved else None,
                    set_by_hand=saved[(brand.id, p)][1] if (brand.id, p) in saved else False,
                    locked=quarter_locked(p),
                    billing_lakhs=bill,
                )
                for (_, p), bill in zip(quarters, billing, strict=True)
            ],
        )


class PersonTargetService:
    """Per-person quarterly targets (D30, D32, D33, D45, D57): set by the
    person's direct manager (the reporting line plan approvals use), Admin
    or GM; seen by the person, those above them, Admin and GM (RLS).

    Brand Targets per Person: a target is a figure per brand and its total
    is their sum (D1). Brands only flow down (D7): a person can be given the
    brands in their manager's own target, or -- at the top -- the SBU's
    active brands with a Brand Target Tracking figure that quarter."""

    def __init__(
        self,
        repository: PersonQuarterTargetRepository,
        sbu_target_repository: TargetVsActualRepository,
        notification_service: NotificationService,
    ):
        self.repository = repository
        self.sbu_target_repository = sbu_target_repository
        self.notification_service = notification_service

    @staticmethod
    def _brand_responses(rows: list[tuple[uuid.UUID, str, Decimal]] | None) -> list[PersonBrandAmountResponse]:
        return [PersonBrandAmountResponse(brand_id=b, brand_name=n, amount_lakhs=a) for b, n, a in rows or []]

    def get_team_targets(
        self, sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile
    ) -> TeamTargetsResponse:
        is_overlay = current_user.role.role_name in _OVERLAY_ROLES
        own = None
        if not is_overlay:
            own_row = self.repository.get_target(current_user.id, sbu_id, planning_period)
            own = own_row.target_amount_lakhs if own_row else None
        reports = (
            self.repository.sbu_top_people(sbu_id)
            if is_overlay
            else self.repository.direct_reports(current_user.id, sbu_id)
        )
        targets = self.repository.targets_for([r.id for r in reports], sbu_id, planning_period)
        ids = [r.id for r in reports] if is_overlay else [current_user.id, *(r.id for r in reports)]
        brands = self.repository.brand_amounts_for(ids, sbu_id, planning_period)
        own_brands = self._brand_responses(None if is_overlay else brands.get(current_user.id))
        # Admin/GM divide the SBU target itself; everyone else divides their
        # own figure (D33, D57).
        compare_to = self.sbu_target_repository.active_sbu_targets(planning_period).get(sbu_id) if is_overlay else own
        compare_to_brands = (
            self._brand_responses(self.repository.sbu_brand_targets(sbu_id, planning_period))
            if is_overlay
            else own_brands
        )
        return TeamTargetsResponse(
            planning_period=planning_period,
            sbu_id=sbu_id,
            own_target_lakhs=own,
            reports=[
                TeamTargetPerson(
                    user_id=r.id,
                    display_name=r.display_name,
                    role_name=r.role.role_name if r.role else None,
                    target_lakhs=targets.get(r.id),
                    brands=self._brand_responses(brands.get(r.id)),
                )
                for r in reports
            ],
            reports_total_lakhs=sum(targets.values(), _ZERO),
            compare_to_lakhs=compare_to,
            own_brands=own_brands,
            compare_to_brands=compare_to_brands,
        )

    def _settable_person(self, user_id: uuid.UUID, current_user: UserProfile) -> UserProfile:
        person = self.repository.get_user(user_id)
        if person is None:
            raise NotFoundError("Person not found.")
        if person.id == current_user.id:
            raise AuthorizationError("Your own target is set by the person you report to.")
        # The same reporting line plan approvals use (get_approver_id, D45).
        if person.manager_id != current_user.id and current_user.role.role_name not in _OVERLAY_ROLES:
            raise AuthorizationError("Only the person's manager, Admin or GM may set their target.")
        if person.sbu_id is None:
            raise ValidationError("This person has no SBU, so they can't be given a target.")
        return person

    def _brands_above(
        self, person: UserProfile, planning_period: str, current_user: UserProfile
    ) -> list[tuple[uuid.UUID, str, Decimal]]:
        """The brands this person's figures can be drawn from (D7); refuses
        when there are none (D26)."""
        manager = self.repository.get_user(person.manager_id) if person.manager_id else None
        if manager is None or manager.role.role_name in _OVERLAY_ROLES:
            brands = self.repository.sbu_brand_targets(person.sbu_id, planning_period)
            if not brands:
                raise ValidationError(
                    "No brand has a target for the quarter yet. Set the brand targets on Brand Target Tracking first."
                )
            return brands
        mine = manager.id == current_user.id
        if self.repository.get_target(manager.id, person.sbu_id, planning_period) is None:
            subject = "Your target isn't" if mine else f"{manager.display_name}'s target isn't"
            raise ValidationError(f"{subject} set yet." + (" Ask your manager to set it first." if mine else ""))
        brands = self.repository.brand_amounts_for([manager.id], person.sbu_id, planning_period).get(manager.id, [])
        if not brands:
            subject = "Your target isn't" if mine else f"{manager.display_name}'s target isn't"
            raise ValidationError(
                f"{subject} split by brand yet." + (" Ask your manager to set it first." if mine else "")
            )
        return brands

    def set_target(self, data: PersonQuarterTargetSet, *, current_user: UserProfile) -> PersonQuarterTarget:
        """Upsert by brand. The SBU is the person's own; the total is the sum
        of the brand figures, saved with them in one transaction (D1). A
        brand left at 0 or left out stores nothing. The person hears about it
        only when something changed (D28)."""
        person = self._settable_person(data.user_id, current_user)
        amounts: dict[uuid.UUID, Decimal] = {}
        for item in data.brand_amounts:
            if item.brand_id in amounts:
                raise ValidationError("A brand appears more than once.")
            amounts[item.brand_id] = item.amount_lakhs
        existing = self.repository.get_target(person.id, person.sbu_id, data.planning_period)
        held = {row.brand_id: row for row in existing.brand_amounts} if existing else {}

        above = self._brands_above(person, data.planning_period, current_user)
        allowed = {brand_id for brand_id, _, _ in above} | set(held)
        brands = self.repository.get_brands(list(amounts))
        for brand_id in amounts:
            brand = brands.get(brand_id)
            # A brand already in the person's target stays valid even if it
            # was later removed above or deactivated; a new one must be
            # active, of their SBU and one of the brands passed down.
            if brand is None or brand.sbu_id != person.sbu_id:
                raise ValidationError("A brand isn't in this person's SBU. Refresh the screen and try again.")
            # A brand at 0 stores nothing, so it needs no check here.
            if brand_id not in held and amounts[brand_id] > 0 and (not brand.is_active or brand_id not in allowed):
                raise ValidationError(
                    f"{brand.name} isn't one of the brands passed down to this person. "
                    "Refresh the screen and try again."
                )
        nonzero = {brand_id: amount for brand_id, amount in amounts.items() if amount > 0}
        if not nonzero:
            raise ValidationError("Enter an amount for at least one brand. To clear the target, use Remove.")
        total = sum(nonzero.values(), _ZERO)

        if existing and {b: r.amount_lakhs for b, r in held.items()} == nonzero:
            return existing  # nothing changed: no new set_by, no bell (D28)
        if existing:
            for brand_id, row in held.items():
                if brand_id not in nonzero:
                    existing.brand_amounts.remove(row)
                elif row.amount_lakhs != nonzero[brand_id]:
                    row.amount_lakhs = nonzero[brand_id]
                    row.updated_by = current_user.id
            for brand_id, amount in nonzero.items():
                if brand_id not in held:
                    existing.brand_amounts.append(self._brand_row(brand_id, brands[brand_id], amount, current_user))
            existing.target_amount_lakhs = total
            existing.set_by = current_user.id
            existing.updated_by = current_user.id
            target = self.repository.update(existing)
            change = "changed"
        else:
            target = self.repository.create(
                PersonQuarterTarget(
                    user_id=person.id,
                    sbu_id=person.sbu_id,
                    planning_period=data.planning_period,
                    target_amount_lakhs=total,
                    set_by=current_user.id,
                    created_by=current_user.id,
                    updated_by=current_user.id,
                    brand_amounts=[
                        self._brand_row(brand_id, brands[brand_id], amount, current_user)
                        for brand_id, amount in nonzero.items()
                    ],
                )
            )
            change = "set"
        self.notification_service.notify_person_target(
            recipient_user_id=person.id, target_id=target.id, actor_id=current_user.id, change=change
        )
        return target

    @staticmethod
    def _brand_row(
        brand_id: uuid.UUID, brand: Brand, amount: Decimal, current_user: UserProfile
    ) -> PersonQuarterTargetBrand:
        return PersonQuarterTargetBrand(
            brand_id=brand_id,
            brand=brand,
            amount_lakhs=amount,
            created_by=current_user.id,
            updated_by=current_user.id,
        )

    def remove_target(self, user_id: uuid.UUID, planning_period: str, *, current_user: UserProfile) -> None:
        """Back to "Not set" (D74): the same people who may set it. The audit
        trigger keeps the removed figure; the person is told (D28)."""
        person = self._settable_person(user_id, current_user)
        existing = self.repository.get_target(person.id, person.sbu_id, planning_period)
        if existing is None:
            raise NotFoundError("This person has no target for that quarter.")
        target_id = existing.id
        self.repository.delete(existing)
        self.notification_service.notify_person_target(
            recipient_user_id=person.id, target_id=target_id, actor_id=current_user.id, change="removed"
        )


class TargetVsActualService:
    """Target vs Actuals for one SBU and quarter (Plan vs Actuals Tracking
    plan). Read-only. Every roster member gets a row; "Won" (paid, BR-OP-17)
    and "PO received" are credited to each split participant by their share,
    or to the owner when there is no split (BR-FIN-09), each in its own
    quarter; "expected" is ACTIVE Opportunities weighted by win probability
    and then by share, by expected closing date; what counts as expected
    depends on where the quarter sits relative to today (IST). The SBU and
    company rows count each Opportunity once, at full value."""

    def __init__(self, repository: TargetVsActualRepository, target_repository: PersonQuarterTargetRepository):
        self.repository = repository
        self.target_repository = target_repository

    def get_target_vs_actual(
        self, sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile, detail: bool = True
    ) -> TargetVsActualResponse:
        """detail=False is the Year view's per-quarter pass: it skips what
        that view doesn't show -- Expected, undated counts, zones and brand
        wins -- so those come back empty."""
        today = today_ist()
        q_start, q_end = quarter_dates(planning_period)
        if today > q_end:
            state = QuarterState.PAST
        elif today < q_start:
            state = QuarterState.FUTURE
        else:
            state = QuarterState.CURRENT
        start_dt, end_dt = period_bounds(q_start, q_end)

        repo = self.repository
        people: dict[uuid.UUID, _PersonAcc] = {}

        def person(user_id: uuid.UUID, name: str) -> _PersonAcc:
            if user_id not in people:
                people[user_id] = _PersonAcc(user_id, name)
            return people[user_id]

        roster = _build_roster(repo, current_user, sbu_id, planning_period)
        roster_ids = {e.user_id for e in roster if e.on_roster}
        brand_names: dict[uuid.UUID, str] = {}
        for entry in roster:
            acc = person(entry.user_id, entry.display_name)
            acc.plan_status = entry.status
            acc.is_general_manager = entry.is_general_manager
            # The person's own row shows their own plan; whether it also
            # adds to the totals is `counts` (D5, a rep's under a manager doesn't).
            acc.plan_total = entry.own_figure
            acc.counts = entry.counts
            plan = entry.plan
            if plan is None:
                continue
            # As on the roster, someone else's draft carries no figure at all.
            if entry.status is not RosterStatus.DRAFT or entry.user_id == current_user.id:
                acc.previous_approved_total = plan.previous_approved_total_lakhs
            if entry.status not in SUBMITTED_PLAN_STATUSES:
                # Draft and rejected plans don't count, and their figures are
                # never shown: a manager sees only "Draft" on someone's draft.
                # A rejected plan's last approved total is text only (D10).
                continue
            acc.team_amount = plan.team_amount_lakhs or _ZERO
            for pa in plan.accounts:
                acc.customers[pa.account_id] = [pa.account.name, pa.planned_amount_lakhs, _ZERO]
            for split in plan.brand_splits:
                brand_names[split.brand_id] = split.brand.name
                acc.brands[split.brand_id] = [split.brand.name, split.split_amount_lakhs, _ZERO]

        # Zone planned figures: by the hospital's zone, not the planner's.
        # Only plans that count are added (D5): a rep's is part of the
        # manager's figure.
        planned_account_ids = {a for p in people.values() if p.counts for a in p.customers}
        zone_of = repo.zone_of_accounts(list(planned_account_ids)) if detail else {}
        zones: dict[tuple[uuid.UUID | None, str | None], list[Decimal]] = {}  # key -> [planned, won]
        for p in people.values():
            if not p.counts:
                continue
            for account_id, h in p.customers.items():
                zones.setdefault(zone_of.get(account_id, (None, None)), [_ZERO, _ZERO])[0] += h[1]
            if p.unassigned or p.team_amount:  # no hospital, so no zone
                zones.setdefault((None, None), [_ZERO, _ZERO])[0] += p.unassigned + p.team_amount

        # BR-FIN-09: each figure below is the person's share of a shared
        # Opportunity, unrounded until the response so that the zone, brand
        # and headline totals add back to the full values.
        for user_id, name, account_id, zone_id, zone_name, amount in repo.won_by_person_account(
            current_user, sbu_id, start_dt, end_dt
        ):
            acc = person(user_id, name)
            if account_id in acc.customers:
                acc.customers[account_id][2] += amount
            else:
                acc.unplanned_won += amount
            zones.setdefault((zone_id, zone_name), [_ZERO, _ZERO])[1] += amount

        brand_wins = repo.won_by_person_brand(current_user, sbu_id, start_dt, end_dt) if detail else []
        for user_id, brand_id, brand_name, amount in brand_wins:
            brand_names[brand_id] = brand_name
            acc = people.get(user_id)
            if acc is None:
                continue  # added above if they have wins; guard anyway
            acc.brands.setdefault(brand_id, [brand_name, _ZERO, _ZERO])[2] += amount

        for user_id, name, amount in repo.po_received_by_person(current_user, sbu_id, q_start, q_end):
            person(user_id, name).po_received += amount
        for owner_id, owner_name, count in repo.no_po_date_counts(
            current_user, sbu_id, start_dt, end_dt, include_open=state is QuarterState.CURRENT
        ):
            person(owner_id, owner_name).no_po_date = count

        if detail and state is not QuarterState.PAST:
            closing_from = q_start if state is QuarterState.FUTURE else None
            for user_id, name, amount in repo.expected_by_person(current_user, sbu_id, closing_from, q_end):
                person(user_id, name).expected = amount
            # Owner only: fixing a missing date is the owner's job.
            for owner_id, owner_name, count in repo.undated_counts(current_user, sbu_id):
                person(owner_id, owner_name).undated = count
        ordered = sorted(people.values(), key=lambda p: p.display_name.lower())
        person_targets = repo.person_targets(sbu_id, planning_period)
        managers = repo.managers_of([p.user_id for p in ordered])
        # D8: a manager's row carries their team's Won. Their reps are the
        # people whose plan doesn't count and who report to them, including
        # one since deactivated, so their Won stays with the manager (D13).
        for p in ordered:
            boss = people.get(managers.get(p.user_id))
            if boss is not None and boss.counts and not boss.is_general_manager and not p.counts:
                boss.team.append(p)
        # Each person's target brand by brand (Brand Targets per Person D19);
        # the Year view shows no brands. The General Manager has no target of
        # their own, so theirs are the SBU's (D34), which only Admin and the
        # General Manager may read (0062).
        brand_targets = (
            self.target_repository.brand_amounts_for([p.user_id for p in ordered], sbu_id, planning_period)
            if detail
            else {}
        )
        if detail and current_user.role.role_name in _OVERLAY_ROLES:
            general_managers = [p.user_id for p in ordered if p.is_general_manager]
            if general_managers:
                sbu_brands = self.target_repository.sbu_brand_targets(sbu_id, planning_period)
                brand_targets.update({user_id: sbu_brands for user_id in general_managers})
        rows = [
            self._person_response(
                p, state, person_targets.get(p.user_id), managers.get(p.user_id), brand_targets.get(p.user_id, [])
            )
            for p in ordered
        ]
        # Totals count every credited person, so real wins by someone outside
        # the roster (another SBU's person, someone since deactivated) stay in
        # the headline and zone/brand tables; only the person rows follow the
        # roster. Summed before rounding, so shares add back to full values.
        shown = [r for p, r in zip(ordered, rows, strict=True) if p.user_id in roster_ids]
        not_submitted = _not_submitted(roster)
        # What counts (D5), not the sum of the rows: a rep's own row shows their
        # plan, but a manager's figure already covers it.
        planned = sum((p.counted_planned for p in people.values()), _ZERO)
        po_received = sum((p.po_received for p in people.values()), _ZERO).quantize(_CENT)
        won = sum((p.won for p in people.values()), _ZERO).quantize(_CENT)
        expected = (
            None
            if state is QuarterState.PAST
            else sum((p.expected or _ZERO for p in people.values()), _ZERO).quantize(_CENT)
        )

        sbu_row = company_row = team_row = None
        role_name = current_user.role.role_name
        if role_name == "Area Manager" and current_user.sbu_id == sbu_id:
            # The team's own totals (the headline) against the Area Manager's
            # own target (Annual Target Planning D49) -- they no longer see
            # the SBU target (D34). No SBU-wide figures for this role.
            target = person_targets.get(current_user.id)
            team_row = TargetVsActualSummaryRow(
                target_lakhs=target,
                planned_lakhs=planned,
                po_received_lakhs=po_received,
                won_lakhs=won,
                percent_of_target=_percent_of_target(won, target),
            )
        elif role_name in _OVERLAY_ROLES or (role_name == "SBU Manager" and current_user.sbu_id == sbu_id):
            targets = repo.active_sbu_targets(planning_period)
            target = targets.get(sbu_id)
            # SBU-wide, not the caller's team: the SBU Manager and the GM are
            # measured against one target, so they must see the same figures
            # (code review 2026-10-06 -- the GM's own sales were missing).
            s_planned, s_po_received, s_won = repo.summary_totals(
                planning_period, q_start, q_end, start_dt, end_dt, sbu_id=sbu_id
            )
            sbu_row = TargetVsActualSummaryRow(
                target_lakhs=target,
                planned_lakhs=s_planned,
                po_received_lakhs=s_po_received,
                won_lakhs=s_won,
                percent_of_target=_percent_of_target(s_won, target),
            )
            if role_name in _OVERLAY_ROLES:
                c_planned, c_po_received, c_won = repo.summary_totals(
                    planning_period, q_start, q_end, start_dt, end_dt, sbu_id=None
                )
                # Company target = sum of the active SBUs' targets; a partial
                # sum would read as a real target, so it waits until every
                # active SBU has one.
                set_targets = [v for v in targets.values() if v is not None]
                c_target = sum(set_targets, _ZERO) if targets and len(set_targets) == len(targets) else None
                company_row = TargetVsActualSummaryRow(
                    target_lakhs=c_target,
                    planned_lakhs=c_planned,
                    po_received_lakhs=c_po_received,
                    won_lakhs=c_won,
                    percent_of_target=_percent_of_target(c_won, c_target),
                )
        brand_totals: dict[uuid.UUID, list[Decimal]] = {}
        for p in people.values():
            for brand_id, (_, b_planned, b_won) in p.brands.items():
                totals = brand_totals.setdefault(brand_id, [_ZERO, _ZERO])
                totals[0] += b_planned if p.counts else _ZERO  # D5
                totals[1] += b_won
        return TargetVsActualResponse(
            sbu_id=sbu_id,
            planning_period=planning_period,
            quarter_state=state,
            as_of=today,
            planned_lakhs=planned,
            po_received_lakhs=po_received,
            won_lakhs=won,
            expected_lakhs=expected,
            likely_finish_lakhs=won + (expected or _ZERO),
            percent_of_target=_percent_of_target(won, planned),
            no_po_date_count=sum(p.no_po_date for p in people.values()),
            roster_count=_roster_count(roster),
            not_submitted_count=not_submitted,
            sbu_row=sbu_row,
            company_row=company_row,
            team_row=team_row,
            people=shown,
            zones=[
                TargetVsActualZone(zone_id=zid, zone_name=zname, planned_lakhs=v[0], won_lakhs=v[1].quantize(_CENT))
                for (zid, zname), v in sorted(zones.items(), key=lambda kv: (kv[0][1] is None, kv[0][1] or ""))
            ]
            if detail
            else [],
            brands=[
                TargetVsActualBrand(
                    brand_id=bid, brand_name=brand_names[bid], planned_lakhs=v[0], won_lakhs=v[1].quantize(_CENT)
                )
                for bid, v in sorted(brand_totals.items(), key=lambda kv: brand_names[kv[0]].lower())
            ],
        )

    def get_target_vs_actual_year(
        self, sbu_id: uuid.UUID, fiscal_year: int, *, current_user: UserProfile
    ) -> TargetVsActualYearResponse:
        """Target vs Actuals for a fiscal year (Target vs Actuals Redesign D2,
        D6; Annual Target Planning D66, D81): the quarter view run once per
        counted quarter (from Oct-Dec 2026 for FY 2026-27, D66) and added up.
        Everything is "so far": the counted quarters up to the one we are in."""
        today = today_ist()
        periods = [f"{fiscal_year}-Q{n}" for n in range(1, 5)]
        # Periods are "YYYY-Qn", so they sort as text.
        counted = [p for p in periods if p >= FIRST_SAVED_PERIOD]
        starts_on = quarter_dates(periods[0])[0]
        if today < starts_on:
            # D6: nothing to show yet; the screen says when the year starts.
            return TargetVsActualYearResponse(
                sbu_id=sbu_id,
                fiscal_year=fiscal_year,
                as_of=today,
                not_started=True,
                starts_on=starts_on,
                first_counted_period=counted[0] if counted else None,
                won_lakhs=_ZERO,
                sbu_row=None,
                company_row=None,
                team_row=None,
                people=[],
            )
        by_period = {p: self.get_target_vs_actual(sbu_id, p, current_user=current_user, detail=False) for p in counted}
        so_far = [r for r in by_period.values() if r.quarter_state is not QuarterState.FUTURE]

        def total(values) -> Decimal:
            return sum(values, _ZERO)

        def target_total(targets) -> Decimal | None:
            # D81: a quarter so far without a target leaves the total unset;
            # a partial sum would read as a real target.
            targets = list(targets)
            return total(targets) if targets and None not in targets else None

        def summary(pick) -> TargetVsActualSummaryRow | None:
            rows = [pick(r) for r in so_far]
            if not rows or rows[0] is None:
                return None
            target = target_total(r.target_lakhs for r in rows)
            won = total(r.won_lakhs for r in rows)
            return TargetVsActualSummaryRow(
                target_lakhs=target,
                planned_lakhs=total(r.planned_lakhs for r in rows),
                po_received_lakhs=total(r.po_received_lakhs for r in rows),
                won_lakhs=won,
                percent_of_target=_percent_of_target(won, target),
            )

        # D2: a person's row is their year so far -- target and Won for the
        # counted quarters up to the one we are in.
        names: dict[uuid.UUID, tuple[str, uuid.UUID | None, bool]] = {}
        quarter_rows: dict[uuid.UUID, dict[str, TargetVsActualPerson]] = {}
        for p, r in by_period.items():
            for row in r.people:
                # latest quarter's line manager
                names[row.user_id] = (row.display_name, row.manager_id, row.is_general_manager)
                quarter_rows.setdefault(row.user_id, {})[p] = row
        people = []
        for user_id, (name, manager_id, is_gm) in sorted(names.items(), key=lambda kv: kv[1][0].lower()):
            own = quarter_rows[user_id]
            target_run: Decimal | None = None
            target_gap = False
            won_run = _ZERO
            own_won_run = _ZERO
            has_team = False
            po_run = _ZERO
            for p in counted:
                row = own.get(p)
                if row is None or by_period[p].quarter_state is QuarterState.FUTURE:
                    continue
                if row.target_lakhs is None:
                    target_gap = True  # D81: a partial sum would read as a real target
                else:
                    target_run = (target_run or _ZERO) + row.target_lakhs
                won_run += row.won_lakhs
                # D8: a manager's Won is their team's; a quarter without a
                # team adds their own, which is the same figure.
                own_won_run += row.won_lakhs if row.own_won_lakhs is None else row.own_won_lakhs
                has_team = has_team or row.own_won_lakhs is not None
                po_run += row.po_received_lakhs
            target_so_far = None if target_gap else target_run
            people.append(
                TargetVsActualYearPerson(
                    user_id=user_id,
                    display_name=name,
                    manager_id=manager_id,
                    is_general_manager=is_gm,
                    target_lakhs=target_so_far,
                    po_received_lakhs=po_run,
                    won_lakhs=won_run,
                    own_won_lakhs=own_won_run if has_team else None,
                    percent_of_target=_percent_of_target(won_run, target_so_far),
                )
            )

        return TargetVsActualYearResponse(
            sbu_id=sbu_id,
            fiscal_year=fiscal_year,
            as_of=today,
            not_started=False,
            starts_on=starts_on,
            first_counted_period=counted[0] if counted else None,
            won_lakhs=total(r.won_lakhs for r in so_far),
            sbu_row=summary(lambda r: r.sbu_row),
            company_row=summary(lambda r: r.company_row),
            team_row=summary(lambda r: r.team_row),
            people=people,
        )

    def get_roster(self, sbu_id: uuid.UUID, planning_period: str, *, current_user: UserProfile) -> TargetRosterResponse:
        """Target Planning's quarter roster: everyone Target vs Actuals lists,
        with their plan where the caller may see it, and the same total.
        Plan owners no longer on the team (moved SBU, deactivated) follow as
        on_team=False rows, so the rows explain the total and their plans can
        still be opened (code review 2026-10-06, Basheer)."""
        roster = _build_roster(self.repository, current_user, sbu_id, planning_period)
        managers = self.repository.managers_of([e.user_id for e in roster])
        targets = self.repository.person_targets(sbu_id, planning_period)
        # D6, D9: a manager is someone who counts and has reps on the roster.
        reps_of: dict[uuid.UUID, list[_RosterEntry]] = {}
        for e in roster:
            boss_id = managers.get(e.user_id)
            if e.on_roster and not e.counts and boss_id is not None:
                reps_of.setdefault(boss_id, []).append(e)

        def not_sent(e: _RosterEntry) -> bool:
            """D6: a manager with reps and no plan that counts."""
            return e.on_roster and e.counts and not e.is_general_manager and e.user_id in reps_of and not e.submitted

        def reps_total(e: _RosterEntry) -> Decimal | None:
            """D9: the reps' plans waiting or approved, against the manager's
            "My team" figure; only for a manager whose plan has one."""
            if not (e.counts and e.submitted and e.plan is not None and e.plan.team_amount_lakhs):
                return None
            return sum((r.own_figure for r in reps_of.get(e.user_id, [])), _ZERO)

        def reps_brand_totals(e: _RosterEntry) -> list[PersonBrandAmountResponse] | None:
            """D17: the plans reps_total adds up, brand by brand."""
            if reps_total(e) is None:
                return None
            totals: dict[uuid.UUID, tuple[str, Decimal]] = {}
            for r in reps_of.get(e.user_id, []):
                if not (r.submitted and r.plan is not None):
                    continue
                for split in r.plan.brand_splits:
                    _, so_far = totals.get(split.brand_id, ("", _ZERO))
                    totals[split.brand_id] = (split.brand.name, so_far + split.split_amount_lakhs)
            return [
                PersonBrandAmountResponse(brand_id=b, brand_name=n, amount_lakhs=a)
                for b, (n, a) in sorted(totals.items(), key=lambda item: item[1][0].lower())
            ]

        rows = []
        # Team members first, then former members; each group by name.
        for e in sorted(roster, key=lambda e: (not e.on_roster, e.display_name.lower())):
            # Drafts are private to their owner: a manager sees only "Draft".
            visible = e.plan is not None and (e.status is not RosterStatus.DRAFT or e.user_id == current_user.id)
            if not e.on_roster and not visible:
                # A former member's private draft: counts nothing, shows nothing.
                continue
            rows.append(
                TargetRosterPerson(
                    user_id=e.user_id,
                    display_name=e.display_name,
                    manager_id=managers.get(e.user_id),
                    on_team=e.on_roster,
                    plan_status=e.status,
                    counted_lakhs=e.counted,
                    counts=e.counts,
                    target_lakhs=targets.get(e.user_id),
                    figure_not_sent=not_sent(e),
                    nothing_to_plan=e.nothing_to_plan,
                    reps_total_lakhs=reps_total(e),
                    reps_brand_totals=reps_brand_totals(e),
                    previous_approved_total_lakhs=e.plan.previous_approved_total_lakhs if visible else None,
                    plan=TargetPlanResponse.model_validate(e.plan) if visible else None,
                )
            )
        return TargetRosterResponse(
            sbu_id=sbu_id,
            planning_period=planning_period,
            total_lakhs=sum((e.counted for e in roster), _ZERO),
            roster_count=_roster_count(roster),
            not_submitted_count=_not_submitted(roster),
            not_sent_manager_count=sum(1 for e in roster if not_sent(e)),
            people=rows,
        )

    @staticmethod
    def _person_response(
        p: _PersonAcc,
        state: QuarterState,
        target: Decimal | None,
        manager_id: uuid.UUID | None,
        brand_targets: list[tuple[uuid.UUID, str, Decimal]],
    ) -> TargetVsActualPerson:
        # D8: a manager's Won is their team's -- their reps' plus their own;
        # their own shows beside it. Their Plan is their one figure.
        planned, own_won = p.planned, p.won.quantize(_CENT)
        team_won = p.team_won.quantize(_CENT)
        won = own_won + team_won
        expected = None if state is QuarterState.PAST else (p.expected or _ZERO).quantize(_CENT)
        customers = [
            TargetVsActualCustomer(
                account_id=aid, account_name=h[0], planned_lakhs=h[1], won_lakhs=h[2].quantize(_CENT)
            )
            for aid, h in sorted(p.customers.items(), key=lambda kv: kv[1][0].lower())
        ]
        if p.team_amount or team_won:
            # "My team" has no hospital; its Won is the reps' (so the table
            # adds up to the team Won above it).
            customers.append(
                TargetVsActualCustomer(
                    account_id=None, account_name="My team", planned_lakhs=p.team_amount, won_lakhs=team_won
                )
            )
        if p.unassigned:
            customers.append(
                TargetVsActualCustomer(
                    account_id=None,
                    account_name="Not assigned to a customer",
                    planned_lakhs=p.unassigned,
                    won_lakhs=_ZERO,
                )
            )
        if p.unplanned_won:
            customers.append(
                TargetVsActualCustomer(
                    account_id=None,
                    account_name="Unplanned",
                    planned_lakhs=_ZERO,
                    won_lakhs=p.unplanned_won.quantize(_CENT),
                )
            )
        # The manager's one brand split covers the whole figure; the reps'
        # Won per brand is added to it (their own splits are not).
        brands = {bid: list(b) for bid, b in p.brands.items()}
        for rep in p.team:
            for bid, b in rep.brands.items():
                # Only a brand with Won: one a rep merely planned would add an
                # empty ₹0 / ₹0 line to the manager's row.
                if b[2]:
                    brands.setdefault(bid, [b[0], _ZERO, _ZERO])[2] += b[2]
        # D19: a brand with a target but no plan or Won still gets its row.
        for bid, name, _ in brand_targets:
            brands.setdefault(bid, [name, _ZERO, _ZERO])
        target_by_brand = {bid: amount for bid, _, amount in brand_targets}
        return TargetVsActualPerson(
            user_id=p.user_id,
            display_name=p.display_name,
            manager_id=manager_id,
            is_general_manager=p.is_general_manager,
            plan_status=p.plan_status,
            previous_approved_total_lakhs=p.previous_approved_total,
            target_lakhs=target,
            planned_lakhs=planned,
            po_received_lakhs=p.po_received.quantize(_CENT),
            won_lakhs=won,
            own_won_lakhs=own_won if p.team else None,
            expected_lakhs=expected,
            likely_finish_lakhs=won + (expected or _ZERO),
            percent_of_target=_percent_of_target(won, planned),
            undated_opportunity_count=p.undated,
            no_po_date_count=p.no_po_date,
            customers=customers,
            brands=[
                TargetVsActualBrand(
                    brand_id=bid,
                    brand_name=b[0],
                    planned_lakhs=b[1],
                    won_lakhs=b[2].quantize(_CENT),
                    target_lakhs=target_by_brand.get(bid),
                )
                for bid, b in sorted(brands.items(), key=lambda kv: kv[1][0].lower())
            ],
        )
