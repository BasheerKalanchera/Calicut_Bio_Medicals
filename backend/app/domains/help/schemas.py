import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints


class HelpPageSave(BaseModel):
    """One screen's title, purpose and manager tip. Lengths and completeness are
    checked in the service, so a refusal reads as a plain sentence."""

    title: str
    purpose: str | None = None
    manager_note: str | None = None


class HelpQuestionOrderSave(BaseModel):
    question_order: list[uuid.UUID]


class HelpFaqSave(BaseModel):
    question: str
    answer: str
    audience: Literal["EVERYONE", "MANAGERS", "ADMIN_GM"]
    is_common_task: bool = False
    screens: list[Annotated[str, StringConstraints(min_length=1, max_length=50)]]
    is_hidden: bool = False
    # Titles for screens that have no help yet: their row is created, or the ?
    # wouldn't appear.
    new_page_titles: dict[str, str] = {}


class HelpPageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    view_id: str
    title: str
    purpose: str | None
    manager_note: str | None
    question_order: list[str]


class HelpFaqResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    question: str
    answer: str
    audience: str
    is_common_task: bool
    screens: list[str]
    is_hidden: bool
