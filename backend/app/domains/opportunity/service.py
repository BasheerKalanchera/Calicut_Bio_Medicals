import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import func

from app.core.exceptions import (
    AuthorizationError,
    BusinessRuleViolation,
    ConflictError,
    NotFoundError,
)
from app.core.user_rules import refuse_marketing_user
from app.domains.activity.schemas import ReminderUpdate
from app.domains.activity.service import ActivityService, ReminderService
from app.domains.notification.service import NotificationService
from app.domains.opportunity.models import Opportunity, OpportunityItem, OpportunityStakeholder, Split
from app.domains.opportunity.repository import OpportunityRepository
from app.domains.opportunity.schemas import (
    ItemsBulkUpdate,
    OpportunityCreate,
    OpportunityItemCreate,
    OpportunityUpdate,
    SplitsBulkUpdate,
    StageChangeNote,
    StakeholderLinkCreate,
    StakeholderLinkUpdate,
)
from app.domains.opportunity.validators import (
    COMPETITOR_WON,
    validate_high_chance_closure_date,
    validate_po_date,
    validate_po_date_kept,
    validate_stage_transition,
    validate_status_transition,
)
from app.domains.organization.models import UserProfile

# BR-OP-22: the On Hold next action's due date is compared as an IST day.
_IST = ZoneInfo("Asia/Kolkata")

# BR-OP-12: only these roles may create an Opportunity outside their own SBU.
_SBU_OVERRIDE_ROLES = {"Admin", "General Manager"}

# BR-OP-14: gate override approver must be the owner's own manager (holding
# this role) or, as an escalation path, any user holding the GM role.
_GATE_OVERRIDE_MANAGER_ROLE = "Area Manager"
_GATE_OVERRIDE_ESCALATION_ROLE = "General Manager"

# BR-FIN-08: who may change a split. Mirrors opportunity_tier_visibility minus
# its two "visitor" arms (split participant, Next Action assignee) -- they can
# see a deal's split but not change it.
_SPLIT_EDIT_DENIED_MSG = "Only the Opportunity's owner, their managers, or GM/Admin can change this split."
_SPLIT_EDIT_WON_MSG = "This Opportunity is Won — only the General Manager can change its split."
_SPLIT_EDIT_LOST_MSG = "This Opportunity is Lost — its split can no longer be changed."

# Margin Report plan D13: once an Opportunity is Won or Lost, only GM/Admin may
# change its products, and each save says why. Everyone else is refused.
_PRODUCT_EDIT_ROLES = {"Admin", "General Manager"}
_PRODUCT_EDIT_DENIED_MSG = "This Opportunity is {status} — only the General Manager or Admin can change its products."
_PRODUCT_REASON_MSG = "Say why the products are being changed (who asked for this change, and why)."
_PRODUCT_SINGLE_EDIT_MSG = (
    "This Opportunity is {status} — change its products from the Products tab, which asks for a reason."
)
_STATUS_WORD = {"WON": "Won", "LOST": "Lost"}


@dataclass(frozen=True)
class _LineSnapshot:
    """A product line as it was before a save, for the change list in the Note."""

    product_id: uuid.UUID | None
    label: str
    description: str | None
    quantity: int
    unit_price_lakhs: Decimal
    discount_lakhs: Decimal
    line_type: str

    @classmethod
    def of(cls, line: OpportunityItem, *, name: str | None) -> "_LineSnapshot":
        return cls(
            product_id=line.product_id,
            label=name or line.description or "Line",
            description=line.description,
            quantity=line.quantity,
            unit_price_lakhs=line.unit_price_lakhs,
            discount_lakhs=line.discount_lakhs,
            line_type=line.line_type,
        )


def _money(value: Decimal) -> str:
    return f"₹{Decimal(value):.2f}L"


def _match_readded_lines(
    before: list[OpportunityItem], incoming: list[OpportunityItemCreate]
) -> list[OpportunityItemCreate]:
    """A product removed and added again before Save arrives as a new line. It
    takes the removed line's id, so that line is updated in place: a second row
    for the same product would break the one-line-per-product rule, and on a Won
    Opportunity the line keeps its saved cost (Margin Report plan D13g)."""
    existing_ids = {line.id for line in before}
    kept_ids = {item.id for item in incoming if item.id in existing_ids}
    removed = {
        (line.product_id, line.line_type): line.id
        for line in before
        if line.id not in kept_ids and line.product_id is not None
    }
    result = []
    for item in incoming:
        if item.id not in existing_ids:
            line_id = removed.pop((item.product_id, item.line_type), None)
            if line_id is not None:
                item = item.model_copy(update={"id": line_id})
        result.append(item)
    return result


def _items_value(items: list[OpportunityItemCreate]) -> Decimal | None:
    """BR-FIN-03: the Opportunity Value from its product lines -- Buyback lines
    come off the total. None when there are no lines."""
    if not items:
        return None
    return sum(
        (
            (-1 if item.line_type == "BUYBACK" else 1)
            * (item.quantity * item.unit_price_lakhs - item.discount_lakhs)
            for item in items
        ),
        Decimal("0"),
    )


