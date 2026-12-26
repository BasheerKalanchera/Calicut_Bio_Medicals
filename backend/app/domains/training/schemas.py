from pydantic import BaseModel

from app.domains.training.videos import Audience


class TrainingVideoResponse(BaseModel):
    key: str
    title: str
    heading: str
    audience: Audience
    path: str
