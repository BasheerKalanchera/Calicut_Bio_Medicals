import uuid
from collections.abc import Callable
from datetime import datetime
from typing import NamedTuple

from sqlalchemy import ColumnElement, and_, delete, func, or_, select, update
from sqlalchemy.orm import Session

from app.db.base import BaseRepository
from app.domains.organization.models import UserProfile, UserZone, WorkHandover
from app.domains.reference.models import ZoneClosure

# BR-PROJ-01: Projects marked AWARDED, LOST or CLOSED are completed; any other
# status is an open project for Hand Over Work.
COMPLETED_PROJECT_STATUSES = ("AWARDED", "LOST", "CLOSED")


class BlastRadius(NamedTuple):
    direct_report_count: int
    open_opportunity_count: int
    opportunity_next_action_count: int
    customer_overdue_next_action_count: int
    customer_not_yet_due_next_action_count: int
    open_project_count: int
    project_next_action_count: int
    open_marketing_lead_count: int


class _LeadRow(NamedTuple):
    id: uuid.UUID
    label: str
    sbu_id: uuid.UUID

# Mirrors opportunity_tier_visibility's OR-chain (alembic/versions/0010_rls_opportunity_children.py)
# applied to user_profile rows instead of opportunity rows. Admin/General Manager are unrestricted
# (not listed here). Every tier also always sees itself, applied unconditionally below.
UNRESTRICTED_ROLES = {"Admin", "General Manager"}
TEAM_SCOPE_BUILDERS: dict[str, Callable[[UserProfile], ColumnElement[bool]]] = {
    "SBU Manager": lambda u: UserProfile.sbu_id == u.sbu_id,
    # Closure-based, not flat set-intersection (rewritten again, migration 0019 --
    # see that migration's docstring): a candidate is in scope if their own zone
    # is a descendant (via zone_closure, which includes a self-row per zone) of
    # any zone the caller is responsible for. A single-zone caller/candidate with
    # no children behaves identically to Milestone 1's flat version -- this is a
    # strict superset, not a divergent code path. A caller or candidate with zero
    # user_zone rows never matches -- same fail-closed behavior as before.
    # manager_id branch (migration 0021, folded in from the retired Sales Manager
    # tier): deliberately one level deep, not a recursive org-chart walk -- same
    # "flat" scope the old Level 5 rule used, per
    # Opportunity-Access-Hierarchy-Technical-Design.md SS6. A safety net for
    # account-zone/reporting-line drift, not the primary mechanism.
    "Area Manager": lambda u: and_(
        UserProfile.sbu_id == u.sbu_id,
        or_(
            UserProfile.id.in_(
                select(UserZone.user_id).where(
                    UserZone.zone_id.in_(
                        select(ZoneClosure.descendant_zone_id).where(
                            ZoneClosure.ancestor_zone_id.in_(
                                select(UserZone.zone_id).where(UserZone.user_id == u.id)
                            )
                        )
                    )
                )
            ),
            UserProfile.manager_id == u.id,
        ),
    ),
}