def _describe_item_changes(
    before: dict[uuid.UUID, _LineSnapshot],
    incoming: list[OpportunityItemCreate],
    names: dict[uuid.UUID, str],
) -> list[str]:
    """One plain line per added, removed or changed product line, in the order
    Added, Removed, Changed. Empty when the save changes nothing. Shows sold
    prices only -- never a cost (BR-CAT-04)."""
    kept_ids = {i.id for i in incoming if i.id in before}
    added, changed = [], []
    for item in incoming:
        old = before.get(item.id) if item.id is not None else None
        label = names.get(item.product_id) if item.product_id else None
        if label is None and old is not None and old.product_id == item.product_id:
            label = old.label
        label = label or item.description or "Line"
        if old is None:
            added.append(
                f"- Added: {label} x {item.quantity} at {_money(item.unit_price_lakhs)} each"
                + (f", discount {_money(item.discount_lakhs)}" if item.discount_lakhs else "")
            )
            continue
        parts = []
        if old.product_id != item.product_id or old.line_type != item.line_type:
            parts.append(f"was {old.label}")
        if (old.description or "") != (item.description or ""):
            parts.append(f'description "{old.description or ""}" → "{item.description or ""}"')
        if old.quantity != item.quantity:
            parts.append(f"quantity {old.quantity} → {item.quantity}")
        if old.unit_price_lakhs != item.unit_price_lakhs:
            parts.append(f"price {_money(old.unit_price_lakhs)} → {_money(item.unit_price_lakhs)}")
        if old.discount_lakhs != item.discount_lakhs:
            parts.append(f"discount {_money(old.discount_lakhs)} → {_money(item.discount_lakhs)}")
        if parts:
            changed.append(f"- Changed: {label} ({'; '.join(parts)})")
    removed = [f"- Removed: {old.label} x {old.quantity}" for line_id, old in before.items() if line_id not in kept_ids]
    return [*added, *removed, *changed]


