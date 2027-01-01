"""In-app help (docs/In-App-Help-Editor-Implementation-Plan.md)."""

import uuid

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import AuthorizationError, ConflictError, ValidationError
from app.domains.help.models import HelpFaq, HelpPage
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpFaqResponse, HelpPageSave

# D1. Defence in depth on top of the table's own write rules (0078).
_HELP_EDITOR_ROLES = {"Admin", "General Manager"}
# D16. Help for what only those roles can open is sent to them alone, whether
# or not it is written yet. An Admin/GM-only screen added later goes here too.
_ADMIN_ONLY_VIEW_IDS = {
    "catalogAdmin",
    "users",
    "popup_whyThisChangeProducts",
    "territories",
    "auditLog",
    "rateCustomers",
    "brandTargetTracking",
    "helpPages",
    "marginReport",
}
# A Marketing User gets help for their own screens only (BR-ORG-05).
_MARKETING_VIEW_IDS = {"marketingLeads", "trainingVideos"}
_MANAGER_ROLES = {"Area Manager", "SBU Manager"}

MAX_TITLE = 100
MAX_HEADING = 100
MAX_BODY = 2000
MAX_MANAGER_NOTE = 2000
MAX_SECTIONS = 20

NOTHING_TO_SAVE = "Help needs at least one section with a heading and some text."


def _clean(text: str | None) -> str:
    return (text or "").replace("\r\n", "\n").strip()


def _check_length(what: str, text: str, limit: int) -> None:
    if len(text) > limit:
        raise ValidationError(f"{what} is too long: {len(text)} characters, and the limit is {limit}.")


def _sections(data: HelpPageSave) -> list[dict[str, str]]:
    """D8. A section left wholly empty is dropped; a half-filled one refuses the
    save, named by its place on the screen."""
    pairs = [(_clean(s.heading), _clean(s.body)) for s in data.sections]
    if not any(heading and body for heading, body in pairs):
        raise ValidationError(NOTHING_TO_SAVE)
    sections: list[dict[str, str]] = []
    for number, (heading, body) in enumerate(pairs, start=1):
        if not heading and not body:
            continue
        if not (heading and body):
            raise ValidationError(
                f"Section {number} needs both a heading and some text. "
                "Fill in the missing part, or remove the section."
            )
        _check_length(f"The heading of section {number}", heading, MAX_HEADING)
        _check_length(f"The text of section {number}", body, MAX_BODY)
        sections.append({"heading": heading, "body": body})
    if len(sections) > MAX_SECTIONS:
        raise ValidationError(f"Help can have at most {MAX_SECTIONS} sections.")
    return sections


class HelpPageService:
    def __init__(self, repository: HelpPageRepository):
        self.repository = repository

    def list_pages(self, role_name: str) -> list[HelpPage]:
        pages = self.repository.list_all()
        if role_name in _HELP_EDITOR_ROLES:
            return pages
        if role_name == "Marketing User":
            return [p for p in pages if p.view_id in _MARKETING_VIEW_IDS]
        return [p for p in pages if p.view_id not in _ADMIN_ONLY_VIEW_IDS]

    def list_faqs(self, role_name: str) -> list[HelpFaqResponse]:
        """D8, as the read rule of help_faq has it. Screens the role can't open
        are left out of the reply, so a shared answer doesn't reveal them."""
        faqs = self.repository.list_faqs()
        if role_name in _HELP_EDITOR_ROLES:
            return [HelpFaqResponse.model_validate(f) for f in faqs]
        sent = []
        for faq in faqs:
            if faq.is_hidden or not self._audience_includes(faq, role_name):
                continue
            if role_name == "Marketing User":
                screens = [s for s in faq.screens if s in _MARKETING_VIEW_IDS]
                allowed = bool(screens)
            else:
                screens = [s for s in faq.screens if s not in _ADMIN_ONLY_VIEW_IDS]
                allowed = bool(screens) or faq.is_common_task
            if allowed:
                sent.append(HelpFaqResponse.model_validate(faq).model_copy(update={"screens": screens}))
        return sent

    @staticmethod
    def _audience_includes(faq: HelpFaq, role_name: str) -> bool:
        return faq.audience == "EVERYONE" or (faq.audience == "MANAGERS" and role_name in _MANAGER_ROLES)

    def save_page(self, view_id: str, data: HelpPageSave, *, user_id: uuid.UUID, role_name: str) -> HelpPage:
        if role_name not in _HELP_EDITOR_ROLES:
            raise AuthorizationError("Only Admin/General Manager can change help pages")
        title = _clean(data.title)
        if not title:
            raise ValidationError("Help needs a title.")
        _check_length("The title", title, MAX_TITLE)
        sections = _sections(data)
        manager_note = _clean(data.manager_note) or None
        if manager_note:
            _check_length("The manager box", manager_note, MAX_MANAGER_NOTE)

        page = self.repository.get_by_view_id(view_id)
        if page is None:
            try:
                return self.repository.create(
                    HelpPage(
                        view_id=view_id,
                        title=title,
                        sections=sections,
                        manager_note=manager_note,
                        created_by=user_id,
                        updated_by=user_id,
                    )
                )
            except IntegrityError as exc:
                # Another save added this screen's help between the read and the insert.
                raise ConflictError(
                    "Someone else has just saved help for this screen. "
                    "Copy your text, go back to the list and open it again."
                ) from exc
        # A save that changes nothing writes nothing, so the Audit Log stays quiet.
        if (page.title, page.sections, page.manager_note) != (title, sections, manager_note):
            page.title, page.sections, page.manager_note = title, sections, manager_note
            page.updated_by = user_id
            self.repository.update(page)
        return page
