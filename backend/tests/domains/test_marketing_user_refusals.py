"""
Marketing User access plan, step 1 (D2-D4): the server refuses a Marketing User
as an Opportunity owner, split partner, next-action person, referring colleague,
project owner or gate-override approver.

Repositories are mocked -- no DB. A changed value is refused; a value already
stored and merely resent on save (the Edit pop-up does this) is not.
"""

import uuid
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import AuthorizationError, BusinessRuleViolation
from app.core.user_rules import MARKETING_USER_ROLE, refuse_marketing_user
from app.domains.activity.schemas import ActivityCreate, ReminderCreate
from app.domains.activity.service import ActivityService, ReminderService
from app.domains.opportunity.schemas import OpportunityUpdate, SplitCreate, SplitsBulkUpdate
from app.domains.project.repository import ProjectRepository
from app.domains.project.schemas import ProjectCreate, ProjectUpdate
from app.domains.project.service import ProjectService
from tests.domains.activity.test_activity_service import (
    ACTIVITY_ID,
    ACTOR_ID,
    NOW,
    _make_activity,
    _make_activity_repo,
    _make_notification_service,
    _make_reminder,
    _make_reminder_repo,
)
from tests.domains.opportunity.test_opportunity_service import (
    ACCOUNT_ID,
    OPP_ID,
    SBU_ID,
    USER_ID,
    _make_create_data,
    _make_opportunity,
    _make_repo,
    _make_service,
)

MARKETING_USER_ID = uuid.uuid4()
APPROVER_ID = uuid.uuid4()


def _roles(repo: MagicMock, mapping: dict[uuid.UUID, str]) -> None:
    """Make the repository's role lookup answer per person (others: Sales Executive)."""
    repo.get_user_role_name.side_effect = lambda user_id: mapping.get(user_id, "Sales Executive")


# ---------------------------------------------------------------------------
# The shared check
# ---------------------------------------------------------------------------

class TestRefuseMarketingUser:
    def test_marketing_user_refused_with_plain_message(self):
        with pytest.raises(BusinessRuleViolation, match="A Marketing User can't be the owner of an Opportunity"):
            refuse_marketing_user(MARKETING_USER_ROLE, "the owner of an Opportunity")

    @pytest.mark.parametrize("role", ["Sales Executive", "Area Manager", "General Manager", "Admin", None])
    def test_other_roles_and_unknown_user_pass(self, role):
        refuse_marketing_user(role, "the owner of an Opportunity")


# ---------------------------------------------------------------------------
# Opportunity: owner, referring colleague, gate-override approver
# ---------------------------------------------------------------------------

class TestOpportunityCreate:
    def test_marketing_user_as_owner_refused(self):
        repo = _make_repo()
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(BusinessRuleViolation, match="owner of an Opportunity"):
            _make_service(repo).create_opportunity(
                ACCOUNT_ID, _make_create_data(owner_id=MARKETING_USER_ID), created_by=USER_ID, sbu_id=SBU_ID
            )
        repo.create.assert_not_called()

    def test_marketing_user_as_referring_colleague_refused(self):
        repo = _make_repo()
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(BusinessRuleViolation, match="referred an Opportunity"):
            _make_service(repo).create_opportunity(
                ACCOUNT_ID,
                _make_create_data(referred_by_user_id=MARKETING_USER_ID),
                created_by=USER_ID,
                sbu_id=SBU_ID,
            )
        repo.create.assert_not_called()

    def test_sales_colleague_as_referrer_still_saves(self):
        repo = _make_repo()
        _roles(repo, {})
        colleague = uuid.uuid4()

        result = _make_service(repo).create_opportunity(
            ACCOUNT_ID, _make_create_data(referred_by_user_id=colleague), created_by=USER_ID, sbu_id=SBU_ID
        )

        assert result.referred_by_user_id == colleague

    def test_marketing_user_as_gate_override_approver_refused(self):
        # D4: already refused by BR-OP-14 (approver is the owner's Area Manager
        # or a General Manager) -- this pins it so a later change can't loosen it.
        repo = _make_repo()
        repo.get_owner_manager_id.return_value = MARKETING_USER_ID  # even if wrongly set as their manager
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(AuthorizationError, match="Area Manager"):
            _make_service(repo).create_opportunity(
                ACCOUNT_ID,
                _make_create_data(
                    gate_override_approver_id=MARKETING_USER_ID, gate_override_reason_id=uuid.uuid4()
                ),
                created_by=USER_ID,
                sbu_id=SBU_ID,
            )


