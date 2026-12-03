import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class SBUNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class ZoneNested(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str


class UserMeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    display_name: str
    is_active: bool | None
    role_name: str
    sbu: SBUNested | None
    zone: ZoneNested | None
    # Reminders-on-login: piggybacked here (not a separate call) so the
    # login dialog gets this for free on the request the app already makes
    # for every sign-in -- no second RLS-context round trip just for a count.
    due_or_overdue_reminder_count: int


class UserListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    display_name: str
    is_active: bool | None
    sbu_id: uuid.UUID | None
    zone_id: uuid.UUID | None
    zone_ids: list[uuid.UUID]
    role_id: uuid.UUID
    role_name: str
    manager_id: uuid.UUID | None


class UserBlastRadius(BaseModel):
    """Backs the Deactivate confirmation -- informational only, same as
    ZoneBlastRadius; deactivating is grandfathered, so neither count blocks
    the action."""

    direct_report_count: int
    open_opportunity_count: int
    # Hand Over Work plan D9: what a hand-over would move, so the Deactivate
    # pop-up shows it all. Customer-level next actions are split by due date
    # because the hand-over lets the caller choose by group (D4).
    opportunity_next_action_count: int = 0
    customer_overdue_next_action_count: int = 0
    customer_not_yet_due_next_action_count: int = 0
    open_project_count: int = 0
    project_next_action_count: int = 0
    open_marketing_lead_count: int = 0


class HandoverRequest(BaseModel):
    """Hand Over Work plan D3/D4: the groups to move. Next actions on an
    Opportunity or a project follow it; customer-level ones are chosen by
    group, never one by one."""

    to_user_id: uuid.UUID
    include_opportunities: bool = True
    include_projects: bool = True
    include_marketing_leads: bool = True
    customer_next_actions: Literal["all", "overdue", "not_yet_due", "none"] = "all"


class HandoverClash(BaseModel):
    """D6: a place where the receiver now holds two open next actions."""

    level: Literal["opportunity", "project", "customer"]
    target_id: uuid.UUID
    target_name: str


class HandoverResult(BaseModel):
    id: uuid.UUID
    from_user_id: uuid.UUID
    to_user_id: uuid.UUID
    opportunity_count: int
    project_count: int
    marketing_lead_count: int
    next_action_count: int
    clashes: list[HandoverClash]


class HandoverItem(BaseModel):
    id: uuid.UUID
    label: str


class HandoverNextActionItem(BaseModel):
    id: uuid.UUID
    level: Literal["opportunity", "project", "customer"]
    target_name: str
    reminder_text: str
    due_date: datetime


class HandoverItems(BaseModel):
    opportunities: list[HandoverItem] = []
    projects: list[HandoverItem] = []
    marketing_leads: list[HandoverItem] = []
    next_actions: list[HandoverNextActionItem] = []


class HandoverRecord(BaseModel):
    """One row of the receiver's "what was handed to you" list (D14)."""

    id: uuid.UUID
    from_user_id: uuid.UUID
    from_user_name: str
    to_user_id: uuid.UUID
    done_by: uuid.UUID
    done_at: datetime
    opportunity_count: int
    project_count: int
    marketing_lead_count: int
    next_action_count: int
    items: HandoverItems


class UserCreate(BaseModel):
    id: uuid.UUID
    display_name: str
    sbu_id: uuid.UUID | None = None
    role_id: uuid.UUID
    zone_id: uuid.UUID | None = None
    zone_ids: list[uuid.UUID] = []
    manager_id: uuid.UUID | None = None


class UserUpdate(BaseModel):
    display_name: str | None = None
    sbu_id: uuid.UUID | None = None
    role_id: uuid.UUID | None = None
    zone_id: uuid.UUID | None = None
    zone_ids: list[uuid.UUID] | None = None
    manager_id: uuid.UUID | None = None