class OpportunityService:
    def __init__(
        self,
        repository: OpportunityRepository,
        notification_service: NotificationService,
        activity_service: ActivityService | None = None,
        reminder_service: ReminderService | None = None,
    ):
        self.repository = repository
        self.notification_service = notification_service
        # BR-OP-22: record the note saved with a stage or status change.
        # Optional only so callers that never change stage or status needn't
        # build them; update_opportunity refuses such a change without them.
        self.activity_service = activity_service
        self.reminder_service = reminder_service

    # ------------------------------------------------------------------
    # Pipeline / list
    # ------------------------------------------------------------------

    def list_pipeline(
        self,
        *,
        account_id: uuid.UUID | None = None,
        stage_id: uuid.UUID | None = None,
        status_id: uuid.UUID | None = None,
        owner_id: uuid.UUID | None = None,
        zone_id: uuid.UUID | None = None,
        sbu_id: uuid.UUID | None = None,
        product_id: uuid.UUID | None = None,
        brand_id: uuid.UUID | None = None,
        has_trade_in: bool = False,
        has_no_items: bool = False,
        open_only: bool = False,
        zone_exact: bool = False,
        closed_after: datetime | None = None,
        closed_before: datetime | None = None,
        owner_team_only: bool = False,
        current_user: UserProfile | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[Opportunity], int]:
        offset = (page - 1) * page_size
        items = self.repository.list_pipeline(
            account_id=account_id,
            stage_id=stage_id,
            status_id=status_id,
            owner_id=owner_id,
            zone_id=zone_id,
            sbu_id=sbu_id,
            product_id=product_id,
            brand_id=brand_id,
            has_trade_in=has_trade_in,
            has_no_items=has_no_items,
            open_only=open_only,
            zone_exact=zone_exact,
            closed_after=closed_after,
            closed_before=closed_before,
            owner_team_only=owner_team_only,
            current_user=current_user,
            offset=offset,
            limit=page_size,
        )
        total = self.repository.count_pipeline(
            account_id=account_id,
            stage_id=stage_id,
            status_id=status_id,
            owner_id=owner_id,
            zone_id=zone_id,
            sbu_id=sbu_id,
            product_id=product_id,
            brand_id=brand_id,
            has_trade_in=has_trade_in,
            has_no_items=has_no_items,
            open_only=open_only,
            zone_exact=zone_exact,
            closed_after=closed_after,
            closed_before=closed_before,
            owner_team_only=owner_team_only,
            current_user=current_user,
        )
        return items, total

    def list_by_account(self, account_id: uuid.UUID) -> list[Opportunity]:
        self._require_account(account_id)
        return self.repository.list_by_account(account_id)

    def get_opportunity(self, opportunity_id: uuid.UUID) -> Opportunity:
        opportunity = self.repository.get_for_detail(opportunity_id)
        if opportunity is None:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        return opportunity

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    def create_opportunity(
        self,
        account_id: uuid.UUID,
        data: OpportunityCreate,
        *,
        created_by: uuid.UUID,
        sbu_id: uuid.UUID,
        role_name: str | None = None,
    ) -> Opportunity:
        if self.activity_service is None:
            raise RuntimeError("OpportunityService needs the activity service to record a first activity.")
        self.activity_service.check_first_activity_type(data.first_activity.activity_type)
        self._require_account(account_id)

        # BR-OP-12: caller's own SBU by default. Admin/General Manager have no
        # meaningful "own" SBU (their profile's sbu_id is empty), so they must
        # always explicitly choose one -- never silently defaulted.
        target_sbu_id = sbu_id
        if role_name in _SBU_OVERRIDE_ROLES:
            if data.sbu_id is None:
                raise BusinessRuleViolation(
                    "SBU is required to create an Opportunity as Admin or General Manager"
                )
            if not self.repository.sbu_exists(data.sbu_id):
                raise NotFoundError(f"SBU {data.sbu_id} not found")
            target_sbu_id = data.sbu_id
        elif data.sbu_id is not None and data.sbu_id != sbu_id:
            raise AuthorizationError(
                "Only Admin and General Manager roles can create an Opportunity outside their own SBU"
            )

        self._validate_item_sbus(
            target_sbu_id, {item.product_id for item in data.items if item.product_id is not None}
        )

        new_stage = self.repository.get_stage(data.stage_id)
        if not new_stage:
            raise NotFoundError(f"Stage {data.stage_id} not found")

        new_status = self.repository.get_status(data.status_id)
        if not new_status:
            raise NotFoundError(f"Status {data.status_id} not found")

        lead_source_name: str | None = None
        if data.lead_source_id:
            lead_source = self.repository.get_lead_source(data.lead_source_id)
            if lead_source:
                lead_source_name = lead_source.name

        # Marketing User access plan D2/D3: marketing staff are not part of the
        # sales team -- not an owner, not the referring colleague (a marketing
        # referral is written as the outside-recommendation note instead).
        self._refuse_marketing_user(data.owner_id, "the owner of an Opportunity")
        if data.referred_by_user_id is not None:
            self._refuse_marketing_user(data.referred_by_user_id, "the colleague who referred an Opportunity")

        if data.gate_override_approver_id is not None:
            self._validate_gate_override(data.owner_id, data.gate_override_approver_id)

        # BR-OP-17: no creating directly as Won -- an Opportunity must be saved at
        # Payment Pending before it can be marked Won (Basheer, 2026-10-03).
        if new_status.status_code == "WON":
            raise BusinessRuleViolation(
                "An Opportunity can't be created as Won. Create it as Active, move it to "
                "Payment Pending, then mark it as Won."
            )

        validate_po_date(data.po_date)

        # BR-OP-00: gates apply even on creation at a non-Lead stage
        validate_stage_transition(
            new_stage_order=new_stage.display_order,
            current_stage_order=0,
            lead_source_id=data.lead_source_id,
            lead_source_name=lead_source_name,
            indicative_value=data.indicative_value,
            demo_start_date=data.demo_start_date,
            expected_closure_date=data.expected_closure_date,
            po_number=data.po_number,
            has_items=bool(data.items),
            gate_override_approver_id=data.gate_override_approver_id,
            po_date=data.po_date,
        )

        validate_status_transition(
            current_status_code="ACTIVE",
            current_is_terminal=False,
            new_status_code=new_status.status_code,
            loss_reason_id=None,
            loss_reason_code=None,
            competitor_name=None,
            hold_reason_id=None,
            reactivation_date=None,
            po_number=data.po_number,
            has_items=bool(data.items),
            po_date=data.po_date,
        )

        # BR-OP-19
        validate_high_chance_closure_date(
            stage_order=new_stage.display_order,
            status_code=new_status.status_code,
            win_probability=data.win_probability,
            expected_closure_date=data.expected_closure_date,
        )

        opportunity = Opportunity(
            account_id=account_id,
            sbu_id=target_sbu_id,
            name=data.name,
            owner_id=data.owner_id,
            stage_id=data.stage_id,
            status_id=data.status_id,
            win_probability=data.win_probability,
            project_id=data.project_id,
            lead_source_id=data.lead_source_id,
            indicative_value=data.indicative_value,
            expected_closure_date=data.expected_closure_date,
            demo_start_date=data.demo_start_date,
            demo_end_date=data.demo_end_date,
            po_number=data.po_number,
            po_date=data.po_date,
            referred_by_user_id=data.referred_by_user_id,
            referred_by_note=data.referred_by_note,
            gate_override_approver_id=data.gate_override_approver_id,
            gate_override_reason_id=data.gate_override_reason_id,
            gate_override_note=data.gate_override_note,
            gate_override_set_at=func.now() if data.gate_override_approver_id is not None else None,
            gate_override_set_by=created_by if data.gate_override_approver_id is not None else None,
            high_priority_manual=data.high_priority_manual,
            # An Opportunity can be created directly at a terminal status other
            # than Won (BR-OP-17 refuses Won above) -- same closed_at stamping
            # rule as update_opportunity's transition path applies here too.
            closed_at=func.now() if new_status.is_terminal else None,
            created_by=created_by,
            updated_by=created_by,
        )
        opp = self.repository.create(opportunity)

        for item_data in data.items:
            self._create_item(opp.id, item_data, created_by=created_by)

        # BR-OP-21: the first activity and its next action, in the same
        # transaction -- refused together or saved together. The next action
        # goes to the Opportunity's owner unless the form said otherwise (D16).
        first = data.first_activity
        self.activity_service.log_first_activity(
            opportunity_id=opp.id,
            account_id=account_id,
            project_id=opp.project_id,
            activity_type=first.activity_type,
            activity_date=first.activity_date,
            notes=first.notes,
            next_action_text=first.next_action_text,
            next_action_due_date=first.next_action_due_date,
            next_action_owner_id=first.next_action_owner_id or data.owner_id,
            created_by=created_by,
        )

        if data.owner_id != created_by:
            self.notification_service.notify_opportunity_assigned(
                recipient_user_id=data.owner_id,
                opportunity_id=opp.id,
                actor_id=created_by,
            )

        if data.gate_override_approver_id is not None:
            self.notification_service.notify_gate_override_named(
                recipient_user_id=data.gate_override_approver_id,
                opportunity_id=opp.id,
                actor_id=created_by,
            )

        return opp

    # ------------------------------------------------------------------
    # Update (PATCH semantics — only provided fields are changed)
    # ------------------------------------------------------------------

    def update_opportunity(
        self,
        opportunity_id: uuid.UUID,
        data: OpportunityUpdate,
        *,
        updated_by: uuid.UUID,
    ) -> Opportunity:
        # BR-OP-22: only a note that closes a next action chooses its type (the
        # schema fixes the other at Note).
        note = data.change_note
        if note is not None and note.close_reminder_id is not None:
            if self.activity_service is None:
                raise RuntimeError("OpportunityService was built without its activity service")
            self.activity_service.check_change_note_type(note.activity_type)

        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")

        updates = data.model_dump(exclude_unset=True)
        # BR-OP-17: the payment tick is a request flag, not a column, and the
        # payment note is accepted only with the move to Won (applied below) --
        # never on its own, so it can't drift from what was confirmed.
        confirm_full_payment = bool(updates.pop("confirm_full_payment", False))
        full_payment_note = updates.pop("full_payment_note", None)
        # BR-OP-22: a stage or status change carries a note in the same save;
        # resending the same stage or status isn't a change and takes none.
        updates.pop("change_note", None)
        change_note = data.change_note
        is_stage_or_status_change = (
            updates.get("stage_id", opportunity.stage_id) != opportunity.stage_id
            or updates.get("status_id", opportunity.status_id) != opportunity.status_id
        )
        if is_stage_or_status_change and change_note is None:
            raise BusinessRuleViolation("A stage or status change needs a note saying why.")
        if change_note is not None and not is_stage_or_status_change:
            raise BusinessRuleViolation("A change note is only taken with a stage or status change.")
        if not updates:
            return opportunity

        # Marketing User access plan D2/D3: only a *change* is refused -- the
        # Opportunity Edit pop-up resends the stored owner and referring
        # colleague on every save, and a record that already names one (found
        # on UAT, 2 Dec) must stay editable.
        new_owner = updates.get("owner_id")
        if new_owner is not None and new_owner != opportunity.owner_id:
            self._refuse_marketing_user(new_owner, "the owner of an Opportunity")
        new_referrer = updates.get("referred_by_user_id")
        if new_referrer is not None and new_referrer != opportunity.referred_by_user_id:
            self._refuse_marketing_user(new_referrer, "the colleague who referred an Opportunity")

        if "po_date" in updates:
            validate_po_date(updates["po_date"])

        # Capture current state before applying updates
        current_stage = self.repository.get_stage(opportunity.stage_id)
        current_status = self.repository.get_status(opportunity.status_id)
        if not current_stage or not current_status:
            raise NotFoundError("Current stage or status not found")

        current_stage_order = current_stage.display_order
        current_status_code = current_status.status_code
        current_is_terminal = current_status.is_terminal

        # BR-OP-09: a Won/Lost Opportunity's stage is frozen. Status changes are
        # refused in validate_status_transition, but a stage-only save would
        # otherwise slip past it (e.g. moving a Won one back to Lead, which
        # BR-OP-17 exists to prevent). Resending the same stage is fine.
        if current_is_terminal and updates.get("stage_id", opportunity.stage_id) != opportunity.stage_id:
            raise BusinessRuleViolation(
                f"Cannot change the stage of a {current_status_code} opportunity."
            )

        # Captured before the setattr loop below overwrites it.
        previous_owner_id = opportunity.owner_id
        previous_gate_override_approver_id = opportunity.gate_override_approver_id
        previous_po_date = opportunity.po_date

        # Apply field updates
        for field, value in updates.items():
            setattr(opportunity, field, value)
        opportunity.updated_by = updated_by

        # BR-OP-14: validate + stamp + notify only when this request actually
        # sets a *new* gate override approver (previously null, or changed to
        # a different approver) -- the frontend always resends
        # gate_override_approver_id once the checkbox is checked, so keying
        # off "field present in updates" alone (the original bug, fixed
        # 2026-08-27) re-stamped set_at/set_by -- and would have re-notified
        # the approver -- on every unrelated edit, not just the one that
        # actually set it.
        if (
            "gate_override_approver_id" in updates
            and opportunity.gate_override_approver_id is not None
            and opportunity.gate_override_approver_id != previous_gate_override_approver_id
        ):
            self._validate_gate_override(opportunity.owner_id, opportunity.gate_override_approver_id)
            opportunity.gate_override_set_at = func.now()
            opportunity.gate_override_set_by = updated_by
            self.notification_service.notify_gate_override_named(
                recipient_user_id=opportunity.gate_override_approver_id,
                opportunity_id=opportunity.id,
                actor_id=updated_by,
            )

        # Opportunity-assignment notification: fires only on an actual
        # reassignment to someone else -- not a no-op re-save of the same
        # owner, not an explicit-null owner_id (schema allows it but the
        # column is NOT NULL; the update itself will fail below), and not
        # the actor assigning it to themselves.
        new_owner_id = updates.get("owner_id")
        if (
            new_owner_id is not None
            and new_owner_id != previous_owner_id
            and new_owner_id != updated_by
        ):
            self.notification_service.notify_opportunity_assigned(
                recipient_user_id=new_owner_id,
                opportunity_id=opportunity.id,
                actor_id=updated_by,
            )

        # Resolve effective stage and status after updates
        effective_stage = (
            self.repository.get_stage(opportunity.stage_id) if "stage_id" in updates
            else current_stage
        )
        effective_status = (
            self.repository.get_status(opportunity.status_id) if "status_id" in updates
            else current_status
        )
        if not effective_stage:
            raise NotFoundError(f"Stage {opportunity.stage_id} not found")
        if not effective_status:
            raise NotFoundError(f"Status {opportunity.status_id} not found")

        validate_po_date_kept(
            previous_po_date=previous_po_date,
            po_date=opportunity.po_date,
            stage_order=effective_stage.display_order,
            status_code=effective_status.status_code,
        )

        has_items = self.repository.has_items(opportunity_id)

        lead_source_name: str | None = None
        if opportunity.lead_source_id:
            lead_source = self.repository.get_lead_source(opportunity.lead_source_id)
            if lead_source:
                lead_source_name = lead_source.name

        # BR-OP-00 / BR-OP-01: stage gate validation on advance
        if "stage_id" in updates:
            validate_stage_transition(
                new_stage_order=effective_stage.display_order,
                current_stage_order=current_stage_order,
                lead_source_id=opportunity.lead_source_id,
                lead_source_name=lead_source_name,
                indicative_value=opportunity.indicative_value,
                demo_start_date=opportunity.demo_start_date,
                expected_closure_date=opportunity.expected_closure_date,
                po_number=opportunity.po_number,
                has_items=has_items,
                gate_override_approver_id=opportunity.gate_override_approver_id,
                po_date=opportunity.po_date,
            )

        # BR-OP-14 (2026-08-27 fix): a save that *clears* the override must
        # not let the deal silently keep sitting at a stage whose gates it
        # never actually satisfied without the waiver -- gates only fire on
        # a forward stage move (validate_stage_transition returns immediately
        # when new_stage_order <= current_stage_order), so without this, an
        # uncheck-and-save at an already-reached stage sailed through even
        # with the required date still blank, erasing the one audit signal
        # (the named approver) that a shortcut was ever taken while keeping
        # its effect. Re-check the *current* effective stage's cumulative
        # gates as if arriving there fresh (current_stage_order=0, same
        # pattern create_opportunity uses for a brand-new Opportunity created
        # directly at a non-Lead stage), now that the override is gone. Only
        # the clear transition needs this -- a genuine forward move is
        # already checked above, and every other save (override staying set,
        # staying unset) doesn't change what exemption applies.
        if (
            "gate_override_approver_id" in updates
            and previous_gate_override_approver_id is not None
            and opportunity.gate_override_approver_id is None
        ):
            validate_stage_transition(
                new_stage_order=effective_stage.display_order,
                current_stage_order=0,
                lead_source_id=opportunity.lead_source_id,
                lead_source_name=lead_source_name,
                indicative_value=opportunity.indicative_value,
                demo_start_date=opportunity.demo_start_date,
                expected_closure_date=opportunity.expected_closure_date,
                po_number=opportunity.po_number,
                has_items=has_items,
                gate_override_approver_id=None,
                po_date=opportunity.po_date,
            )

        moved_to_won = False

        # BR-OP-02 / BR-OP-03 / BR-OP-05 / BR-OP-09: status transition validation
        if "status_id" in updates:
            loss_reason_code: str | None = None
            if opportunity.loss_reason_id:
                loss_reason = self.repository.get_loss_reason(opportunity.loss_reason_id)
                if loss_reason:
                    loss_reason_code = loss_reason.reason_code

            validate_status_transition(
                current_status_code=current_status_code,
                current_is_terminal=current_is_terminal,
                new_status_code=effective_status.status_code,
                loss_reason_id=opportunity.loss_reason_id,
                loss_reason_code=loss_reason_code,
                competitor_name=opportunity.competitor_name,
                hold_reason_id=opportunity.hold_reason_id,
                reactivation_date=opportunity.reactivation_date,
                po_number=opportunity.po_number,
                has_items=has_items,
                current_stage_order=current_stage_order,
                new_stage_order=effective_stage.display_order,
                full_payment_confirmed=confirm_full_payment,
                po_date=opportunity.po_date,
            )

            # BR-OP-17: stamp who confirmed full payment, and when, plus the
            # optional note, on the move to Won (BR-OP-09: only ever once).
            if effective_status.status_code == "WON" and current_status_code != "WON":
                moved_to_won = True
                opportunity.full_payment_confirmed_at = func.now()
                opportunity.full_payment_confirmed_by = updated_by
                opportunity.full_payment_note = full_payment_note

            # Sales Report needs the real date a deal closed, not `updated_at`
            # (which changes on any unrelated edit). Stamped once, exactly
            # when the deal first becomes terminal -- BR-OP-09 above already
            # forbids leaving a terminal status, so this can never re-fire.
            if effective_status.is_terminal and opportunity.closed_at is None:
                opportunity.closed_at = func.now()

        # BR-OP-19: on every save of the Opportunity itself, after the merged
        # values are known (D9) -- an On Hold one made Active again is held to
        # it on that save (D16). A value-only save is the products panel
        # syncing its total (OpportunityDetailScreen.tsx ProductsTab), which
        # D9 says is never refused (E2E step 9, 2026-10-15).
        if set(updates) != {"indicative_value"}:
            validate_high_chance_closure_date(
                stage_order=effective_stage.display_order,
                status_code=effective_status.status_code,
                win_probability=opportunity.win_probability,
                expected_closure_date=opportunity.expected_closure_date,
            )

        # BR-OP-03: competitor details belong only to "Competitor Won" -- any
        # other loss reason clears them, so a box the rep can't see keeps nothing.
        if effective_status.status_code == "LOST" and opportunity.loss_reason_id:
            reason = self.repository.get_loss_reason(opportunity.loss_reason_id)
            if reason and reason.reason_code != COMPETITOR_WON:
                opportunity.competitor_name = None
                opportunity.competitor_product_name = None

        opportunity = self.repository.update(opportunity)
        if moved_to_won:
            # Margin Report plan D4: save each product's cost as it is today, on the
            # first move to Won (after the flush, so a failed save stamps nothing).
            self.repository.stamp_cost_at_won(opportunity_id)
        if change_note is not None:
            # After the flush above, so the closing's Won/Lost follow-up
            # exemption (BR-ACT-05) reads the new status.
            self._record_change_note(
                opportunity,
                change_note,
                status_code=effective_status.status_code,
                changed_by=updated_by,
            )
        return opportunity

    def _record_change_note(
        self,
        opportunity: Opportunity,
        note: StageChangeNote,
        *,
        status_code: str,
        changed_by: uuid.UUID,
    ) -> None:
        if self.activity_service is None or self.reminder_service is None:
            raise RuntimeError("OpportunityService needs the activity and reminder services to record a change note.")

        # Plan D12: optional when the change is to Won or Lost; required
        # otherwise (BR-ACT-04, BR-ACT-05).
        if status_code not in {"WON", "LOST"} and not note.next_action_text:
            raise BusinessRuleViolation(
                "A stage or status change needs a next action, unless the Opportunity is now Won or Lost."
            )
        # BR-OP-22: On Hold -- the next action is due by the re-activation date.
        if status_code == "ON_HOLD" and note.next_action_due_date and opportunity.reactivation_date:
            due = note.next_action_due_date
            due_day = (due if due.tzinfo else due.replace(tzinfo=_IST)).astimezone(_IST).date()
            if due_day > opportunity.reactivation_date:
                raise BusinessRuleViolation(
                    "For an On Hold Opportunity, the next action must be due on or before the re-activation date."
                )

        if note.close_reminder_id is not None:
            # Plan D13: the changer closes their own open next action; what
            # happened is the note.
            self.reminder_service.close_for_stage_change(
                note.close_reminder_id,
                opportunity_id=opportunity.id,
                closed_by=changed_by,
                data=ReminderUpdate(
                    is_completed=True,
                    activity_type=note.activity_type,
                    activity_date=note.activity_date,
                    notes=note.notes,
                    next_action_text=note.next_action_text,
                    next_action_due_date=note.next_action_due_date,
                    next_action_owner_id=note.next_action_owner_id,
                ),
            )
            return

        # BR-ACT-11 applied here: with an open next action of one's own on
        # this Opportunity, it is closed, not gone round with a Note. A
        # manager with none writes a Note; the owner's stays open (D13).
        if self.reminder_service.has_open_own_on_opportunity(opportunity.id, changed_by):
            raise BusinessRuleViolation(
                "You have an open next action on this Opportunity. Close it, saying why the stage or status changed."
            )
        self.activity_service.log_stage_change_note(
            opportunity_id=opportunity.id,
            account_id=opportunity.account_id,
            project_id=opportunity.project_id,
            activity_date=note.activity_date,
            notes=note.notes,
            next_action_text=note.next_action_text,
            next_action_due_date=note.next_action_due_date,
            next_action_owner_id=note.next_action_owner_id,
            created_by=changed_by,
        )

    # ------------------------------------------------------------------
    # Items
    # ------------------------------------------------------------------

    def list_items(self, opportunity_id: uuid.UUID) -> list[OpportunityItem]:
        return self.repository.list_items(opportunity_id)

    def add_item(
        self,
        opportunity_id: uuid.UUID,
        data: OpportunityItemCreate,
        *,
        created_by: uuid.UUID,
    ) -> OpportunityItem:
        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        # Margin Report plan D13: a Won/Lost Opportunity's products change only
        # through the Products tab's save, which records a reason. A single add
        # has no reason, so it is refused for everyone.
        closed = self._closed_status_code(opportunity)
        if closed:
            raise AuthorizationError(_PRODUCT_SINGLE_EDIT_MSG.format(status=_STATUS_WORD[closed]))
        self._validate_item_sbus(
            opportunity.sbu_id, {data.product_id} if data.product_id is not None else set()
        )
        return self._create_item(opportunity_id, data, created_by=created_by)

    def delete_item(self, item_id: uuid.UUID) -> None:
        item = self.repository.get_item(item_id)
        if not item:
            raise NotFoundError(f"Opportunity item {item_id} not found")
        opportunity = self.repository.get_for_update(item.opportunity_id)
        closed = self._closed_status_code(opportunity) if opportunity else None
        if closed:
            raise AuthorizationError(_PRODUCT_SINGLE_EDIT_MSG.format(status=_STATUS_WORD[closed]))
        self.repository.delete_item(item)

    def _closed_status_code(self, opportunity: Opportunity) -> str | None:
        """"WON" or "LOST" when the Opportunity is closed, else None."""
        status = self.repository.get_status(opportunity.status_id)
        code = status.status_code if status else None
        return code if code in _STATUS_WORD else None

    def _product_edit_refusal(self, opportunity: Opportunity, *, role_name: str) -> str | None:
        """Margin Report plan D13: the reason this user may not change this
        Opportunity's products, or None if they may. Open Opportunities are
        unchanged for every role (D13e). Single source for replace_items and
        the can-edit endpoint, so the screen and the server never disagree."""
        closed = self._closed_status_code(opportunity)
        if closed and role_name not in _PRODUCT_EDIT_ROLES:
            return _PRODUCT_EDIT_DENIED_MSG.format(status=_STATUS_WORD[closed])
        return None

    def can_edit_products(self, opportunity_id: uuid.UUID, *, role_name: str) -> bool:
        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        return self._product_edit_refusal(opportunity, role_name=role_name) is None

    def replace_items(
        self,
        opportunity_id: uuid.UUID,
        data: ItemsBulkUpdate,
        *,
        updated_by: uuid.UUID,
        role_name: str,
    ) -> list[OpportunityItem]:
        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        refusal = self._product_edit_refusal(opportunity, role_name=role_name)
        if refusal:
            raise AuthorizationError(refusal)
        self._validate_item_sbus(
            opportunity.sbu_id, {item.product_id for item in data.items if item.product_id is not None}
        )

        before = self.repository.list_items(opportunity.id)
        data = data.model_copy(update={"items": _match_readded_lines(before, data.items)})
        closed = self._closed_status_code(opportunity)
        if closed:
            return self._replace_closed_items(
                opportunity, data, before=before, closed=closed, updated_by=updated_by
            )
        return self._replace_items(opportunity.id, data, updated_by=updated_by)

    def _replace_closed_items(
        self,
        opportunity: Opportunity,
        data: ItemsBulkUpdate,
        *,
        before: list[OpportunityItem],
        closed: str,
        updated_by: uuid.UUID,
    ) -> list[OpportunityItem]:
        """Margin Report plan D13a-D13d: a GM/Admin save on a Won/Lost
        Opportunity. Nothing changed: save nothing and ask for no reason
        (D13b). Something changed: a reason is required, saved as one Note on
        the Activity tab that lists the changes (D13a). The Note is written
        straight through the activity service, not _record_change_note, so it
        is never refused for the changer's own open next action and neither
        closes nor creates one (D13d)."""
        if self.activity_service is None:
            raise RuntimeError("OpportunityService needs the activity service to record a product change note.")
        snapshot = {
            line.id: _LineSnapshot.of(line, name=line.product.name if line.product else None)
            for line in before
        }
        incoming_product_ids = {i.product_id for i in data.items if i.product_id is not None}
        names = self.repository.get_product_names(incoming_product_ids)
        change_lines = _describe_item_changes(snapshot, data.items, names)
        if not change_lines:
            return before

        reason = (data.reason or "").strip()
        if not reason:
            raise BusinessRuleViolation(_PRODUCT_REASON_MSG)

        result = self._replace_items(opportunity.id, data, updated_by=updated_by)
        # The value changes in the same save as the lines and the Note, so a
        # failure leaves none of the three half done.
        opportunity.indicative_value = _items_value(data.items)
        opportunity.updated_by = updated_by
        self.repository.update(opportunity)
        if closed == "WON":
            # D4/D13: a new or swapped line, or a Buyback line turned into a
            # Product line, takes today's catalog cost; any other line keeps
            # the cost it already has.
            touched = {
                line.id for line in result
                if line.id not in snapshot
                or snapshot[line.id].product_id != line.product_id
                or snapshot[line.id].line_type != line.line_type
            }
            if touched:
                self.repository.stamp_cost_at_won(opportunity.id, line_ids=touched)

        heading = f"Products changed on this {_STATUS_WORD[closed]} Opportunity."
        self.activity_service.log_stage_change_note(
            opportunity_id=opportunity.id,
            account_id=opportunity.account_id,
            project_id=opportunity.project_id,
            activity_date=datetime.now(_IST),
            notes="\n".join([heading, f"Reason: {reason}", *change_lines]),
            next_action_text=None,
            next_action_due_date=None,
            next_action_owner_id=None,
            created_by=updated_by,
        )
        return result

    def _replace_items(
        self, opportunity_id: uuid.UUID, data: ItemsBulkUpdate, *, updated_by: uuid.UUID
    ) -> list[OpportunityItem]:

        new_items = [
            OpportunityItem(
                id=item.id,
                opportunity_id=opportunity_id,
                product_id=item.product_id,
                description=item.description,
                quantity=item.quantity,
                unit_price_lakhs=item.unit_price_lakhs,
                discount_lakhs=item.discount_lakhs,
                line_type=item.line_type,
                created_by=updated_by,
                updated_by=updated_by,
            )
            for item in data.items
        ]
        return self.repository.replace_items(opportunity_id, new_items)

    # ------------------------------------------------------------------
    # Splits
    # ------------------------------------------------------------------

    def list_splits(self, opportunity_id: uuid.UUID) -> list[Split]:
        return self.repository.list_splits(opportunity_id)

    def _split_edit_refusal(
        self,
        opportunity: Opportunity,
        *,
        user_id: uuid.UUID,
        role_name: str,
        user_sbu_id: uuid.UUID,
    ) -> str | None:
        """BR-FIN-08: the reason this user may not change this opportunity's
        split, or None if they may. Single source for both replace_splits and
        the can-edit endpoint, so the screen and the server never disagree."""
        # Status first (ADR-028: Won/Lost are statuses, not stages).
        status = self.repository.get_status(opportunity.status_id)
        status_code = status.status_code if status else None
        if status_code == "LOST":
            return _SPLIT_EDIT_LOST_MSG
        if status_code == "WON":
            return None if role_name == "General Manager" else _SPLIT_EDIT_WON_MSG

        # Active / On Hold: the owner, anyone above them, or GM/Admin.
        if role_name in _SBU_OVERRIDE_ROLES or opportunity.owner_id == user_id:
            return None
        if role_name == "SBU Manager" and opportunity.sbu_id == user_sbu_id:
            return None
        if role_name == "Area Manager" and opportunity.sbu_id == user_sbu_id and (
            self.repository.account_in_user_zones(opportunity.account_id, user_id)
            or self.repository.get_owner_manager_id(opportunity.owner_id) == user_id
        ):
            return None
        return _SPLIT_EDIT_DENIED_MSG

    def can_edit_splits(
        self,
        opportunity_id: uuid.UUID,
        *,
        user_id: uuid.UUID,
        role_name: str,
        user_sbu_id: uuid.UUID,
    ) -> bool:
        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        return (
            self._split_edit_refusal(
                opportunity, user_id=user_id, role_name=role_name, user_sbu_id=user_sbu_id
            )
            is None
        )

    def replace_splits(
        self,
        opportunity_id: uuid.UUID,
        data: SplitsBulkUpdate,
        *,
        updated_by: uuid.UUID,
        role_name: str,
        user_sbu_id: uuid.UUID,
    ) -> list[Split]:
        opportunity = self.repository.get_for_update(opportunity_id)
        if not opportunity:
            raise NotFoundError(f"Opportunity {opportunity_id} not found")

        refusal = self._split_edit_refusal(
            opportunity, user_id=updated_by, role_name=role_name, user_sbu_id=user_sbu_id
        )
        if refusal:
            raise AuthorizationError(refusal)

        if data.splits:
            total = sum(s.split_percentage for s in data.splits)
            if total != Decimal("100"):
                raise BusinessRuleViolation(
                    f"Split percentages must sum to 100% (got {total}%)."
                )

        # ADR-037 (Business-Rules.md BR-FIN-06): cross-SBU splits on a single
        # Opportunity are no longer supported -- multi-SBU deals are modeled via
        # Project-linked, per-SBU Opportunities instead. Only newly-added
        # participants are checked; participants already on the opportunity before
        # this call are grandfathered, since replace_splits re-submits the full
        # list on every save and a legacy cross-SBU row would otherwise block all
        # future edits to that opportunity's splits, not just new additions.
        existing_user_ids = {s.user_id for s in self.repository.list_splits(opportunity_id)}
        new_user_ids = {s.user_id for s in data.splits} - existing_user_ids
        # Marketing User access plan D2: same grandfathering as above -- only a
        # newly added partner is refused.
        for user_id in new_user_ids:
            self._refuse_marketing_user(user_id, "a revenue split partner")
        if new_user_ids:
            sbu_by_user = self.repository.get_user_sbu_ids(new_user_ids)
            for user_id in new_user_ids:
                # BR-FIN-06 self-carve-out (2026-09-14): Admin/GM have no real SBU
                # (see the identical note in organization/repository.py's picker),
                # so they can never pass the same-SBU check -- except when adding
                # themselves, which is what the picker fix now allows through.
                # Narrow: only the acting Admin/GM adding their own row, not a
                # blanket exemption for any Admin/GM landing in the submitted list.
                is_self_add = user_id == updated_by and role_name in _SBU_OVERRIDE_ROLES
                if not is_self_add and sbu_by_user.get(user_id) != opportunity.sbu_id:
                    name = self.repository.get_user_display_names({user_id}).get(user_id, str(user_id))
                    raise BusinessRuleViolation(
                        f"{name} is not in this Opportunity's SBU; "
                        "split participants must belong to the same SBU as the Opportunity."
                    )

        new_splits = [
            Split(
                opportunity_id=opportunity_id,
                user_id=s.user_id,
                split_percentage=s.split_percentage,
                created_by=updated_by,
                updated_by=updated_by,
            )
            for s in data.splits
        ]
        result = self.repository.replace_splits(opportunity_id, new_splits)

        # Awareness notification for whoever's genuinely new to the split --
        # skip a self-add (no point notifying yourself) and anyone already on
        # the opportunity before this save (same new_user_ids set BR-FIN-06 just
        # validated against, so an edit to existing participants' percentages
        # alone never re-fires this).
        for user_id in new_user_ids:
            if user_id != updated_by:
                self.notification_service.notify_split_added(
                    recipient_user_id=user_id,
                    opportunity_id=opportunity_id,
                    actor_id=updated_by,
                )

        return result

    # ------------------------------------------------------------------
    # Stakeholders
    # ------------------------------------------------------------------

    def list_stakeholders(self, opportunity_id: uuid.UUID) -> list[OpportunityStakeholder]:
        return self.repository.list_opportunity_stakeholders(opportunity_id)

    def add_stakeholder(
        self,
        opportunity_id: uuid.UUID,
        data: StakeholderLinkCreate,
        *,
        created_by: uuid.UUID,
    ) -> OpportunityStakeholder:
        if not self.repository.get_for_update(opportunity_id):
            raise NotFoundError(f"Opportunity {opportunity_id} not found")
        if self.repository.get_stakeholder_link(opportunity_id, data.stakeholder_id):
            raise ConflictError(
                f"Stakeholder {data.stakeholder_id} is already linked to opportunity {opportunity_id}"
            )

        link = OpportunityStakeholder(
            opportunity_id=opportunity_id,
            stakeholder_id=data.stakeholder_id,
            influence_level=data.influence_level,
            decision_role=data.decision_role,
            notes=data.notes,
            created_by=created_by,
            updated_by=created_by,
        )
        return self.repository.add_stakeholder(link)

    def remove_stakeholder(self, opportunity_id: uuid.UUID, stakeholder_id: uuid.UUID) -> None:
        link = self.repository.get_stakeholder_link(opportunity_id, stakeholder_id)
        if not link:
            raise NotFoundError(
                f"Stakeholder {stakeholder_id} is not linked to opportunity {opportunity_id}"
            )
        self.repository.delete_stakeholder(link)

    def update_stakeholder(
        self,
        opportunity_id: uuid.UUID,
        stakeholder_id: uuid.UUID,
        data: StakeholderLinkUpdate,
        *,
        updated_by: uuid.UUID,
    ) -> OpportunityStakeholder:
        link = self.repository.get_stakeholder_link(opportunity_id, stakeholder_id)
        if not link:
            raise NotFoundError(
                f"Stakeholder {stakeholder_id} is not linked to opportunity {opportunity_id}"
            )
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(link, field, value)
        link.updated_by = updated_by
        return self.repository.update_stakeholder_link(link)

    # ------------------------------------------------------------------
    # Stakeholder -> opportunities (reverse linkage, Customer 360 bridge list)
    # ------------------------------------------------------------------

    def list_opportunities_for_stakeholder(self, stakeholder_id: uuid.UUID) -> list[Opportunity]:
        return self.repository.list_opportunities_for_stakeholder(stakeholder_id)

    def get_opportunity_counts_for_stakeholders(
        self, stakeholder_ids: list[uuid.UUID]
    ) -> dict[uuid.UUID, int]:
        return self.repository.count_opportunities_grouped_by_stakeholder_ids(stakeholder_ids)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _require_account(self, account_id: uuid.UUID) -> None:
        if not self.repository.account_exists(account_id):
            raise NotFoundError(f"Account {account_id} not found")

    def _validate_item_sbus(
        self, opportunity_sbu_id: uuid.UUID, product_ids: set[uuid.UUID]
    ) -> None:
        # BR-OP-11: a Product can only be added to an Opportunity in its own
        # SBU. Mirrors BR-FIN-06's split-participant SBU check (replace_splits,
        # above) -- same reasoning, applied to catalog items instead of split
        # participants. Unlike BR-FIN-06 there is no grandfathering concern
        # here: items are validated on every add/replace, not just "newly
        # added" ones, since (unlike splits) there's no legacy cross-SBU data
        # this would need to tolerate.
        if not product_ids:
            return
        sbu_by_product = self.repository.get_product_sbu_ids(product_ids)
        for product_id in product_ids:
            if sbu_by_product.get(product_id) != opportunity_sbu_id:
                raise BusinessRuleViolation(
                    f"Product {product_id} is not in this Opportunity's SBU; "
                    "products must belong to the same SBU as the Opportunity."
                )

    def _refuse_marketing_user(self, user_id: uuid.UUID, as_what: str) -> None:
        refuse_marketing_user(self.repository.get_user_role_name(user_id), as_what)

    def _validate_gate_override(self, owner_id: uuid.UUID, approver_id: uuid.UUID) -> None:
        # BR-OP-14: approver must satisfy one of two paths -- the owner's own
        # manager (holding Area Manager), or any General Manager as an
        # escalation path for when that manager is unavailable, with no
        # reporting-line check for the escalation path.
        approver_role_name = self.repository.get_user_role_name(approver_id)

        if approver_role_name == _GATE_OVERRIDE_ESCALATION_ROLE:
            return

        manager_id = self.repository.get_owner_manager_id(owner_id)
        if manager_id is None or approver_id != manager_id:
            raise AuthorizationError(
                "Gate override approver must be the opportunity owner's immediate manager, or a General Manager."
            )
        if approver_role_name != _GATE_OVERRIDE_MANAGER_ROLE:
            raise AuthorizationError("Gate override approver must hold the Area Manager role.")

    def _create_item(
        self,
        opportunity_id: uuid.UUID,
        data: OpportunityItemCreate,
        *,
        created_by: uuid.UUID,
    ) -> OpportunityItem:
        item = OpportunityItem(
            opportunity_id=opportunity_id,
            product_id=data.product_id,
            description=data.description,
            quantity=data.quantity,
            unit_price_lakhs=data.unit_price_lakhs,
            discount_lakhs=data.discount_lakhs,
            line_type=data.line_type,
            created_by=created_by,
            updated_by=created_by,
        )
        return self.repository.add_item(item)
