"""
Help pages: who may save (D1), what is refused (D8), create then change, the
Audit Log label (D7) and the texts loaded by migrations 0078, 0079 and 0080 (D9), who gets which
question (How do I page D8) and the copy into help_faq (0081). Repository
is mocked; the table's own write rules are checked on Dev (test plan).
"""

import importlib.util
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import get_current_user
from app.core.exceptions import AuthorizationError, ConflictError, NotFoundError, ValidationError
from app.db.session import get_db
from app.domains.audit.repository import _TABLE_SPECS, AuditLogRepository
from app.domains.help.models import HelpFaq, HelpPage
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpFaqSave, HelpPageSave
from app.domains.help.service import NOTHING_TO_SAVE, HelpPageService
from app.main import app

USER = uuid.uuid4()


def _migration(name: str):
    path = Path(__file__).parents[3] / "alembic" / "versions" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PAGES = _migration("0078_help_page").PAGES
AGREED = _migration("0079_help_page_agreed_text").PAGES
MORE = _migration("0080_help_page_more_texts").PAGES
COPY = _migration("0081_help_faq")


def _service(existing: HelpPage | None = None, faqs=()) -> tuple[HelpPageService, MagicMock]:
    repo = MagicMock(spec=HelpPageRepository)
    repo.get_by_view_id.return_value = existing
    repo.list_faqs.return_value = list(faqs)
    repo.create.side_effect = lambda obj: obj
    return HelpPageService(repo), repo


def _data(title="Pipeline — Help", purpose="Text", manager_note=None) -> HelpPageSave:
    return HelpPageSave(title=title, purpose=purpose, manager_note=manager_note)


def _save(service: HelpPageService, data: HelpPageSave, role: str = "Admin") -> HelpPage:
    return service.save_page("insights", data, user_id=USER, role_name=role)


def _question(**values) -> HelpFaqSave:
    return HelpFaqSave(
        **{"question": "How?", "answer": "So.", "audience": "EVERYONE", "screens": ["insights"], **values}
    )


def _save_faq(service, data, faq_id=None, role="Admin"):
    return service.save_faq(faq_id, data, user_id=USER, role_name=role)


def _page(**values) -> HelpPage:
    return HelpPage(**{"view_id": "insights", "title": "T", "purpose": "P", "question_order": [], **values})


@pytest.mark.parametrize("role", ["Admin", "General Manager"])
def test_admin_and_gm_save(role):
    service, repo = _service()
    page = _save(service, _data(), role)
    repo.create.assert_called_once()
    assert (page.view_id, page.created_by, page.updated_by) == ("insights", USER, USER)


@pytest.mark.parametrize("role", ["SBU Manager", "Area Manager", "Sales Staff", "Marketing User"])
def test_other_roles_refused(role):
    service, repo = _service()
    for attempt in (
        lambda: _save(service, _data(), role),
        lambda: _save_faq(service, _question(), role=role),
        lambda: service.save_question_order("insights", [], user_id=USER, role_name=role),
    ):
        with pytest.raises(AuthorizationError):
            attempt()
    repo.create.assert_not_called()
    repo.update.assert_not_called()


def test_screen_with_no_purpose_and_no_question_refused():
    service, repo = _service(faqs=[_faq("task", screens=["insights"], common=True)])
    with pytest.raises(ValidationError) as refused:
        _save(service, _data(purpose=" "))
    assert refused.value.message == NOTHING_TO_SAVE
    repo.create.assert_not_called()


def test_screen_with_questions_needs_no_purpose():
    service, _ = _service(faqs=[_faq("q", screens=["insights"])])
    page = _save(service, _data(purpose="", manager_note="   "))
    assert (page.purpose, page.manager_note) == (None, None)


@pytest.mark.parametrize(
    "data",
    [_data(title=" "), _data(title="t" * 101), _data(purpose="p" * 2001), _data(manager_note="m" * 2001)],
)
def test_screen_limits_refused(data):
    service, repo = _service()
    with pytest.raises(ValidationError):
        _save(service, data)
    repo.create.assert_not_called()


