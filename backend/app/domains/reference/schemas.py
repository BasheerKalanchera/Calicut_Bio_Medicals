import uuid
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict

# ------------------------------------------------------------------
# Territory Admin (Zone Hierarchy) -- Admin/GM only, see reference/router.py
# ------------------------------------------------------------------

class ZoneCreate(BaseModel):
    name: str
    parent_zone_id: uuid.UUID | None = None
    zone_level: str | None = None


class ZoneUpdate(BaseModel):
    # Rename: set name. Re-parent (move): set parent_zone_id. Either or both
    # may be provided in one call -- both go through the same
    # rebuild_all_closure() afterward regardless of which changed.
    name: str | None = None
    parent_zone_id: uuid.UUID | None = None
    zone_level: str | None = None


class ZoneAssignee(BaseModel):
    id: uuid.UUID
    display_name: str
    role_name: str


class ZoneTreeNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    zone_level: str | None
    is_active: bool | None
    children: list["ZoneTreeNode"] = []
    assignees: list[ZoneAssignee] = []


class ZoneBlastRadius(BaseModel):
    account_count: int
    user_count: int


class ZoneNameMatch(BaseModel):
    """Backs the Add/Edit Zone form's soft "this name exists elsewhere"
    warning -- not an error, just a heads-up (see reference/repository.py's
    find_by_name_elsewhere)."""

    id: uuid.UUID
    name: str
    parent_name: str | None


class ZoneSearchResult(BaseModel):
    id: uuid.UUID
    name: str
    # Breadcrumb of ancestor names ("Kerala > South Kerala"), "" if top-level.
    path: str


# ------------------------------------------------------------------
# Product Catalog hierarchy (Brand / Category / Model) -- Admin/GM-only
# write, all-authenticated read, see reference/catalog_router.py
# ------------------------------------------------------------------

class BrandCreate(BaseModel):
    sbu_id: uuid.UUID
    name: str


class CategoryCreate(BaseModel):
    sbu_id: uuid.UUID
    name: str


class ModelCreate(BaseModel):
    brand_id: uuid.UUID
    category_id: uuid.UUID
    name: str


class BrandResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sbu_id: uuid.UUID
    name: str
    is_active: bool
    # Month the brand's own year starts in: 1, 4, 7 or 10 (Annual Target
    # Planning D40).
    year_start_month: int


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sbu_id: uuid.UUID
    name: str
    is_active: bool


class ModelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand_id: uuid.UUID
    category_id: uuid.UUID
    sbu_id: uuid.UUID
    name: str
    is_active: bool
    brand: BrandResponse
    category: CategoryResponse


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role_name: str
    description: str | None


class SBUResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_active: bool | None


class ZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_active: bool | None


class LeadSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_marketing_source: bool


class ActivityTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    label: str
    sort_order: int
    counts_as_contact: bool
    needs_next_action: bool
    needs_account: bool
    opportunity_rule: Literal["REQUIRED", "OPTIONAL", "NOT_OFFERED"]
    needs_outcome_notes: bool


class OpportunityStageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    stage_code: str
    stage_name: str
    display_order: int
    default_win_probability: Decimal


class OpportunityStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status_code: str
    status_name: str
    is_terminal: bool
    is_system_generated: bool


class ProjectStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status_code: str
    status_name: str


class LossReasonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    reason_code: str
    reason_name: str


class HoldReasonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    reason_code: str
    reason_name: str


class GateOverrideReasonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    reason_code: str
    reason_name: str
