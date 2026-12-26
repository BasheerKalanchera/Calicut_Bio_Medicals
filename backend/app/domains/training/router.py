from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.api.schemas import APIResponse
from app.domains.organization.models import UserProfile
from app.domains.training.schemas import TrainingVideoResponse
from app.domains.training.service import videos_for_role

router = APIRouter(tags=["Training Videos"])


@router.get("/training-videos")
def list_training_videos(
    current_user: UserProfile = Depends(get_current_user),
) -> APIResponse[list[TrainingVideoResponse]]:
    return APIResponse(
        data=[
            TrainingVideoResponse(
                key=v.key, title=v.title, heading=v.heading, audience=v.audience, path=v.path
            )
            for v in videos_for_role(current_user.role.role_name)
        ]
    )
