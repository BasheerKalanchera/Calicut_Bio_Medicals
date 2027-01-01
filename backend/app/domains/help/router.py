from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.schemas import APIResponse
from app.core.exceptions import AuthorizationError, BusinessRuleViolation
from app.db.session import get_db
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpFaqResponse, HelpPageResponse, HelpPageSave
from app.domains.help.service import _HELP_EDITOR_ROLES, HelpPageService
from app.domains.organization.models import UserProfile

router = APIRouter(prefix="/help-pages", tags=["Help Pages"])
faq_router = APIRouter(prefix="/help-faqs", tags=["Help Pages"])

EDITING_OFF = "Editing help is switched off while the questions are moved to their new place."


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
) -> APIResponse[HelpPageResponse]:
    # "How do I...?" step 2: the ? reads help_faq, which this save doesn't
    # write yet. Step 3 replaces it.
    if current_user.role.role_name not in _HELP_EDITOR_ROLES:
        raise AuthorizationError("Only Admin/General Manager can change help pages")
    raise BusinessRuleViolation(EDITING_OFF)


@faq_router.get("")
def list_help_faqs(
    current_user: UserProfile = Depends(get_current_user),
    service: HelpPageService = Depends(_get_service),
) -> APIResponse[list[HelpFaqResponse]]:
    return APIResponse(data=service.list_faqs(current_user.role.role_name))
