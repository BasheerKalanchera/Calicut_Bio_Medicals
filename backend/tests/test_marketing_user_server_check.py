"""
Marketing User access plan, step 2 (D6): a Marketing User reaches only Marketing
data. The check is a server dependency on each router group (main.py).

Open to a Marketing User: health, auth, marketing-leads, notifications, the help
texts, and the five read-only lists the New Marketing Lead form reads. Everything else answers
"not allowed" (403). Other roles are untouched.
"""

import uuid
from unittest.mock import MagicMock

import pytest
from fastapi import Request
from fastapi.testclient import TestClient

from app.api.dependencies import (
    API_PREFIX,
    MARKETING_USER_ALLOWED_GETS,
    block_marketing_user,
    block_marketing_user_except_lead_form_lists,
    get_current_user,
)
from app.core.exceptions import AuthorizationError
from app.db.session import get_db
from app.domains.organization.models import UserProfile
from app.main import app

OPEN_PREFIXES = (
    f"{API_PREFIX}/health",
    f"{API_PREFIX}/version",
    f"{API_PREFIX}/auth",
    f"{API_PREFIX}/marketing-leads",
    f"{API_PREFIX}/notifications",
    f"{API_PREFIX}/help-pages",
    f"{API_PREFIX}/help-faqs",
)

REFUSAL = "A Marketing User can only use Marketing Leads."


def _user(role_name: str) -> MagicMock:
    user = MagicMock(spec=UserProfile)
    user.id = uuid.uuid4()
    user.is_active = True
    role = MagicMock()
    role.role_name = role_name
    user.role = role
    return user


def _request(method: str, path: str) -> Request:
    return Request({"type": "http", "method": method, "path": path, "headers": []})


def _as(role_name: str, mock_db: MagicMock | None = None) -> None:
    user = _user(role_name)
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: mock_db or MagicMock()


@pytest.fixture(autouse=True)
def _clear_overrides():
    yield
    app.dependency_overrides.clear()


def _api_routes() -> list[tuple[str, str]]:
    """Every (method, path) the server answers, read from the OpenAPI list
    (FastAPI keeps included routers nested, so app.routes is not a flat list)."""
    return [
        (method.upper(), path)
        for path, methods in app.openapi()["paths"].items()
        if path.startswith(API_PREFIX)
        for method in methods
        if method.upper() in {"GET", "POST", "PATCH", "PUT", "DELETE"}
    ]


def _is_open(path: str) -> bool:
    return path.startswith(OPEN_PREFIXES)


def _concrete(path: str) -> str:
    out = path
    while "{" in out:
        start, end = out.index("{"), out.index("}")
        out = out[:start] + str(uuid.uuid4()) + out[end + 1 :]
    return out


# ---------------------------------------------------------------------------
# A Marketing User gets "not allowed" on every other address
# ---------------------------------------------------------------------------

class TestMarketingUserRefusedEverywhereElse:
    def test_the_address_list_is_not_empty(self):
        assert len(_api_routes()) > 100

    def test_every_other_address_answers_403(self):
        # Also the guard against a router added later with no decision: it
        # would answer something other than 403 here and fail this test until
        # it is given `closed` or `lists_only` in main.py._register_routers
        # (or is added to OPEN_PREFIXES on purpose).
        _as("Marketing User")
        client = TestClient(app)
        wrongly_open = []
        for method, path in _api_routes():
            if _is_open(path):
                continue
            if method == "GET" and path.removeprefix(API_PREFIX) in MARKETING_USER_ALLOWED_GETS:
                continue
            response = client.request(method, _concrete(path), json={})
            if response.status_code != 403:
                wrongly_open.append(f"{method} {path} -> {response.status_code}")
        assert wrongly_open == []

    def test_refusal_message_is_plain(self):
        _as("Marketing User")
        response = TestClient(app).get("/api/v1/opportunities/pipeline")
        assert response.status_code == 403
        assert response.json()["message"] == REFUSAL

    @pytest.mark.parametrize(
        ("method", "path"),
        [
            ("GET", "/api/v1/master-data/stages"),
            ("GET", "/api/v1/master-data/activity-types"),
            ("GET", "/api/v1/master-data/zones"),
            ("GET", "/api/v1/master-data/roles"),
            ("POST", "/api/v1/accounts"),
            ("GET", f"/api/v1/accounts/{uuid.uuid4()}"),
            ("POST", "/api/v1/products"),
            ("POST", "/api/v1/users"),
            ("PATCH", f"/api/v1/users/{uuid.uuid4()}"),
            ("GET", f"/api/v1/users/{uuid.uuid4()}/blast-radius"),
            ("GET", "/api/v1/reporting/pipeline-summary"),
        ],
    )
    def test_named_addresses_refused(self, method, path):
        _as("Marketing User")
        response = TestClient(app).request(method, path, json={})
        assert response.status_code == 403


# ---------------------------------------------------------------------------
# ...and still works on the allowed ones
# ---------------------------------------------------------------------------

class TestMarketingUserKeepsTheirOwn:
    @pytest.mark.parametrize("path", sorted(MARKETING_USER_ALLOWED_GETS))
    def test_lead_form_lists_pass_the_check(self, path):
        block_marketing_user_except_lead_form_lists(_request("GET", f"{API_PREFIX}{path}"), _user("Marketing User"))

    def test_trailing_slash_still_matches(self):
        block_marketing_user_except_lead_form_lists(_request("GET", f"{API_PREFIX}/users/"), _user("Marketing User"))

    def test_lead_form_list_is_served_end_to_end(self):
        mock_db = MagicMock()
        mock_db.scalars.return_value.all.return_value = []
        _as("Marketing User", mock_db)

        response = TestClient(app).get("/api/v1/master-data/sbus")

        assert response.status_code == 200

    @pytest.mark.parametrize("method", ["POST", "PATCH", "PUT", "DELETE"])
    def test_lead_form_list_addresses_are_read_only(self, method):
        with pytest.raises(AuthorizationError):
            block_marketing_user_except_lead_form_lists(
                _request(method, f"{API_PREFIX}/accounts"), _user("Marketing User")
            )

    def test_open_groups_are_not_refused(self):
        # Not 403: the check isn't on these groups. Marketing-leads and
        # notifications need their own data, so only the check is asserted.
        _as("Marketing User")
        client = TestClient(app)
        for path in ("/api/v1/health", "/api/v1/version"):
            assert client.get(path).status_code == 200


# ---------------------------------------------------------------------------
# Nothing changes for any other role
# ---------------------------------------------------------------------------

class TestOtherRolesUntouched:
    @pytest.mark.parametrize(
        "role", ["Admin", "General Manager", "SBU Manager", "Area Manager", "Sales Executive"]
    )
    def test_block_marketing_user_lets_other_roles_through(self, role):
        block_marketing_user(_user(role))

    @pytest.mark.parametrize(
        "role", ["Admin", "General Manager", "SBU Manager", "Area Manager", "Sales Executive"]
    )
    def test_lists_only_check_lets_other_roles_through_anywhere(self, role):
        block_marketing_user_except_lead_form_lists(_request("POST", f"{API_PREFIX}/accounts"), _user(role))

    def test_admin_still_served_master_data(self):
        mock_db = MagicMock()
        mock_db.scalars.return_value.all.return_value = []
        _as("Admin", mock_db)

        response = TestClient(app).get("/api/v1/master-data/stages")

        assert response.status_code == 200

    def test_unauthenticated_still_401_before_the_role_check(self):
        response = TestClient(app).get("/api/v1/accounts")
        assert response.status_code == 401