class TestOpportunityUpdate:
    def test_changing_owner_to_marketing_user_refused(self):
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity(owner_id=USER_ID, referred_by_user_id=None)
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(BusinessRuleViolation, match="owner of an Opportunity"):
            _make_service(repo).update_opportunity(
                OPP_ID, OpportunityUpdate(owner_id=MARKETING_USER_ID), updated_by=USER_ID
            )
        repo.update.assert_not_called()

    def test_changing_referrer_to_marketing_user_refused(self):
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity(referred_by_user_id=None)
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(BusinessRuleViolation, match="referred an Opportunity"):
            _make_service(repo).update_opportunity(
                OPP_ID, OpportunityUpdate(referred_by_user_id=MARKETING_USER_ID), updated_by=USER_ID
            )
        repo.update.assert_not_called()

    def test_resent_marketing_referrer_already_stored_still_saves(self):
        # The one UAT record found on 2 Dec: the Edit pop-up resends the stored
        # referring colleague on every save, so an unchanged one must not block it.
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity(referred_by_user_id=MARKETING_USER_ID)
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        _make_service(repo).update_opportunity(
            OPP_ID,
            OpportunityUpdate(name="Renamed", referred_by_user_id=MARKETING_USER_ID),
            updated_by=USER_ID,
        )

        repo.update.assert_called_once()

    def test_resent_owner_unchanged_still_saves(self):
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity(owner_id=MARKETING_USER_ID)
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        _make_service(repo).update_opportunity(
            OPP_ID, OpportunityUpdate(name="Renamed", owner_id=MARKETING_USER_ID), updated_by=USER_ID
        )

        repo.update.assert_called_once()


class TestReplaceSplitsMarketingUser:
    def _call(self, repo, user_ids):
        n = len(user_ids)
        share = Decimal("100") / n
        data = SplitsBulkUpdate(splits=[SplitCreate(user_id=u, split_percentage=share) for u in user_ids])
        return _make_service(repo).replace_splits(
            OPP_ID, data, updated_by=USER_ID, role_name="Admin", user_sbu_id=SBU_ID
        )

    def test_new_marketing_user_partner_refused(self):
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity()
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        with pytest.raises(BusinessRuleViolation, match="revenue split partner"):
            self._call(repo, [USER_ID, MARKETING_USER_ID])
        repo.replace_splits.assert_not_called()

    def test_marketing_user_already_a_partner_stays_when_list_is_resaved(self):
        existing = MagicMock()
        existing.user_id = MARKETING_USER_ID
        repo = _make_repo()
        repo.get_for_update.return_value = _make_opportunity()
        repo.list_splits.return_value = [existing]
        _roles(repo, {MARKETING_USER_ID: MARKETING_USER_ROLE})

        self._call(repo, [MARKETING_USER_ID])

        repo.replace_splits.assert_called_once()


# ---------------------------------------------------------------------------
# Next-action person
# ---------------------------------------------------------------------------