def test_second_save_changes_the_same_row():
    existing = _page(title="Old")
    service, repo = _service(existing)
    page = _save(service, _data())
    assert page is existing
    assert (page.title, page.updated_by) == ("Pipeline — Help", USER)
    repo.create.assert_not_called()
    repo.update.assert_called_once_with(existing)


def test_unchanged_save_writes_nothing():
    service, repo = _service(_page(title="Pipeline — Help", purpose="Text"))
    _save(service, _data())
    repo.update.assert_not_called()


def test_two_first_saves_at_once_give_a_readable_message():
    service, repo = _service()
    repo.create.side_effect = IntegrityError("insert", {}, Exception("duplicate key"))
    with pytest.raises(ConflictError) as refused:
        _save(service, _data())
    assert refused.value.message.startswith("Someone else has just saved help for this screen.")


def test_add_question():
    service, repo = _service(_page())
    faq = _save_faq(service, _question(question=" How? ", screens=["insights", "insights"]))
    assert (faq.question, faq.screens, faq.created_by) == ("How?", ["insights"], USER)
    repo.create.assert_called_once_with(faq)


def test_question_on_a_screen_with_no_help_creates_its_page():
    service, repo = _service()
    _save_faq(service, _question(new_page_titles={"insights": "Insights — Help"}))
    page = repo.create.call_args_list[0].args[0]
    assert (page.view_id, page.title) == ("insights", "Insights — Help")


@pytest.mark.parametrize(
    "values",
    [
        {"question": " "},
        {"answer": ""},
        {"question": "q" * 101},
        {"answer": "a" * 2001},
        {"screens": []},
        {"screens": ["users"]},
        {"screens": ["users"], "audience": "MANAGERS"},
        {"screens": ["users"], "is_common_task": True},
    ],
)
def test_question_refused(values):
    service, repo = _service(_page())
    with pytest.raises(ValidationError):
        _save_faq(service, _question(**values))
    repo.create.assert_not_called()


@pytest.mark.parametrize(
    "values",
    [
        {"screens": [], "is_common_task": True},
        {"screens": ["users"], "audience": "ADMIN_GM"},
        {"screens": ["users"], "audience": "MANAGERS", "is_common_task": True},
        {"screens": ["users", "catalog"]},
    ],
)
def test_question_allowed(values):
    service, repo = _service(_page())
    _save_faq(service, _question(**values))
    repo.create.assert_called_once()


def test_unchanged_question_writes_nothing_and_hide_writes():
    existing = _faq("How?", screens=["insights"])
    service, repo = _service(_page())
    repo.get_faq.return_value = existing
    _save_faq(service, _question(answer="A"), faq_id=existing.id)
    repo.update.assert_not_called()
    _save_faq(service, _question(answer="A", is_hidden=True), faq_id=existing.id)
    assert (existing.is_hidden, existing.updated_by) == (True, USER)
    repo.update.assert_called_once_with(existing)


def test_missing_question_or_screen():
    service, repo = _service()
    repo.get_faq.return_value = None
    with pytest.raises(NotFoundError):
        _save_faq(service, _question(), faq_id=uuid.uuid4())
    with pytest.raises(NotFoundError):
        service.save_question_order("insights", [], user_id=USER, role_name="Admin")


def test_question_order_saved_once():
    page = _page()
    service, repo = _service(page)
    ids = [uuid.uuid4(), uuid.uuid4()]
    for _ in range(2):
        service.save_question_order("insights", ids, user_id=USER, role_name="Admin")
    assert page.question_order == [str(i) for i in ids]
    repo.update.assert_called_once_with(page)


def test_audit_log_names_the_page():
    spec = _TABLE_SPECS["help_page"]
    assert AuditLogRepository._label(spec, {"title": "Pipeline — Help"}, {}, "help_page") == "Pipeline — Help"


