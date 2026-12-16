"""GET /planning/targets/brand-rollups refuses a badly formed quarter: Won by brand
turns the quarter into dates, so bad text must not reach it."""

import uuid
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.domains.organization.models import UserProfile
from app.main import app


@pytest.mark.parametrize("period", ["abc", "2026-Q5"])
def test_a_badly_formed_quarter_is_refused(client: TestClient, period):
    app.dependency_overrides[get_current_user] = lambda: MagicMock(spec=UserProfile)
    app.dependency_overrides[get_db] = lambda: MagicMock()
    try:
        response = client.get(
            "/api/v1/planning/targets/brand-rollups",
            params={"brand_ids": str(uuid.uuid4()), "planning_period": period},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
