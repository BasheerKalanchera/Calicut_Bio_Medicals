from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.schemas import APIResponse
from app.db.session import get_db
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpPageResponse, HelpPageSave
from app.domains.help.service import HelpPageService
from app.domains.organization.models import UserProfile

router = APIRouter(prefix="/help-pages", tags=["Help Pages"])


def _get_service(db: Session = Depends(get_db)) -> HelpPageService:
    return HelpPageService(HelpPageRepository(db))


@router.get("")
def list_help_pages(
    current_user: UserProfile = Depends(get_current_user),
    service: HelpPageService = Depends(_get_service),
) -> APIResponse[list[HelpPageResponse]]:
    pages = service.list_pages(current_user.role.role_name)
    return APIResponse(data=[HelpPageResponse.model_validate(p) for p in pages])


@router.put("/{view_id}")
def save_help_page(
    body: HelpPageSave,
    view_id: str = Path(..., max_length=50),
    current_user: UserProfile = Depends(get_current_user),
    service: HelpPageService = Depends(_get_service),
) -> APIResponse[HelpPageResponse]:
    page = service.save_page(view_id, body, user_id=current_user.id, role_name=current_user.role.role_name)
    return APIResponse(data=HelpPageResponse.model_validate(page))