def test_marketing_user_reads_but_cannot_save():
    user = SimpleNamespace(id=USER, is_active=True, role=SimpleNamespace(role_name="Marketing User"))
    db = MagicMock()
    db.scalars.return_value.all.return_value = []
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db
    try:
        client = TestClient(app)
        assert client.get("/api/v1/help-pages").status_code == 200
        assert client.get("/api/v1/help-faqs").status_code == 200
        question = {"question": "Q", "answer": "A", "audience": "EVERYONE", "screens": ["insights"]}
        for method, url, body in (
            ("put", "/api/v1/help-pages/insights", {"title": "T", "purpose": "P"}),
            ("put", "/api/v1/help-pages/insights/question-order", {"question_order": []}),
            ("post", "/api/v1/help-faqs", question),
            ("put", f"/api/v1/help-faqs/{uuid.uuid4()}", question),
        ):
            assert getattr(client, method)(url, json=body).status_code == 403, url
        db.add.assert_not_called()
    finally:
        app.dependency_overrides.clear()


ADMIN_ONLY = [
    "auditLog",
    "brandTargetTracking",
    "catalogAdmin",
    "helpPages",
    "marginReport",
    "popup_whyThisChangeProducts",
    "rateCustomers",
    "territories",
    "users",
]


@pytest.mark.parametrize(
    "role, sent",
    [
        ("Admin", ["catalog", *ADMIN_ONLY]),
        ("General Manager", ["catalog", *ADMIN_ONLY]),
        ("SBU Manager", ["catalog"]),
        ("Area Manager", ["catalog"]),
        ("Sales Staff", ["catalog"]),
        ("Marketing User", []),
    ],
)
def test_admin_screen_help_sent_only_to_admin_and_gm(role, sent):
    service, repo = _service()
    repo.list_all.return_value = [HelpPage(view_id=v) for v in ["catalog", *ADMIN_ONLY]]
    assert [p.view_id for p in service.list_pages(role)] == sent


def test_19_texts_loaded():
    assert len(PAGES) == 19
    assert len({p["view_id"] for p in PAGES}) == 19


def test_29_agreed_texts_cover_the_first_19():
    assert len({p["view_id"] for p in AGREED}) == len(AGREED) == 29
    assert {p["view_id"] for p in PAGES} <= {p["view_id"] for p in AGREED}


def test_0080_brings_the_total_to_38():
    first = {p["view_id"] for p in AGREED}
    more = {p["view_id"] for p in MORE}
    assert len(MORE) == len(more) == 11
    assert more & first == {"insights", "helpPages"}  # Basheer's corrections
    assert len(first | more) == 38


@pytest.mark.parametrize("loaded", PAGES + AGREED + MORE, ids=[p["view_id"] for p in PAGES + AGREED + MORE])
def test_every_loaded_text_can_be_saved_again_unchanged(loaded):
    view_id = loaded["view_id"]
    purpose, questions = COPY.split_sections(view_id, loaded["sections"])
    audience = "ADMIN_GM" if view_id in COPY._ADMIN_ONLY_VIEW_IDS else "EVERYONE"
    faqs = [_faq(q["heading"], screens=[view_id]) for q in questions]
    service, _ = _service(faqs=faqs)
    page = service.save_page(
        view_id,
        _data(title=loaded["title"], purpose=purpose, manager_note=loaded["manager_note"]),
        user_id=USER,
        role_name="Admin",
    )
    assert (page.title, page.purpose, page.manager_note) == (loaded["title"], purpose, loaded["manager_note"])
    for q in questions:
        data = _question(question=q["heading"], answer=q["body"], audience=audience, screens=[view_id])
        service, _ = _service(_page(view_id=view_id))
        saved = _save_faq(service, data)
        assert (saved.question, saved.answer) == (q["heading"], q["body"])


def test_no_working_note_was_loaded():
    everything = str(PAGES + AGREED + MORE)
    for note in ("Manual checked", "Sources (", "(Added 2026", "Removing NPS Score"):
        assert note not in everything


