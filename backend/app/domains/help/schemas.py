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
    sections: list[HelpSection]
    manager_note: str | None