class UserRepository(BaseRepository[UserProfile]):
    def __init__(self, db: Session):
        super().__init__(UserProfile, db)

    def list_active(
        self,
        current_user: UserProfile,
        offset: int = 0,
        limit: int = 50,
        *,
        scope: str = "scoped",
        include_inactive: bool = False,
    ) -> tuple[list[UserProfile], int]:
        # include_inactive is for User Directory's own listing only (grayed-
        # out, findable, reversible -- same "visible but deactivated" pattern
        # as Territory Map's zones). The three picker scopes below (all/sbu/
        # scoped) always call this with include_inactive=False -- you never
        # want to assign work to a deactivated person.
        stmt = select(UserProfile)
        if not include_inactive:
            stmt = stmt.where(UserProfile.is_active == True)  # noqa: E712

        # Three pickers, three different eligibility rules:
        #   "all" -- Next Action assignee (Business-Rules.md BR-ACT-06): any active
        #            user, any SBU/zone. The permanent cabio_app_assigned_reminder()
        #            RLS carve-out grants visibility *after* assignment, so
        #            eligibility isn't gated here.
        #   "sbu" -- Split participant (BR-FIN-06): same SBU as the caller, any zone.
        #            Matches the server-side rule exactly (Issue 2 SS3.1,
        #            Discussion-SplitParticipant-SBU-Scope.md) -- previously also
        #            required matching zone, which was narrower than what
        #            replace_splits actually accepts.
        #   "scoped" -- Opportunity Owner (re)assignment: caller's own tier-visibility
        #               scope (the 2026-07-28 fix), unchanged.
        if scope == "all":
            pass
        elif scope == "sbu":
            from app.domains.reference.models import Role

            not_unrestricted = UserProfile.role_id.not_in(
                select(Role.id).where(Role.role_name.in_(UNRESTRICTED_ROLES))
            )
            if current_user.role.role_name in UNRESTRICTED_ROLES:
                # Admin/GM have no real SBU membership (their sbu_id is empty on Dev;
                # see the identical note on the "scoped" branch below). Comparing
                # candidates against it would wrongly restrict the split-participant
                # picker to whichever SBU happens to be on the caller's row. Admin/GM are an
                # unrestricted overlay tier, so show every active, non-unrestricted
                # user regardless of SBU -- BR-FIN-06 itself is still enforced
                # server-side in replace_splits against the *opportunity's* sbu_id.
                # BR-FIN-06 self-carve-out (2026-09-14): an Admin/GM caller must
                # still be able to pick *themselves* -- excluded by not_unrestricted
                # like every other Admin/GM row, so OR their own row back in. Narrow
                # on purpose: this doesn't let a caller add some *other* Admin/GM,
                # only themselves, mirroring the self_row carve-out normal callers
                # already get below.
                self_row = UserProfile.id == current_user.id
                stmt = stmt.where(or_(not_unrestricted, self_row))
            else:
                self_row = UserProfile.id == current_user.id
                same_sbu = UserProfile.sbu_id == current_user.sbu_id
                stmt = stmt.where(and_(not_unrestricted, or_(same_sbu, self_row)))
        elif current_user.role.role_name not in UNRESTRICTED_ROLES:
            from app.domains.reference.models import Role

            self_row = UserProfile.id == current_user.id
            scope_builder = TEAM_SCOPE_BUILDERS.get(current_user.role.role_name)
            visible = or_(scope_builder(current_user), self_row) if scope_builder else self_row

            # Admin/General Manager are an unrestricted overlay tier, not members of any
            # operational SBU/zone/team (their sbu_id is empty on Dev), so they must never
            # surface as a match under another tier's scoped branch just because a stored
            # value happens to coincide (e.g. an SBU Manager whose SBU matches an Admin's).
            not_unrestricted = UserProfile.role_id.not_in(
                select(Role.id).where(Role.role_name.in_(UNRESTRICTED_ROLES))
            )
            stmt = stmt.where(and_(not_unrestricted, visible))

        total = self.db.scalar(
            select(func.count()).select_from(stmt.subquery())
        )
        results = list(
            self.db.scalars(stmt.offset(offset).limit(limit)).all()
        )
        return results, total or 0

    def blast_radius(self, user_id: uuid.UUID, end_of_today: datetime) -> "BlastRadius":
        """What deactivating (or handing over) this person touches -- backs the
        Deactivate confirmation, same spirit as ZoneRepository.blast_radius.
        "Open" Opportunity mirrors the terminal/non-terminal distinction used
        elsewhere (OpportunityStatus.is_terminal); "open" project is any status
        outside BR-PROJ-01's completed set; an open marketing lead is NEW.
        A next action is "overdue" when due on or before the end of today,
        the same cutoff the Overdue report uses."""
        direct_report_count = self.db.scalar(
            select(func.count()).where(UserProfile.manager_id == user_id)
        ) or 0
        return BlastRadius(
            direct_report_count=direct_report_count,
            open_opportunity_count=len(self.list_open_opportunities(user_id)),
            # Next actions on any open Opportunity or project, whoever owns it.
            opportunity_next_action_count=self._count_reminders(user_id, level="opportunity"),
            customer_overdue_next_action_count=self._count_reminders(
                user_id, level="customer", due_on_or_before=end_of_today
            ),
            customer_not_yet_due_next_action_count=self._count_reminders(
                user_id, level="customer", due_after=end_of_today
            ),
            open_project_count=len(self.list_open_projects(user_id)),
            project_next_action_count=self._count_reminders(user_id, level="project"),
            open_marketing_lead_count=len(self.list_open_marketing_leads(user_id)),
        )

    # ---- Hand Over Work (docs/Hand-Over-Work-Implementation-Plan.md) ----

    def list_open_opportunities(self, user_id: uuid.UUID):
        """Rows of (id, name, sbu_id) for the person's open Opportunities."""
        from app.domains.opportunity.models import Opportunity
        from app.domains.reference.models import OpportunityStatus

        stmt = (
            select(Opportunity.id, Opportunity.name, Opportunity.sbu_id)
            .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
            .where(Opportunity.owner_id == user_id, OpportunityStatus.is_terminal == False)  # noqa: E712
            .order_by(Opportunity.name)
        )
        return list(self.db.execute(stmt).all())

    def list_open_projects(self, user_id: uuid.UUID):
        """Rows of (id, name) for the person's open projects (BR-PROJ-01:
        AWARDED, LOST and CLOSED are completed)."""
        from app.domains.project.models import Project
        from app.domains.reference.models import ProjectStatus

        stmt = (
            select(Project.id, Project.name)
            .join(ProjectStatus, Project.status_id == ProjectStatus.id)
            .where(Project.owner_id == user_id, ProjectStatus.status_code.not_in(COMPLETED_PROJECT_STATUSES))
            .order_by(Project.name)
        )
        return list(self.db.execute(stmt).all())

    def list_open_marketing_leads(self, user_id: uuid.UUID):
        """Rows of (id, label, sbu_id) for leads assigned to the person that
        are still NEW. The label is the hospital name, else the event name."""
        from app.domains.account.models import Account
        from app.domains.marketing_lead.models import MarketingLead

        stmt = (
            select(MarketingLead.id, Account.name, MarketingLead.event_name, MarketingLead.sbu_id)
            .outerjoin(Account, MarketingLead.account_id == Account.id)
            .where(MarketingLead.assigned_to_user_id == user_id, MarketingLead.status == "NEW")
        )
        rows = self.db.execute(stmt).all()
        return [
            _LeadRow(id=row.id, label=row.name or row.event_name or "Marketing lead", sbu_id=row.sbu_id)
            for row in rows
        ]

    def _reminder_base(self, user_id: uuid.UUID, *columns):
        from app.domains.activity.models import Activity, Reminder

        return (
            select(*columns)
            .select_from(Reminder)
            .join(Activity, Reminder.activity_id == Activity.id)
            .where(Reminder.assigned_to_user_id == user_id, Reminder.is_completed == False)  # noqa: E712
        )

    @staticmethod
    def _join_open_target(stmt, level: str):
        """Join the Opportunity or project a next action sits on and keep only
        those that are still open, whoever owns them (plan D3, revised 3 Dec:
        the person's next actions on someone else's open Opportunity are theirs
        to follow up and move too)."""
        from app.domains.activity.models import Activity
        from app.domains.opportunity.models import Opportunity
        from app.domains.project.models import Project
        from app.domains.reference.models import OpportunityStatus, ProjectStatus

        if level == "opportunity":
            return (
                stmt.join(Opportunity, Activity.opportunity_id == Opportunity.id)
                .join(OpportunityStatus, Opportunity.status_id == OpportunityStatus.id)
                .where(OpportunityStatus.is_terminal == False)  # noqa: E712
            )
        return (
            stmt.join(Project, Activity.project_id == Project.id)
            .join(ProjectStatus, Project.status_id == ProjectStatus.id)
            .where(Activity.opportunity_id.is_(None), ProjectStatus.status_code.not_in(COMPLETED_PROJECT_STATUSES))
        )

    def _count_reminders(
        self,
        user_id: uuid.UUID,
        *,
        level: str,
        due_on_or_before: datetime | None = None,
        due_after: datetime | None = None,
    ) -> int:
        from app.domains.activity.models import Reminder

        stmt = self._reminder_base(user_id, func.count(Reminder.id))
        stmt = self._filter_level(stmt, level, due_on_or_before, due_after)
        return self.db.scalar(stmt) or 0

    @staticmethod
    def _filter_level(stmt, level, due_on_or_before, due_after):
        from app.domains.activity.models import Activity, Reminder

        if level == "customer":
            stmt = stmt.where(Activity.opportunity_id.is_(None), Activity.project_id.is_(None))
        else:
            stmt = UserRepository._join_open_target(stmt, level)
        if due_on_or_before is not None:
            stmt = stmt.where(Reminder.due_date <= due_on_or_before)
        if due_after is not None:
            stmt = stmt.where(Reminder.due_date > due_after)
        return stmt

    def list_open_reminders(
        self,
        user_id: uuid.UUID,
        *,
        level: str,
        due_on_or_before: datetime | None = None,
        due_after: datetime | None = None,
    ):
        """Rows of (id, reminder_text, due_date, target_id, target_name) for the
        person's open next actions at one level. Level comes from the creating
        Activity, as in ActivityRepository.has_open_for_user_on_*: Opportunity
        if it has one; else project if it has one; else the hospital. At the
        Opportunity and project levels only those on an open Opportunity or
        project count, whoever owns it."""
        from app.domains.account.models import Account
        from app.domains.activity.models import Activity, Reminder
        from app.domains.opportunity.models import Opportunity
        from app.domains.project.models import Project

        if level == "opportunity":
            target_id, target_name = Opportunity.id, Opportunity.name
        elif level == "project":
            target_id, target_name = Project.id, Project.name
        else:
            target_id, target_name = Account.id, Account.name
        stmt = self._reminder_base(
            user_id, Reminder.id, Reminder.reminder_text, Reminder.due_date, target_id.label("target_id"),
            target_name.label("target_name"),
        )
        if level == "customer":
            stmt = stmt.join(Account, Activity.account_id == Account.id)
        stmt = self._filter_level(stmt, level, due_on_or_before, due_after)
        return list(self.db.execute(stmt.order_by(Reminder.due_date)).all())

    def list_others_opportunities_with_next_actions(self, user_id: uuid.UUID):
        """Rows of (id, name, sbu_id) for open Opportunities owned by someone
        else where the person holds an open next action -- they move with the
        person's next actions, so the SBU rule has to look at them too."""
        from app.domains.opportunity.models import Opportunity

        stmt = self._reminder_base(user_id, Opportunity.id, Opportunity.name, Opportunity.sbu_id)
        stmt = self._join_open_target(stmt, "opportunity").where(Opportunity.owner_id != user_id)
        return list(self.db.execute(stmt.distinct().order_by(Opportunity.name)).all())

    def open_reminder_places(self, user_id: uuid.UUID) -> set[tuple[str, uuid.UUID]]:
        """(level, target id) for every place the person already has an open
        next action -- used to list clashes after a hand-over (plan D6)."""
        from app.domains.activity.models import Activity

        stmt = self._reminder_base(user_id, Activity.opportunity_id, Activity.project_id, Activity.account_id)
        places: set[tuple[str, uuid.UUID]] = set()
        for opportunity_id, project_id, account_id in self.db.execute(stmt).all():
            if opportunity_id is not None:
                places.add(("opportunity", opportunity_id))
            elif project_id is not None:
                places.add(("project", project_id))
            elif account_id is not None:
                places.add(("customer", account_id))
        return places

    def move_opportunities(self, ids: list[uuid.UUID], to_user_id: uuid.UUID, actor_id: uuid.UUID) -> None:
        from app.domains.opportunity.models import Opportunity

        self.db.execute(
            update(Opportunity)
            .where(Opportunity.id.in_(ids))
            .values(owner_id=to_user_id, updated_by=actor_id, updated_at=func.now())
        )

    def move_projects(self, ids: list[uuid.UUID], to_user_id: uuid.UUID, actor_id: uuid.UUID) -> None:
        from app.domains.project.models import Project

        self.db.execute(
            update(Project)
            .where(Project.id.in_(ids))
            .values(owner_id=to_user_id, updated_by=actor_id, updated_at=func.now())
        )

    def move_marketing_leads(self, ids: list[uuid.UUID], to_user_id: uuid.UUID) -> None:
        from app.domains.marketing_lead.models import MarketingLead

        # first_viewed_at reset: the new assignee hasn't seen it yet (same as a
        # single reassignment in MarketingLeadService).
        self.db.execute(
            update(MarketingLead)
            .where(MarketingLead.id.in_(ids))
            .values(assigned_to_user_id=to_user_id, first_viewed_at=None)
        )

    def move_reminders(self, ids: list[uuid.UUID], to_user_id: uuid.UUID, actor_id: uuid.UUID) -> None:
        from app.domains.activity.models import Reminder

        self.db.execute(
            update(Reminder)
            .where(Reminder.id.in_(ids))
            .values(assigned_to_user_id=to_user_id, updated_by=actor_id, updated_at=func.now())
        )

    def add_work_handover(self, record: WorkHandover) -> WorkHandover:
        self.db.add(record)
        self.db.flush()
        return record

    def list_received_handovers(self, user_id: uuid.UUID, *, limit: int = 50):
        """Rows of (WorkHandover, giver's display name), newest first -- the
        receiver's "what was handed to you" list (plan D14)."""
        stmt = (
            select(WorkHandover, UserProfile.display_name)
            .join(UserProfile, WorkHandover.from_user_id == UserProfile.id)
            .where(WorkHandover.to_user_id == user_id)
            .order_by(WorkHandover.done_at.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).all())

    def sbu_exists(self, sbu_id: uuid.UUID) -> bool:
        from app.domains.reference.models import SBU

        return self.db.get(SBU, sbu_id) is not None

    def role_exists(self, role_id: uuid.UUID) -> bool:
        from app.domains.reference.models import Role

        return self.db.get(Role, role_id) is not None

    def get_role_name(self, role_id: uuid.UUID) -> str | None:
        from app.domains.reference.models import Role

        role = self.db.get(Role, role_id)
        return role.role_name if role else None

    def zone_exists(self, zone_id: uuid.UUID) -> bool:
        from app.domains.reference.models import Zone

        return self.db.get(Zone, zone_id) is not None

    def replace_zones(self, user: UserProfile, zone_ids: list[uuid.UUID]) -> list[UserZone]:
        # Diffed against the saved rows: only zones added or dropped are
        # written, so the audit log shows just those and not a fake
        # remove/re-add of every unchanged zone (Audit Trail Redesign step 2).
        existing = set(
            self.db.scalars(select(UserZone.zone_id).where(UserZone.user_id == user.id)).all()
        )
        wanted = set(zone_ids)
        dropped = existing - wanted
        if dropped:
            self.db.execute(
                delete(UserZone).where(UserZone.user_id == user.id, UserZone.zone_id.in_(dropped))
            )
        for zone_id in zone_ids:
            if zone_id not in existing:
                self.db.add(UserZone(user_id=user.id, zone_id=zone_id))
                existing.add(zone_id)
        self.db.flush()
        # A raw Core-style delete+insert doesn't retroactively refresh an
        # already-loaded (selectin) user.zones collection -- expire it so the
        # next access re-queries instead of returning stale data. Deliberately
        # not a direct `user.zones = [...]` reassignment: with a composite PK
        # on user_zone, the ORM's bulk-collection-diff logic would try to null
        # out the FK on "removed" members instead of just leaving the rows
        # already deleted above alone.
        self.db.expire(user, ["zones"])
        return list(
            self.db.scalars(select(UserZone).where(UserZone.user_id == user.id)).all()
        )
