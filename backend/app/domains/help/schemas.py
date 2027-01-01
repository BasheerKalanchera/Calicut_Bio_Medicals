import uuid

from pydantic import BaseModel, ConfigDict


class HelpSection(BaseModel):
    heading: str = ""
    body: str = ""


class HelpPageSave(BaseModel):
    """Lengths and completeness are checked in the service, so a refusal reads
    as a plain sentence."""

    title: str
    sections: list[HelpSection]
    manager_note: str | None = None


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
