"""
Help pages: who may save (D1), what is refused (D8), create then change, the
Audit Log label (D7) and the texts loaded by migrations 0078, 0079 and 0080 (D9). Repository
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
from app.core.exceptions import AuthorizationError, ConflictError, ValidationError
from app.db.session import get_db
from app.domains.audit.repository import _TABLE_SPECS, AuditLogRepository
from app.domains.help.models import HelpPage
from app.domains.help.repository import HelpPageRepository
from app.domains.help.schemas import HelpPageSave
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


def _service(existing: HelpPage | None = None) -> tuple[HelpPageService, MagicMock]:
    repo = MagicMock(spec=HelpPageRepository)
    repo.get_by_view_id.return_value = existing
    repo.create.side_effect = lambda page: page
    return HelpPageService(repo), repo


def _data(sections=None, title="Pipeline — Help", manager_note=None) -> HelpPageSave:
    if sections is None:
        sections = [("What this page is for", "Text")]
    return HelpPageSave(
        title=title, sections=[{"heading": h, "body": b} for h, b in sections], manager_note=manager_note
    )


def _save(service: HelpPageService, data: HelpPageSave, role: str = "Admin") -> HelpPage:
    return service.save_page("insights", data, user_id=USER, role_name=role)


@pytest.mark.parametrize("role", ["Admin", "General Manager"])
def test_admin_and_gm_save(role):
    service, repo = _service()
    page = _save(service, _data(), role)
    repo.create.assert_called_once()
    assert (page.view_id, page.created_by, page.updated_by) == ("insights", USER, USER)


@pytest.mark.parametrize("role", ["SBU Manager", "Area Manager", "Sales Staff", "Marketing User"])
def test_other_roles_refused(role):
    service, repo = _service()
    with pytest.raises(AuthorizationError):
        _save(service, _data(), role)
    repo.create.assert_not_called()


@pytest.mark.parametrize("sections", [[], [("", "")], [("Heading only", "  ")]])
def test_no_complete_section_refused(sections):
    service, _ = _service()
    with pytest.raises(ValidationError) as refused:
        _save(service, _data(sections))
    assert refused.value.message == NOTHING_TO_SAVE


@pytest.mark.parametrize("half", [("Heading only", ""), ("", "Text only")])
def test_half_filled_section_refused_by_number(half):
    service, _ = _service()
    with pytest.raises(ValidationError) as refused:
        _save(service, _data([("One", "Text"), half]))
    assert refused.value.message.startswith("Section 2 needs both a heading and some text.")


def test_wholly_empty_section_is_dropped():
    service, _ = _service()
    page = _save(service, _data([("One", "Text"), ("", "")], manager_note="   "))
    assert page.sections == [{"heading": "One", "body": "Text"}]
    assert page.manager_note is None


@pytest.mark.parametrize(
    "data",
    [
        _data(title=" "),
        _data(title="t" * 101),
        _data([("h" * 101, "Text")]),
        _data([("Heading", "b" * 2001)]),
        _data(manager_note="m" * 2001),
        _data([("Heading", "Text")] * 21),
    ],
)
def test_limits_refused(data):
    service, repo = _service()
    with pytest.raises(ValidationError):
        _save(service, data)
    repo.create.assert_not_called()


def test_second_save_changes_the_same_row():
    existing = HelpPage(view_id="insights", title="Old", sections=[], manager_note=None)
    service, repo = _service(existing)
    page = _save(service, _data())
    assert page is existing
    assert (page.title, page.updated_by) == ("Pipeline — Help", USER)
    repo.create.assert_not_called()
    repo.update.assert_called_once_with(existing)


def test_unchanged_save_writes_nothing():
    existing = HelpPage(
        view_id="insights",
        title="Pipeline — Help",
        sections=[{"heading": "What this page is for", "body": "Text"}],
        manager_note=None,
    )
    service, repo = _service(existing)
    _save(service, _data())
    repo.update.assert_not_called()


def test_two_first_saves_at_once_give_a_readable_message():
    service, repo = _service()
    repo.create.side_effect = IntegrityError("insert", {}, Exception("duplicate key"))
    with pytest.raises(ConflictError) as refused:
        _save(service, _data())
    assert refused.value.message.startswith("Someone else has just saved help for this screen.")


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
        body = {"title": "T", "sections": [{"heading": "H", "body": "B"}]}
        assert client.put("/api/v1/help-pages/insights", json=body).status_code == 403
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
        ("Marketing User", ["catalog"]),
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
    service, _ = _service()
    data = HelpPageSave(**{k: loaded[k] for k in ("title", "sections", "manager_note")})
    page = _save(service, data)
    assert (page.title, page.sections, page.manager_note) == (
        loaded["title"],
        loaded["sections"],
        loaded["manager_note"],
    )


def test_no_working_note_was_loaded():
    everything = str(PAGES + AGREED + MORE)
    for note in ("Manual checked", "Sources (", "(Added 2026", "Removing NPS Score"):
        assert note not in everything
