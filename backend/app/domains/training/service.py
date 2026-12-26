from app.domains.training.videos import AUDIENCE_ROLES, VIDEOS, TrainingVideo


def videos_for_role(role_name: str) -> list[TrainingVideo]:
    """Only the videos this role may watch. An unknown role gets none."""
    return [v for v in VIDEOS if role_name in AUDIENCE_ROLES[v.audience]]