def test_marketing_user_gets_their_own_screens_only():
    service, repo = _service()
    repo.list_all.return_value = [HelpPage(view_id=v) for v in ["catalog", "marketingLeads", "trainingVideos"]]
    assert [p.view_id for p in service.list_pages("Marketing User")] == ["marketingLeads", "trainingVideos"]


def _faq(question, audience="EVERYONE", screens=("catalog",), **flags) -> HelpFaq:
    return HelpFaq(
        id=uuid.uuid4(),
        question=question,
        answer="A",
        audience=audience,
        screens=list(screens),
        is_common_task=flags.get("common", False),
        is_hidden=flags.get("hidden", False),
    )


FAQS = [
    _faq("everyone"),
    _faq("managers", "MANAGERS"),
    _faq("admin", "ADMIN_GM", ["users"]),
    _faq("hidden", hidden=True),
    _faq("marketing", screens=["marketingLeads", "catalog"]),
    _faq("shared", screens=["users", "catalog"]),
    _faq("admin screen, everyone", screens=["users"]),
    _faq("task", screens=["users"], common=True),
]


def _sent(role):
    service, repo = _service()
    repo.list_faqs.return_value = FAQS
    return {f.question: f.screens for f in service.list_faqs(role)}


@pytest.mark.parametrize("role", ["Admin", "General Manager"])
def test_admin_and_gm_get_every_question(role):
    assert list(_sent(role)) == [f.question for f in FAQS]


@pytest.mark.parametrize(
    "role, sent",
    [
        ("SBU Manager", ["everyone", "managers", "marketing", "shared", "task"]),
        ("Area Manager", ["everyone", "managers", "marketing", "shared", "task"]),
        ("Sales Staff", ["everyone", "marketing", "shared", "task"]),
        ("Marketing User", ["marketing"]),
    ],
)
def test_questions_by_role(role, sent):
    assert list(_sent(role)) == sent


def test_screens_the_role_cannot_open_are_left_out():
    assert _sent("Sales Staff")["shared"] == ["catalog"]
    assert _sent("Marketing User")["marketing"] == ["marketingLeads"]
    assert FAQS[5].screens == ["users", "catalog"]  # the stored row is untouched


@pytest.mark.parametrize("loaded", PAGES + AGREED + MORE, ids=[p["view_id"] for p in PAGES + AGREED + MORE])
def test_copy_keeps_every_text(loaded):
    view_id, sections = loaded["view_id"], loaded["sections"]
    purpose, questions = COPY.split_sections(view_id, sections)
    first = [] if purpose is None else [{"heading": COPY.purpose_heading(view_id), "body": purpose}]
    assert first + questions == sections
    assert all(len(q["heading"]) <= 100 for q in questions)


def test_copy_marks_the_same_screens_admin_only_as_the_service():
    assert set(ADMIN_ONLY) == COPY._ADMIN_ONLY_VIEW_IDS


def test_audit_log_shows_a_question_order_as_titles():
    first, second = uuid.uuid4(), uuid.uuid4()
    names = {HelpFaq: {first: "How do I start?", second: "Who sees this?"}}
    data = {"question_order": [str(second), str(first)]}
    shown = AuditLogRepository._diff_display("help_page", data, names)
    assert shown == {"question_order": "1. Who sees this?\n2. How do I start?"}


def test_a_hidden_question_creates_no_page():
    service, repo = _service()
    _save_faq(service, _question(new_page_titles={"insights": "Insights — Help"}, is_hidden=True))
    assert [type(c.args[0]) for c in repo.create.call_args_list] == [HelpFaq]


def test_a_common_task_creates_its_screens_page_for_related_questions():
    service, repo = _service()
    _save_faq(service, _question(new_page_titles={"insights": "Insights — Help"}, is_common_task=True))
    assert repo.create.call_args_list[0].args[0].view_id == "insights"
