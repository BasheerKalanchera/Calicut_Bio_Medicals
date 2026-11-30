import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Activity types and what each one needs (next action, hospital, outcome
# notes) are rows in activity_type_ref, so those checks are in service.py
# (docs/Activity-Type-Table-Implementation-Plan.md). Only rules belonging to
# one type alone are validated here, by its code.


# ------------------------------------------------------------------
# Shared nested
# ------------------------------------------------------------------

class UserNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    display_name: str


class AccountNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class OpportunityNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class ProjectNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


# ------------------------------------------------------------------
# Activity
# ------------------------------------------------------------------

class ActivityCreate(BaseModel):
    account_id: uuid.UUID | None = None
    opportunity_id: uuid.UUID | None = None
    project_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None  # defaults to the authenticated user if omitted
    activity_type: str
    activity_date: datetime
    notes: str | None = None
    # BR-ACT-09: required for the types whose needs_outcome_notes is set.
    outcome_notes: str | None = None
    # BR-ACT-04: mandatory for the types whose needs_next_action is set.
    next_action_text: str | None = Field(default=None, min_length=1)
    next_action_due_date: datetime | None = None
    next_action_owner_id: uuid.UUID | None = None  # defaults to Activity.user_id
    # Manager Note notification (2026-09-08): the manager logging the note
    # chooses whether it pops UrgentNotificationDialog for the rep or just
    # sits in their bell -- not persisted on Activity itself, only seeds
    # Notification.is_urgent at creation (see notification/models.py's own
    # "frozen at creation" comment).
    is_urgent: bool = False

    @model_validator(mode="after")
    def _restrict_urgent_to_manager_note(self) -> "ActivityCreate":
        if self.is_urgent and self.activity_type != "MANAGER_NOTE":
            raise ValueError("is_urgent is only valid for MANAGER_NOTE.")
        return self

    @model_validator(mode="after")
    def _require_opportunity_for_relationship_support(self) -> "ActivityCreate":
        # BR-ACT-10: the whole point is tying support to a specific deal --
        # without an opportunity_id this would just be an ordinary Account
        # note, which any Note/Call/etc. already covers.
        if self.activity_type == "RELATIONSHIP_SUPPORT" and not self.opportunity_id:
            raise ValueError("Related Opportunity is required for Relationship Support.")
        return self

    @model_validator(mode="after")
    def _require_notes_for_relationship_support(self) -> "ActivityCreate":
        # BR-ACT-10: without a description, a Relationship Support entry is
        # just a name tied to someone else's deal with no record of what
        # was actually done -- same reasoning as OTHER_DEVELOPMENT above.
        if self.activity_type == "RELATIONSHIP_SUPPORT" and not self.notes:
            raise ValueError("Notes describing what was done are required for Relationship Support.")
        return self

    @model_validator(mode="after")
    def _require_notes_for_other_development(self) -> "ActivityCreate":
        # BR-ACT-09, decision #4a: OTHER_DEVELOPMENT is the only Sales
        # Development type whose label carries no information about what
        # actually happened -- the other five name themselves.
        if self.activity_type == "OTHER_DEVELOPMENT" and not self.notes:
            raise ValueError("Description is required for Other Development.")
        return self


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    account_id: uuid.UUID | None
    opportunity_id: uuid.UUID | None
    project_id: uuid.UUID | None
    user_id: uuid.UUID
    activity_type: str
    activity_date: datetime
    notes: str | None
    outcome_notes: str | None
    created_at: datetime
    user: UserNested
    # Who actually logged this Activity -- distinct from `user` above (who
    # it's logged against, BR-ACT-04). Nullable: legacy rows predating
    # created_by tracking, or the rare case where created_by user was since
    # deleted.
    created_by_user: UserNested | None = None
    next_action_reminder_id: uuid.UUID | None = None
    # Query-time only, not a stored column -- populated by
    # list_by_account/list_by_opportunity/list_by_project via a correlated
    # subquery, so the timeline can show "Comments (N)" without a separate
    # per-row fetch. Defaults to 0 for any other caller (e.g. log_activity's
    # own response, a just-created Activity that can't have comments yet).
    comment_count: int = 0


class OpportunityLookup(BaseModel):
    # BR-ACT-10: deliberately not OpportunityNested reused -- this response
    # shape is fed by cabio_app_account_opportunities(), which returns
    # id+name across SBU/zone boundaries, unlike every other Opportunity
    # reference in this codebase. Keeping it a visibly distinct schema
    # avoids it being mistaken for a fully-authorized Opportunity reference
    # elsewhere.
    id: uuid.UUID
    name: str


class ActivityReportRow(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    activity_type: str
    activity_date: datetime
    notes: str | None
    outcome_notes: str | None
    account: AccountNested | None
    opportunity: OpportunityNested | None
    project: ProjectNested | None
    user: UserNested
    # Who actually logged this Activity, distinct from `user` above (who it's
    # logged against, BR-ACT-04) -- same field/reasoning as ActivityResponse's
    # own created_by_user. Missed on this schema when that field was added
    # elsewhere (2026-09-08); DailyActivityReportScreen.tsx already expected
    # it. ActivityRepository.list_by_date loads it (name only) explicitly,
    # alongside account/opportunity/project/user -- keep those in step with
    # the nested fields here.
    created_by_user: UserNested | None = None


# ------------------------------------------------------------------
# Activity Comment
# ------------------------------------------------------------------

class ActivityCommentCreate(BaseModel):
    body: str = Field(..., min_length=1)


class ActivityCommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    activity_id: uuid.UUID
    body: str
    created_at: datetime
    author: UserNested


# ------------------------------------------------------------------
# Reminder
# ------------------------------------------------------------------

class ReminderCreate(BaseModel):
    activity_id: uuid.UUID
    assigned_to_user_id: uuid.UUID
    due_date: datetime
    reminder_text: str = Field(..., min_length=1)


class ReminderUpdate(BaseModel):
    is_completed: bool
    # BR-ACT-05: required when completing a reminder (is_completed=True) --
    # mirrors BR-ACT-04's own strictness in the opposite direction (Activity
    # -> mandatory Next Action, atomic). Not required when reopening
    # (is_completed=False).
    activity_type: str | None = None
    activity_date: datetime | None = None
    notes: str | None = Field(default=None, min_length=1)
    # Next-action rules plan D2: who the closing Activity is logged for --
    # a manager closing a rep's next action on their behalf records it
    # under the rep. Defaults to whoever closed it.
    user_id: uuid.UUID | None = None
    # Follow-up set while closing this reminder -- same BR-ACT-04 mechanism
    # (Activity -> Reminder). Required by ReminderService.patch_reminder
    # (BR-ACT-05 change) except when the Opportunity is Won or Lost, or
    # with produced_opportunity_id below; that check needs the DB, so it
    # lives in the service, not here.
    next_action_text: str | None = Field(default=None, min_length=1)
    next_action_due_date: datetime | None = None
    next_action_owner_id: uuid.UUID | None = None  # defaults to the closing Activity's user
    # Next-action rules plan D3: a hospital-level next action closed by a
    # visit that produced a new Opportunity on that hospital needs no
    # follow-up -- the new Opportunity carries the thread forward.
    produced_opportunity_id: uuid.UUID | None = None
    # Next-action rules plan D22: the person's other open next actions on the
    # same Opportunity, closed together with this one by the same closing
    # Activity and follow-up. Checked by ReminderService.patch_reminder.
    also_close_ids: list[uuid.UUID] = Field(default_factory=list)

    @model_validator(mode="after")
    def _require_closing_activity_when_completing(self) -> "ReminderUpdate":
        if not self.is_completed and self.produced_opportunity_id:
            raise ValueError("produced_opportunity_id is only valid when closing a Next Action.")
        if not self.is_completed and self.also_close_ids:
            raise ValueError("also_close_ids is only valid when closing a Next Action.")
        if self.is_completed:
            if not self.activity_type:
                raise ValueError("Activity type is required to close a Next Action.")
            if not self.activity_date:
                raise ValueError("Activity date is required to close a Next Action.")
            if not self.notes:
                raise ValueError("Notes describing what was done are required to close a Next Action.")
        if bool(self.next_action_text) != bool(self.next_action_due_date):
            raise ValueError("Next Action and Next Action Due Date must be provided together.")
        return self


class ActivityContextNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    activity_type: str
    activity_date: datetime
    notes: str | None
    outcome_notes: str | None
    account: AccountNested | None
    opportunity: OpportunityNested | None
    # Hospital-next-action plan D9/D12: tells a Project-level next action
    # (project set, no opportunity) from a hospital-level one.
    project: ProjectNested | None = None
    user: UserNested
    created_by_user: UserNested | None = None


class ReminderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    activity_id: uuid.UUID
    assigned_to_user_id: uuid.UUID
    due_date: datetime
    reminder_text: str
    is_completed: bool
    created_at: datetime
    updated_at: datetime
    assigned_to_user: UserNested
    activity: ActivityContextNested
    # BR-ACT-05: the Activity created when this reminder was completed,
    # documenting what was done. None until completed.
    closing_activity: ActivityContextNested | None = None
