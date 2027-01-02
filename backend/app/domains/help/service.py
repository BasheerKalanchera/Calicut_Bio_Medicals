"""In-app help (docs/In-App-Help-Editor-Implementation-Plan.md)."""

import uuid

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import AuthorizationError, ConflictError, NotFoundError, ValidationError
from app.domains.help.models import HelpFaq, HelpPage
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpFaqResponse, HelpFaqSave, HelpPageSave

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
MAX_QUESTION = 100
MAX_TEXT = 2000

NOTHING_TO_SAVE = 'Help needs "What this page is for" or at least one question.'


def _clean(text: str | None) -> str:
    return (text or "").replace("\r\n", "\n").strip()


def _check_length(what: str, text: str, limit: int) -> None:
    if len(text) > limit:
        raise ValidationError(f"{what} is too long: {len(text)} characters, and the limit is {limit}.")


def _check_editor(role_name: str) -> None:
    if role_name not in _HELP_EDITOR_ROLES:
        raise AuthorizationError("Only Admin/General Manager can change help pages")


def _title(text: str | None) -> str:
    title = _clean(text)
    if not title:
        raise ValidationError("Help needs a title.")
    _check_length("The title", title, MAX_TITLE)
    return title


def _own_questions(faqs: list[HelpFaq], view_id: str) -> list[HelpFaq]:
    """The questions the screen's ? lists: not hidden ones, not common tasks."""
    return [f for f in faqs if view_id in f.screens and not f.is_hidden and not f.is_common_task]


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
        _check_editor(role_name)
        title = _title(data.title)
        purpose = _clean(data.purpose) or None
        if purpose:
            _check_length('"What this page is for"', purpose, MAX_TEXT)
        manager_note = _clean(data.manager_note) or None
        if manager_note:
            _check_length("The manager box", manager_note, MAX_TEXT)
        if not purpose and not _own_questions(self.repository.list_faqs(), view_id):
            raise ValidationError(NOTHING_TO_SAVE)

        page = self.repository.get_by_view_id(view_id)
        if page is None:
            return self._create_page(
                view_id, title=title, purpose=purpose, manager_note=manager_note, user_id=user_id
            )
        # A save that changes nothing writes nothing, so the Audit Log stays quiet.
        if (page.title, page.purpose, page.manager_note) != (title, purpose, manager_note):
            page.title, page.purpose, page.manager_note = title, purpose, manager_note
            page.updated_by = user_id
            self.repository.update(page)
        return page

    def save_question_order(
        self, view_id: str, question_order: list[uuid.UUID], *, user_id: uuid.UUID, role_name: str
    ) -> HelpPage:
        _check_editor(role_name)
        page = self.repository.get_by_view_id(view_id)
        if page is None:
            raise NotFoundError("That screen has no help yet")
        order = list(dict.fromkeys(str(i) for i in question_order))
        if page.question_order != order:
            page.question_order = order
            page.updated_by = user_id
            self.repository.update(page)
        return page

    def save_faq(
        self, faq_id: uuid.UUID | None, data: HelpFaqSave, *, user_id: uuid.UUID, role_name: str
    ) -> HelpFaq:
        """Adds a question (no `faq_id`) or changes one. Hiding is a change."""
        _check_editor(role_name)
        question = _clean(data.question)
        answer = _clean(data.answer)
        if not question or not answer:
            raise ValidationError("A question needs both the question and an answer.")
        _check_length("The question", question, MAX_QUESTION)
        _check_length("The answer", answer, MAX_TEXT)
        screens = list(dict.fromkeys(data.screens))
        if not screens and not data.is_common_task:
            raise ValidationError("Choose at least one screen, or mark it as a common task.")
        # D21, so the server and help_faq's read rule can't disagree.
        admin_screens_only = bool(screens) and set(screens) <= _ADMIN_ONLY_VIEW_IDS
        managers_task = data.is_common_task and data.audience == "MANAGERS"
        if admin_screens_only and data.audience != "ADMIN_GM" and not managers_task:
            raise ValidationError(
                "Only Admin and General Manager can open the screens chosen, so "
                "others would not see this. Choose Admin and General Manager, or add another screen."
            )

        faq = None
        if faq_id is not None:
            faq = self.repository.get_faq(faq_id)
            if faq is None:
                raise NotFoundError("Question not found")
        # Only for a question the screen's ? will show (a common task shows as
        # a related question, How do I page D9), or the ? opens empty.
        if not data.is_hidden:
            self._create_missing_pages(screens, data.new_page_titles, user_id=user_id)

        values = {
            "question": question,
            "answer": answer,
            "audience": data.audience,
            "is_common_task": data.is_common_task,
            "screens": screens,
            "is_hidden": data.is_hidden,
        }
        if faq is None:
            return self.repository.create(HelpFaq(**values, created_by=user_id, updated_by=user_id))
        if any(getattr(faq, name) != value for name, value in values.items()):
            for name, value in values.items():
                setattr(faq, name, value)
            faq.updated_by = user_id
            self.repository.update(faq)
        return faq

    def _create_missing_pages(self, screens: list[str], titles: dict[str, str], *, user_id: uuid.UUID) -> None:
        for view_id in screens:
            if self.repository.get_by_view_id(view_id) is None:
                self._create_page(
                    view_id, title=_title(titles.get(view_id)), purpose=None, manager_note=None, user_id=user_id
                )

    def _create_page(self, view_id: str, *, user_id: uuid.UUID, **values: str | None) -> HelpPage:
        try:
            return self.repository.create(
                HelpPage(
                    view_id=view_id, question_order=[], created_by=user_id, updated_by=user_id, **values
                )
            )
        except IntegrityError as exc:
            # Another save added this screen's help between the read and the insert.
            raise ConflictError(
                "Someone else has just saved help for this screen. "
                "Copy your text, go back to the list and open it again."
            ) from exc
