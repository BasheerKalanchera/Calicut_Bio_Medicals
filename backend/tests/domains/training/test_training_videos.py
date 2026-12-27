"""Training Videos plan, step 2: each login type gets only its own videos."""

import uuid
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.domains.organization.models import UserProfile
from app.domains.training.videos import VIDEOS
from app.main import app

SALES_STAFF_KEYS = [
    "your-quarter-target",
    "plan-your-quarter",
    "my-work-sales-staff",
    "review-your-quarter",
]
ALL_KEYS = [
    "your-quarter-target",
    "plan-your-quarter",
    "managers-own-plan",
    "my-work-sales-staff",
    "my-work-manager",
    "review-your-quarter",
    "review-team-quarter",
]


@pytest.fixture(autouse=True)
def _clear_overrides():
    yield
    app.dependency_overrides.clear()


def _get_as(role_name: str):
    user = MagicMock(spec=UserProfile)
    user.id = uuid.uuid4()
    user.is_active = True
    user.role = MagicMock(role_name=role_name)
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: MagicMock()
    return TestClient(app).get("/api/v1/training-videos")


@pytest.mark.parametrize(
    ("role", "keys"),
    [
        ("Sales Staff", SALES_STAFF_KEYS),
        ("Area Manager", ALL_KEYS),
        ("SBU Manager", ALL_KEYS),
        ("General Manager", ALL_KEYS),
        ("Admin", ALL_KEYS),
        ("Some New Role", []),
    ],
)
def test_each_role_gets_only_its_videos(role, keys):
    response = _get_as(role)

    assert response.status_code == 200
    assert [v["key"] for v in response.json()["data"]] == keys


def test_marketing_user_is_refused():
    assert _get_as("Marketing User").status_code == 403


def test_signed_out_is_refused():
    assert TestClient(app).get("/api/v1/training-videos").status_code == 401


def test_each_video_sits_in_its_audience_folder():
    for video in VIDEOS:
        folder, name = video.path.split("/")
        assert folder == video.audience.value
        assert name == f"{video.key}.mp4"
    assert len({v.key for v in VIDEOS}) == len(VIDEOS)
