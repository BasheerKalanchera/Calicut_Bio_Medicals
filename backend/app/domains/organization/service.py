import uuid
from datetime import datetime

from app.core.exceptions import (
    AuthorizationError,
    BusinessRuleViolation,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.core.periods import IST
from app.core.user_rules import MARKETING_USER_ROLE, refuse_marketing_user
from app.domains.notification.service import NotificationService
from app.domains.organization.models import UserProfile, WorkHandover
from app.domains.organization.repository import BlastRadius, UserRepository
from app.domains.organization.schemas import (
    HandoverClash,
    HandoverItems,
    HandoverRecord,
    HandoverRequest,
    HandoverResult,
    UserCreate,
    UserUpdate,
)

_USER_WRITE_ROLES = {"General Manager", "Admin"}
# Roles that may have no SBU. Admin/GM are the overlay tier; a Marketing User
# picks the SBU per lead (MarketingLeadCreateModal), so an own SBU would only
# hide the other SBU's leads. Separate from _USER_WRITE_ROLES on purpose --
# that set decides who may add/edit users, which Marketing User must not.
_SBU_OPTIONAL_ROLES = _USER_WRITE_ROLES | {"Marketing User"}


def _end_of_today() -> datetime:
    """Same cutoff the Overdue report uses: a next action due on or before the
    end of today (IST) counts as overdue."""
    return datetime.now(IST).replace(hour=23, minute=59, second=59, microsecond=999999)


def _refuse_other_sbu(giver: UserProfile, receiver: UserProfile, work_sbu_ids: list[uuid.UUID]) -> None:
    # Hand Over Work D18: short wording, no Opportunity names or counts.
    if any(sbu_id != receiver.sbu_id for sbu_id in work_sbu_ids):
        raise BusinessRuleViolation(
            f"{receiver.display_name} is in a different SBU from {giver.display_name}'s work, "
            "so nothing was handed over."
        )


def _find_clashes(actions: list[dict], receiver_places: set[tuple[str, uuid.UUID]]) -> list[HandoverClash]:
    seen: set[tuple[str, uuid.UUID]] = set()
    clashes: list[HandoverClash] = []
    for action in actions:
        place = (action["level"], action["target_id"])
        if place in receiver_places and place not in seen:
            seen.add(place)
            clashes.append(
                HandoverClash(level=action["level"], target_id=action["target_id"], target_name=action["target_name"])
            )
    return clashes


class UserService:
    def __init__(self, repository: UserRepository, notification_service: NotificationService | None = None):
        self.repository = repository
        self.notification_service = notification_service

    def list_active_users(
        self,
        current_user: UserProfile,
        offset: int = 0,
        limit: int = 50,
        *,
        scope: str = "scoped",
        include_inactive: bool = False,
    ) -> tuple[list[UserProfile], int]:
        return self.repository.list_active(
            current_user, offset=offset, limit=limit, scope=scope, include_inactive=include_inactive
        )

    def create_user(self, data: UserCreate, *, role_name: str) -> UserProfile:
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can add users")
        if self.repository.get_by_id(data.id):
            raise ConflictError(f"User {data.id} already exists")
        new_user_role_name = self.repository.get_role_name(data.role_id)
        if new_user_role_name is None:
            raise NotFoundError(f"Role {data.role_id} not found")
        # BR-OP-12's mirror for user creation: Admin/GM/Marketing User have no
        # meaningful "own" SBU, so they may be created with sbu_id omitted
        # entirely -- every other role still requires one, same as always.
        if new_user_role_name in _SBU_OPTIONAL_ROLES:
            if data.sbu_id is not None and not self.repository.sbu_exists(data.sbu_id):
                raise NotFoundError(f"SBU {data.sbu_id} not found")
        else:
            if data.sbu_id is None:
                raise BusinessRuleViolation("SBU is required for this role")
            if not self.repository.sbu_exists(data.sbu_id):
                raise NotFoundError(f"SBU {data.sbu_id} not found")
        if data.zone_id is not None and not self.repository.zone_exists(data.zone_id):
            raise NotFoundError(f"Zone {data.zone_id} not found")
        for zone_id in data.zone_ids:
            if not self.repository.zone_exists(zone_id):
                raise NotFoundError(f"Zone {zone_id} not found")
        # Design doc SS3 invariant: the primary zone_id must always be a member of
        # zone_ids -- never a silently-orphaned pointer to a zone the user isn't
        # otherwise assigned to.
        if data.zone_id is not None and data.zone_id not in data.zone_ids:
            raise ValidationError("Primary zone_id must be included in zone_ids")
        if data.manager_id is not None:
            manager = self.repository.get_by_id(data.manager_id)
            if not manager:
                raise NotFoundError(f"Manager {data.manager_id} not found")
            # Admin/GM (_USER_WRITE_ROLES) are an SBU-agnostic overlay tier --
            # sbu_id is genuinely None for them, not a real membership. The
            # same-SBU invariant only makes sense when both sides actually
            # belong to an SBU, so it's skipped if either the manager or the
            # user being created is Admin/GM. A Marketing User is exempt only
            # while they actually have no SBU -- one with an SBU still needs a
            # same-SBU manager (BR-ORG-01).
            if (
                manager.role.role_name not in _USER_WRITE_ROLES
                and new_user_role_name not in _USER_WRITE_ROLES
                and data.sbu_id is not None
                and manager.sbu_id != data.sbu_id
            ):
                raise ValidationError("Manager must belong to the same SBU as the user")
        user = UserProfile(
            id=data.id,
            display_name=data.display_name,
            sbu_id=data.sbu_id,
            role_id=data.role_id,
            zone_id=data.zone_id,
            manager_id=data.manager_id,
        )
        user = self.repository.create(user)
        self.repository.replace_zones(user, data.zone_ids)
        return user

    def update_user(self, user_id: uuid.UUID, data: UserUpdate, *, role_name: str) -> UserProfile:
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can edit users")
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found")
        # Effective post-update role and SBU (PATCH semantics). "sbu_id" in
        # model_fields_set, not `is not None`: an explicit null clears the SBU
        # (the User Directory sends one when the role needs no SBU), an
        # omitted key leaves it unchanged.
        if data.role_id is not None:
            effective_role_name = self.repository.get_role_name(data.role_id)
            if effective_role_name is None:
                raise NotFoundError(f"Role {data.role_id} not found")
        else:
            effective_role_name = user.role.role_name
        effective_sbu_id = data.sbu_id if "sbu_id" in data.model_fields_set else user.sbu_id
        # Same rule as create_user -- without it an explicit null could strip
        # the SBU from a role that needs one.
        if effective_sbu_id is None and effective_role_name not in _SBU_OPTIONAL_ROLES:
            raise BusinessRuleViolation("SBU is required for this role")
        if data.manager_id is not None:
            if data.manager_id == user_id:
                raise ValidationError("A user cannot be their own manager")
            manager = self.repository.get_by_id(data.manager_id)
            if not manager:
                raise NotFoundError(f"Manager {data.manager_id} not found")
            # Compared against effective_sbu_id (above) -- this same update may
            # also change sbu_id. Admin/GM managers, and users left with no
            # SBU, are exempt -- see the matching comment in create_user.
            if (
                manager.role.role_name not in _USER_WRITE_ROLES
                and effective_sbu_id is not None
                and manager.sbu_id != effective_sbu_id
            ):
                raise ValidationError("Manager must belong to the same SBU as the user")
        if data.sbu_id is not None and not self.repository.sbu_exists(data.sbu_id):
            raise NotFoundError(f"SBU {data.sbu_id} not found")
        if data.zone_id is not None and not self.repository.zone_exists(data.zone_id):
            raise NotFoundError(f"Zone {data.zone_id} not found")
        if data.zone_ids is not None:
            for zone_id in data.zone_ids:
                if not self.repository.zone_exists(zone_id):
                    raise NotFoundError(f"Zone {zone_id} not found")
        # Same SS3 invariant as create_user, checked against the effective
        # post-update state -- either field may be omitted from this PATCH.
        # "zone_id" in model_fields_set (not `is not None`) distinguishes an
        # explicit null (clear it) from an omitted key (leave unchanged) --
        # both parse to the same Python None on the field itself.
        effective_zone_id = data.zone_id if "zone_id" in data.model_fields_set else user.zone_id
        effective_zone_ids = (
            data.zone_ids if data.zone_ids is not None else [uz.zone_id for uz in user.zones]
        )
        if effective_zone_id is not None and effective_zone_id not in effective_zone_ids:
            raise ValidationError("Primary zone_id must be included in zone_ids")
        for field, value in data.model_dump(exclude_unset=True, exclude={"zone_ids"}).items():
            setattr(user, field, value)
        user = self.repository.update(user)
        if data.zone_ids is not None:
            self.repository.replace_zones(user, data.zone_ids)
        return user

    def user_blast_radius(self, user_id: uuid.UUID, *, role_name: str) -> BlastRadius:
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can manage users")
        if not self.repository.get_by_id(user_id):
            raise NotFoundError(f"User {user_id} not found")
        return self.repository.blast_radius(user_id, _end_of_today())

    def hand_over_work(
        self,
        from_user_id: uuid.UUID,
        data: HandoverRequest,
        *,
        actor_id: uuid.UUID,
        role_name: str,
    ) -> HandoverResult:
        """Hand Over Work plan D1-D11, D16. All or nothing: any refusal raises
        before the first write, and the request's transaction rolls back if a
        later step fails (get_db)."""
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can hand over work")
        if from_user_id == data.to_user_id:
            raise BusinessRuleViolation("Choose someone other than the person handing over.")
        giver = self.repository.get_by_id(from_user_id)
        if not giver:
            raise NotFoundError(f"User {from_user_id} not found")
        receiver = self.repository.get_by_id(data.to_user_id)
        if not receiver:
            raise NotFoundError(f"User {data.to_user_id} not found")
        if giver.role.role_name == MARKETING_USER_ROLE:
            raise BusinessRuleViolation("A Marketing User owns no work to hand over.")
        refuse_marketing_user(receiver.role.role_name, "the receiver of handed-over work")
        if receiver.is_active is False:
            raise BusinessRuleViolation(f"{receiver.display_name} is not an active user.")

        end_of_today = _end_of_today()
        opportunities = self.repository.list_open_opportunities(from_user_id) if data.include_opportunities else []
        projects = self.repository.list_open_projects(from_user_id) if data.include_projects else []
        leads = self.repository.list_open_marketing_leads(from_user_id) if data.include_marketing_leads else []

        # Opportunities the person doesn't own but holds an open next action on:
        # those next actions move with them (D3, revised 3 Dec), so the SBU rule
        # must cover those Opportunities too.
        others_opportunities = (
            self.repository.list_others_opportunities_with_next_actions(from_user_id)
            if data.include_opportunities
            else []
        )

        # D5: a receiver with an SBU takes only work in that SBU, checked per
        # Opportunity (and per marketing lead, which carries an SBU too). A
        # General Manager or Admin receiver is exempt. Projects have no SBU.
        if receiver.sbu_id is not None and receiver.role.role_name not in _USER_WRITE_ROLES:
            # D19: a giver with an SBU handing to a receiver in another SBU is
            # refused whatever is ticked -- projects and customer-level next
            # actions carry no SBU, so the per-item check below cannot see them.
            # A giver with no SBU (General Manager or Admin) has nothing to
            # compare, so only the per-item check applies.
            if giver.sbu_id is not None and giver.sbu_id != receiver.sbu_id:
                _refuse_other_sbu(giver, receiver, [giver.sbu_id])
            _refuse_other_sbu(
                giver,
                receiver,
                [o.sbu_id for o in [*opportunities, *others_opportunities]] + [lead.sbu_id for lead in leads],
            )

        opportunity_ids = [o.id for o in opportunities]
        project_ids = [p.id for p in projects]
        # Next actions on any open Opportunity or project move with that choice,
        # whoever owns it (D3, revised 3 Dec); the customer-level ones are
        # chosen by group (D4).
        actions = []
        if data.include_opportunities:
            actions += self._next_action_items(from_user_id, "opportunity")
        if data.include_projects:
            actions += self._next_action_items(from_user_id, "project")
        choice = data.customer_next_actions
        if choice != "none":
            actions += self._next_action_items(
                from_user_id,
                "customer",
                due_on_or_before=end_of_today if choice == "overdue" else None,
                due_after=end_of_today if choice == "not_yet_due" else None,
            )

        if not (opportunities or projects or leads or actions):
            raise BusinessRuleViolation("There is nothing to hand over with these choices.")

        # D6: places where the receiver already holds an open next action --
        # found before the move, listed after it.
        receiver_places = self.repository.open_reminder_places(data.to_user_id)
        clashes = _find_clashes(actions, receiver_places)

        if opportunity_ids:
            self.repository.move_opportunities(opportunity_ids, data.to_user_id, actor_id)
        if project_ids:
            self.repository.move_projects(project_ids, data.to_user_id, actor_id)
        if leads:
            self.repository.move_marketing_leads([lead.id for lead in leads], data.to_user_id)
            # The giver's unread "lead assigned" bell items now point at leads
            # that are no longer theirs; clear them, as a single reassignment
            # does (MarketingLeadService).
            if self.notification_service is not None:
                for lead in leads:
                    self.notification_service.mark_read_for_entity(from_user_id, "marketing_lead", lead.id)
        if actions:
            self.repository.move_reminders([a["id"] for a in actions], data.to_user_id, actor_id)

        items = {
            "opportunities": [{"id": str(o.id), "label": o.name} for o in opportunities],
            "projects": [{"id": str(p.id), "label": p.name} for p in projects],
            "marketing_leads": [{"id": str(lead.id), "label": lead.label} for lead in leads],
            "next_actions": [
                {
                    "id": str(a["id"]),
                    "level": a["level"],
                    "target_name": a["target_name"],
                    "reminder_text": a["reminder_text"],
                    "due_date": a["due_date"].isoformat(),
                }
                for a in actions
            ],
        }
        record = self.repository.add_work_handover(
            WorkHandover(
                from_user_id=from_user_id,
                to_user_id=data.to_user_id,
                done_by=actor_id,
                opportunity_count=len(opportunities),
                project_count=len(projects),
                marketing_lead_count=len(leads),
                next_action_count=len(actions),
                items=items,
            )
        )

        if self.notification_service is not None and data.to_user_id != actor_id:
            self.notification_service.notify_work_handed_over(
                recipient_user_id=data.to_user_id, from_user_id=from_user_id, actor_id=actor_id
            )

        return HandoverResult(
            id=record.id,
            from_user_id=from_user_id,
            to_user_id=data.to_user_id,
            opportunity_count=len(opportunities),
            project_count=len(projects),
            marketing_lead_count=len(leads),
            next_action_count=len(actions),
            clashes=clashes,
        )

    def _next_action_items(
        self,
        user_id: uuid.UUID,
        level: str,
        *,
        due_on_or_before: datetime | None = None,
        due_after: datetime | None = None,
    ) -> list[dict]:
        rows = self.repository.list_open_reminders(
            user_id, level=level, due_on_or_before=due_on_or_before, due_after=due_after
        )
        return [
            {
                "id": r.id,
                "level": level,
                "target_id": r.target_id,
                "target_name": r.target_name,
                "reminder_text": r.reminder_text,
                "due_date": r.due_date,
            }
            for r in rows
        ]

    def list_received_handovers(self, user_id: uuid.UUID) -> list[HandoverRecord]:
        """The receiver's own list (plan D14); filtered to the caller here as
        well as by the table's read policy."""
        return [
            HandoverRecord(
                id=record.id,
                from_user_id=record.from_user_id,
                from_user_name=from_name,
                to_user_id=record.to_user_id,
                done_by=record.done_by,
                done_at=record.done_at,
                opportunity_count=record.opportunity_count,
                project_count=record.project_count,
                marketing_lead_count=record.marketing_lead_count,
                next_action_count=record.next_action_count,
                items=HandoverItems.model_validate(record.items),
            )
            for record, from_name in self.repository.list_received_handovers(user_id)
        ]

    def deactivate_user(self, user_id: uuid.UUID, *, role_name: str) -> UserProfile:
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can deactivate users")
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found")
        # Deliberate: does NOT delete the row, does NOT touch manager_id
        # references from their reports, owner_id on their opportunities, or
        # created_by on their activities -- grandfathered exactly like
        # Zone.deactivate_zone. Only blocks new logins going forward
        # (api/dependencies.py's get_current_user already rejects
        # is_active=False) and drops out of the three assignment pickers
        # (UserRepository.list_active's default include_inactive=False).
        user.is_active = False
        return self.repository.update(user)

    def reactivate_user(self, user_id: uuid.UUID, *, role_name: str) -> UserProfile:
        if role_name not in _USER_WRITE_ROLES:
            raise AuthorizationError("Only General Manager and Admin roles can reactivate users")
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User {user_id} not found")
        user.is_active = True
        return self.repository.update(user)
