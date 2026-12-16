import uuid

from app.domains.notification.models import Notification
from app.domains.notification.repository import NotificationRepository, NotificationRow


class NotificationService:
    def __init__(self, repository: NotificationRepository):
        self.repository = repository

    def list_for_user(self, user_id: uuid.UUID, *, limit: int = 20) -> list[NotificationRow]:
        return self.repository.list_for_user(user_id, limit=limit)

    def list_urgent_unread(self, user_id: uuid.UUID) -> list[NotificationRow]:
        return self.repository.list_urgent_unread(user_id)

    def count_unread(self, user_id: uuid.UUID) -> tuple[int, int]:
        return self.repository.count_unread(user_id)

    def mark_read_for_entity(self, user_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID) -> None:
        self.repository.mark_read_for_entity(user_id, entity_type, entity_id)

    def mark_read_for_type(self, user_id: uuid.UUID, entity_type: str) -> None:
        self.repository.mark_read_for_type(user_id, entity_type)

    def notify_opportunity_assigned(
        self,
        *,
        recipient_user_id: uuid.UUID,
        opportunity_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Always False as of the Lead Management change (docs/Lead-
        # Management-Implementation-Plan.md): an IndiaMART inquiry now
        # arrives as a `lead` first, reviewed by a rep before it ever
        # becomes an Opportunity assignment -- IndiaMART's own 4-hour SLA
        # is met by the Marketing User directly on IndiaMART's platform,
        # before anything reaches this notification at all. Matches
        # notify_gate_override_named's own hardcoded False just below, same
        # reasoning: nothing should wait on this.
        #
        # is_urgent is a point-in-time value frozen on the row at creation
        # (Notification model's own comment) -- this hardcoded False only
        # stops *new* rows from being flagged urgent. It does not retroactively
        # touch existing rows: a pre-2026-09-02 row created back when this
        # computed is_urgent from URGENT_LEAD_SOURCE_NAMES can still be
        # sitting unread and will still pop UrgentNotificationDialog until
        # its read_at is set (confirmed live 2026-09-03, see docs/Progress-
        # Archive-2026-09.md).
        #
        # The urgent-notification machinery itself (this is_urgent column,
        # NotificationRepository.list_urgent_unread/count_unread's urgent
        # split, GET /notifications/urgent-unread, and the frontend's
        # UrgentNotificationDialog.tsx) is deliberately NOT being removed --
        # kept in place on purpose for a future urgent-notification need.
        # To light it back up for some other case, pass is_urgent=True from
        # a notify_* method here for whatever condition warrants it; no new
        # infrastructure required. See docs/Backlog.md, "Urgent-notification
        # infrastructure retained for future reuse."
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="OPPORTUNITY_ASSIGNED",
            entity_type="opportunity",
            entity_id=opportunity_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_gate_override_named(
        self,
        *,
        recipient_user_id: uuid.UUID,
        opportunity_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # BR-OP-14: awareness only, never urgent -- the deal is already
        # fast-tracked by the time this fires, nothing waits on the named
        # approver acting on it, so this must never trigger
        # UrgentNotificationDialog (that's gated on is_urgent server-side).
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="GATE_OVERRIDE_NAMED",
            entity_type="opportunity",
            entity_id=opportunity_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_split_added(
        self,
        *,
        recipient_user_id: uuid.UUID,
        opportunity_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Awareness only, same posture as notify_gate_override_named -- a split
        # is already in effect by the time this fires, nothing waits on the
        # recipient acting on it. Caller (OpportunityService.replace_splits)
        # is responsible for only calling this for genuinely new participants,
        # not on every re-save, and for skipping it when someone adds
        # themselves (no point notifying yourself).
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="SPLIT_ADDED",
            entity_type="opportunity",
            entity_id=opportunity_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_manager_note_added(
        self,
        *,
        recipient_user_id: uuid.UUID,
        activity_id: uuid.UUID,
        actor_id: uuid.UUID,
        is_urgent: bool,
    ) -> Notification:
        # Unlike every notify_* method above, is_urgent is a real
        # caller-supplied choice, not hardcoded False -- the manager
        # ticks "Urgent" when logging the note (2026-09-08, docs/Manager-
        # Note-Notification-Implementation-Plan.md). Ticked pops
        # UrgentNotificationDialog same as any other urgent row; unticked
        # is bell-only, same as every other type here.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="MANAGER_NOTE_ADDED",
            entity_type="activity",
            entity_id=activity_id,
            created_by=actor_id,
            is_urgent=is_urgent,
        )
        return self.repository.create(notification)

    def notify_activity_comment_added(
        self,
        *,
        recipient_user_id: uuid.UUID,
        activity_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Docs/Activity-Comment-Implementation-Plan.md's Decision 4 (revised
        # 2026-09-09): unlike every other notify_* method here, a single
        # comment can fan out to more than one recipient -- the caller
        # (ActivityCommentService.create_comment) works out who's in the
        # thread and calls this once per recipient, same single-recipient
        # shape as every other type. Always non-urgent -- this feature has
        # no urgent variant, unlike Manager Note.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="ACTIVITY_COMMENT_ADDED",
            entity_type="activity",
            entity_id=activity_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_marketing_lead_assigned(
        self,
        *,
        recipient_user_id: uuid.UUID,
        marketing_lead_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Non-urgent, same reasoning as notify_opportunity_assigned above --
        # the IndiaMART 4-hour SLA is the Marketing User's responsibility on
        # IndiaMART's own platform, not the assigned rep's.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="MARKETING_LEAD_ASSIGNED",
            entity_type="marketing_lead",
            entity_id=marketing_lead_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_work_handed_over(
        self,
        *,
        recipient_user_id: uuid.UUID,
        from_user_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Hand Over Work plan D7: one notification for the whole hand-over, not
        # one per Opportunity. entity_id is the giver; the receiver's list
        # (plan D14) is read from the hand-overs table. Non-urgent.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="WORK_HANDED_OVER",
            entity_type="user_profile",
            entity_id=from_user_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_plan_submitted(
        self,
        *,
        recipient_user_id: uuid.UUID,
        target_plan_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Annual Target Planning D18: the owner's manager hears who submitted
        # (or revised) a plan -- nothing else; the change note stays on the
        # plan screen (Basheer, 2026-10-25). Bell only, never urgent (D20).
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="TARGET_PLAN_SUBMITTED",
            entity_type="target_plan",
            entity_id=target_plan_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_plan_decided(
        self,
        *,
        recipient_user_id: uuid.UUID,
        target_plan_id: uuid.UUID,
        actor_id: uuid.UUID,
        approved: bool,
    ) -> Notification:
        # D19: the owner hears their plan was approved or rejected; the
        # manager's note stays on the plan screen.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="TARGET_PLAN_APPROVED" if approved else "TARGET_PLAN_REJECTED",
            entity_type="target_plan",
            entity_id=target_plan_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_person_target(
        self,
        *,
        recipient_user_id: uuid.UUID,
        target_id: uuid.UUID,
        actor_id: uuid.UUID,
        change: str,
    ) -> Notification:
        # Brand Targets per Person D28: the person hears their target was
        # set, changed or removed -- no amount, bell only. change is "set",
        # "changed" or "removed". For "removed" the target row is gone, so the
        # bell's quarter look-up finds nothing and the click opens the
        # current quarter.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type=f"PERSON_TARGET_{change.upper()}",
            entity_type="person_quarter_target",
            entity_id=target_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)

    def notify_marketing_lead_comment_added(
        self,
        *,
        recipient_user_id: uuid.UUID,
        marketing_lead_id: uuid.UUID,
        actor_id: uuid.UUID,
    ) -> Notification:
        # Mirrors notify_activity_comment_added exactly (docs/Lead-Followup-
        # Comments-Implementation-Plan.md) -- the caller
        # (MarketingLeadCommentService.create_comment) works out who's in
        # the thread and calls this once per recipient. Always non-urgent,
        # same posture as every other marketing_lead notification.
        notification = Notification(
            recipient_user_id=recipient_user_id,
            type="MARKETING_LEAD_COMMENT_ADDED",
            entity_type="marketing_lead",
            entity_id=marketing_lead_id,
            created_by=actor_id,
            is_urgent=False,
        )
        return self.repository.create(notification)
