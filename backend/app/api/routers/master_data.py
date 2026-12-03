import enum
import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.schemas import APIResponse, PaginatedResponse
from app.db.base import ReferenceRepository
from app.db.session import get_db
from app.domains.notification.repository import NotificationRepository
from app.domains.notification.service import NotificationService
from app.domains.organization.models import UserProfile
from app.domains.organization.repository import UserRepository
from app.domains.organization.schemas import (
    HandoverRecord,
    HandoverRequest,
    HandoverResult,
    UserBlastRadius,
    UserCreate,
    UserListResponse,
    UserUpdate,
)
from app.domains.organization.service import UserService
from app.domains.reference.models import (
    SBU,
    ActivityTypeRef,
    GateOverrideReason,
    HoldReason,
    LeadSource,
    LossReason,
    OpportunityStage,
    OpportunityStatus,
    ProjectStatus,
    Role,
    Zone,
)
from app.domains.reference.repository import ActivityTypeRepository, OpportunityStageRepository, ZoneRepository
from app.domains.reference.schemas import (
    ActivityTypeResponse,
    GateOverrideReasonResponse,
    HoldReasonResponse,
    LeadSourceResponse,
    LossReasonResponse,
    OpportunityStageResponse,
    OpportunityStatusResponse,
    ProjectStatusResponse,
    RoleResponse,
    SBUResponse,
    ZoneResponse,
    ZoneSearchResult,
)

router = APIRouter(tags=["Master Data & Identity"])


class MasterDataEntity(enum.StrEnum):
    STAGES = "stages"
    STATUSES = "statuses"
    PROJECT_STATUSES = "project-statuses"
    LEAD_SOURCES = "lead-sources"
    LOSS_REASONS = "loss-reasons"
    HOLD_REASONS = "hold-reasons"
    GATE_OVERRIDE_REASONS = "gate-override-reasons"
    SBUS = "sbus"
    ZONES = "zones"
    ROLES = "roles"
    ACTIVITY_TYPES = "activity-types"


ENTITY_REGISTRY: dict[MasterDataEntity, tuple[type, type]] = {
    MasterDataEntity.STAGES: (OpportunityStage, OpportunityStageResponse),
    MasterDataEntity.STATUSES: (OpportunityStatus, OpportunityStatusResponse),
    MasterDataEntity.PROJECT_STATUSES: (ProjectStatus, ProjectStatusResponse),
    MasterDataEntity.LEAD_SOURCES: (LeadSource, LeadSourceResponse),
    MasterDataEntity.LOSS_REASONS: (LossReason, LossReasonResponse),
    MasterDataEntity.HOLD_REASONS: (HoldReason, HoldReasonResponse),
    MasterDataEntity.GATE_OVERRIDE_REASONS: (GateOverrideReason, GateOverrideReasonResponse),
    MasterDataEntity.SBUS: (SBU, SBUResponse),
    MasterDataEntity.ZONES: (Zone, ZoneResponse),
    MasterDataEntity.ROLES: (Role, RoleResponse),
    MasterDataEntity.ACTIVITY_TYPES: (ActivityTypeRef, ActivityTypeResponse),
}


def _fetch_entities(entity_name: MasterDataEntity, db: Session) -> list[Any]:
    if entity_name == MasterDataEntity.STAGES:
        return OpportunityStageRepository(db).list_active_ordered()
    if entity_name == MasterDataEntity.ACTIVITY_TYPES:
        return ActivityTypeRepository(db).list_active_ordered()
    if entity_name == MasterDataEntity.ROLES:
        # Role has no is_active column (unlike SBU/Zone/etc.) -- every role tier
        # is always selectable, so this can't reuse ReferenceRepository.list_active().
        return list(db.scalars(select(Role).order_by(Role.role_name)).all())

    model, _schema = ENTITY_REGISTRY[entity_name]
    return ReferenceRepository(model, db).list_active()