class TestNextActionPerson:
    def _log(self, **overrides):
        activity_repo = _make_activity_repo()
        activity_repo.create.return_value = _make_activity(user_id=USER_ID)
        reminder_repo = _make_reminder_repo()
        reminder_repo.get_user_role_name.side_effect = lambda uid: (
            MARKETING_USER_ROLE if uid == MARKETING_USER_ID else "Sales Executive"
        )
        reminder_repo.create.return_value = _make_reminder()
        svc = ActivityService(
            repository=activity_repo,
            reminder_repository=reminder_repo,
            notification_service=_make_notification_service(),
        )
        data = ActivityCreate(
            account_id=ACCOUNT_ID,
            opportunity_id=None,
            project_id=None,
            user_id=None,
            activity_type="VISIT",
            activity_date=NOW,
            notes=None,
            next_action_text="Follow up next week",
            next_action_due_date=NOW,
            **overrides,
        )
        return svc, reminder_repo, data

    def test_next_action_for_marketing_user_refused_when_logging_activity(self):
        svc, reminder_repo, data = self._log(next_action_owner_id=MARKETING_USER_ID)

        with pytest.raises(BusinessRuleViolation, match="person a next action is for"):
            svc.log_activity(data, created_by=ACTOR_ID, role_name="Sales Executive")
        reminder_repo.create.assert_not_called()

    def test_next_action_for_sales_colleague_still_created(self):
        svc, reminder_repo, data = self._log(next_action_owner_id=uuid.uuid4())

        svc.log_activity(data, created_by=ACTOR_ID, role_name="Sales Executive")

        reminder_repo.create.assert_called_once()

    def test_create_reminder_for_marketing_user_refused(self):
        repo = _make_reminder_repo()
        repo.get_user_role_name.side_effect = lambda uid: (
            MARKETING_USER_ROLE if uid == MARKETING_USER_ID else "Sales Executive"
        )
        svc = ReminderService(repository=repo, activity_repository=_make_activity_repo())

        with pytest.raises(BusinessRuleViolation, match="person a next action is for"):
            svc.create_reminder(
                ReminderCreate(
                    activity_id=ACTIVITY_ID,
                    assigned_to_user_id=MARKETING_USER_ID,
                    due_date=NOW,
                    reminder_text="Call back",
                ),
                created_by=ACTOR_ID,
            )
        repo.create.assert_not_called()


# ---------------------------------------------------------------------------
# Project owner
# ---------------------------------------------------------------------------

def _project_repo(stored_owner: uuid.UUID | None = None) -> MagicMock:
    repo = MagicMock(spec=ProjectRepository)
    repo.get_user_role_name.side_effect = lambda uid: (
        MARKETING_USER_ROLE if uid == MARKETING_USER_ID else "Sales Executive"
    )
    repo.create.side_effect = lambda obj: obj
    repo.update.side_effect = lambda obj: obj
    if stored_owner is not None:
        project = MagicMock()
        project.owner_id = stored_owner
        repo.get_for_update.return_value = project
    return repo


class TestProjectOwner:
    def test_create_with_marketing_user_owner_refused(self):
        repo = _project_repo()

        with pytest.raises(BusinessRuleViolation, match="owner of a project"):
            ProjectService(repo).create_project(
                ACCOUNT_ID,
                ProjectCreate(name="Tender", owner_id=MARKETING_USER_ID, status_id=uuid.uuid4()),
                created_by=USER_ID,
            )
        repo.create.assert_not_called()

    def test_create_with_sales_owner_saves(self):
        repo = _project_repo()

        ProjectService(repo).create_project(
            ACCOUNT_ID,
            ProjectCreate(name="Tender", owner_id=USER_ID, status_id=uuid.uuid4()),
            created_by=USER_ID,
        )

        repo.create.assert_called_once()

    def test_changing_owner_to_marketing_user_refused(self):
        repo = _project_repo(stored_owner=USER_ID)

        with pytest.raises(BusinessRuleViolation, match="owner of a project"):
            ProjectService(repo).update_project(
                uuid.uuid4(), ProjectUpdate(owner_id=MARKETING_USER_ID), updated_by=USER_ID
            )
        repo.update.assert_not_called()

    def test_resent_owner_unchanged_still_saves(self):
        repo = _project_repo(stored_owner=MARKETING_USER_ID)

        ProjectService(repo).update_project(
            uuid.uuid4(), ProjectUpdate(name="Renamed", owner_id=MARKETING_USER_ID), updated_by=USER_ID
        )

        repo.update.assert_called_once()