@router.get("/master-data/{entity_name}")
def list_master_data(
    entity_name: MasterDataEntity,
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> APIResponse[list]:
    _model, schema = ENTITY_REGISTRY[entity_name]
    items = _fetch_entities(entity_name, db)
    return APIResponse(data=[schema.model_validate(item) for item in items])


# Same role-gate shape as reference/service.py's _TERRITORY_MAP_ADMIN_ROLES and
# account/service.py's _ZONE_ASSIGNMENT_EXEMPT_ROLES -- each module keeps its
# own private copy rather than sharing one, per existing convention. Kept in
# sync with account/service.py's set (SBU Manager added 2026-09-08, found
# live one call site down from that fix -- an SBU Manager cleared to add a
# hospital with no personal zone still needs the unrestricted zone search
# here, not the "within my own zone" branch below, which returns nothing
# for a zone-less caller).
_ZONE_SEARCH_UNRESTRICTED_ROLES = {"Admin", "General Manager", "SBU Manager"}


# Sibling to /master-data/zones, not routed through ENTITY_REGISTRY -- needs
# custom trigram-similarity query + breadcrumb logic. Not admin-gated: every
# authenticated user uses zone pickers, not just Territory Admin.
@router.get("/master-data/zones/search")
def search_zones(
    q: str = Query(min_length=2),
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> APIResponse[list[ZoneSearchResult]]:
    repo = ZoneRepository(db)
    zones = repo.search_by_name(q)
    return APIResponse(
        data=[ZoneSearchResult(id=z.id, name=z.name, path=repo.build_breadcrumb(z)) for z in zones]
    )


# Deliberately separate from search_zones above rather than a flag on it:
# every other zone picker in the app (Territory Admin, User Directory, etc.)
# needs the unrestricted search -- only Add/Edit Hospital should be scoped to
# the rep's own territory. Same role-gate shape as AccountService's
# _ZONE_ASSIGNMENT_EXEMPT_ROLES (account/service.py) -- Admin/GM get the
# unrestricted search, everyone else is scoped to every zone they're
# assigned to (primary zone_id plus any additional zones via user_zone) +
# everything under each. A rep with no zones assigned gets no results at
# all, matching AccountService.create_account's hard block for the same
# case. Found 2026-09-09: this used to scope by zone_id alone, so a rep
# with additional zones beyond their primary (e.g. Vivek: Alappuzha primary
# + 5 more districts) couldn't find any of the others here.
@router.get("/master-data/zones/search-for-customer")
def search_zones_for_customer(
    q: str = Query(min_length=2),
    current_user: UserProfile = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> APIResponse[list[ZoneSearchResult]]:
    repo = ZoneRepository(db)
    if current_user.role.role_name in _ZONE_SEARCH_UNRESTRICTED_ROLES:
        zones = repo.search_by_name(q)
    else:
        zone_ids = [uz.zone_id for uz in current_user.zones]
        zones = repo.search_by_name(q, within_zone_ids=zone_ids) if zone_ids else []
    return APIResponse(
        data=[ZoneSearchResult(id=z.id, name=z.name, path=repo.build_breadcrumb(z)) for z in zones]
    )


# --- Users endpoint ---


def _get_user_service(
    db: Session = Depends(get_db),
) -> UserService:
    return UserService(
        repository=UserRepository(db),
        notification_service=NotificationService(repository=NotificationRepository(db)),
    )


def _to_user_list_response(user: UserProfile) -> UserListResponse:
    # role_name isn't a plain column -- built manually rather than via
    # model_validate(from_attributes=True), same reason auth.py's /auth/me
    # constructs UserMeResponse by hand instead of validating the ORM object.
    return UserListResponse(
        id=user.id,
        display_name=user.display_name,
        is_active=user.is_active,
        sbu_id=user.sbu_id,
        zone_id=user.zone_id,
        zone_ids=[uz.zone_id for uz in user.zones],
        role_id=user.role_id,
        role_name=user.role.role_name,
        manager_id=user.manager_id,
    )


@router.get("/users")
def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    scope: str = Query(default="scoped", pattern="^(scoped|sbu|all)$"),
    include_inactive: bool = Query(default=False),
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[PaginatedResponse[UserListResponse]]:
    offset = (page - 1) * page_size
    users, total = service.list_active_users(
        current_user, offset=offset, limit=page_size, scope=scope, include_inactive=include_inactive
    )
    total_pages = (total + page_size - 1) // page_size

    return APIResponse(
        data=PaginatedResponse(
            items=[_to_user_list_response(u) for u in users],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
    )


@router.post("/users", status_code=201)
def create_user(
    body: UserCreate,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[UserListResponse]:
    user = service.create_user(body, role_name=current_user.role.role_name)
    return APIResponse(data=_to_user_list_response(user))


@router.patch("/users/{user_id}")
def update_user(
    user_id: uuid.UUID,
    body: UserUpdate,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[UserListResponse]:
    user = service.update_user(user_id, body, role_name=current_user.role.role_name)
    return APIResponse(data=_to_user_list_response(user))


@router.get("/users/{user_id}/blast-radius")
def get_user_blast_radius(
    user_id: uuid.UUID,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[UserBlastRadius]:
    blast_radius = service.user_blast_radius(user_id, role_name=current_user.role.role_name)
    return APIResponse(data=UserBlastRadius(**blast_radius._asdict()))


@router.post("/users/{user_id}/hand-over")
def hand_over_work(
    user_id: uuid.UUID,
    body: HandoverRequest,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[HandoverResult]:
    result = service.hand_over_work(
        user_id, body, actor_id=current_user.id, role_name=current_user.role.role_name
    )
    return APIResponse(data=result)


@router.get("/work-handovers/received")
def list_received_handovers(
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[list[HandoverRecord]]:
    return APIResponse(data=service.list_received_handovers(current_user.id))


@router.post("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: uuid.UUID,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[UserListResponse]:
    user = service.deactivate_user(user_id, role_name=current_user.role.role_name)
    return APIResponse(data=_to_user_list_response(user))


@router.post("/users/{user_id}/reactivate")
def reactivate_user(
    user_id: uuid.UUID,
    current_user: UserProfile = Depends(get_current_user),
    service: UserService = Depends(_get_user_service),
) -> APIResponse[UserListResponse]:
    user = service.reactivate_user(user_id, role_name=current_user.role.role_name)
    return APIResponse(data=_to_user_list_response(user))
