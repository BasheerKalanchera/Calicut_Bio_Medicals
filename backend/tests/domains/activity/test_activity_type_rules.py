"""
The checks that read activity_type_ref
(docs/Activity-Type-Table-Implementation-Plan.md). The table is stood in for
by the rows migration 0070 seeds (tests/activity_types.py).
"""

import pytest

from app.core.exceptions import BusinessRuleViolation
from app.domains.activity.schemas import ActivityCreate, ReminderUpdate
from app.domains.activity.service import ActivityService, ReminderService
from app.domains.reference.models import ActivityTypeRef
from tests.activity_types import activity_types
from tests.domains.activity.test_activity_service import (
    ACCOUNT_ID,
    ACTOR_ID,
    NOW,
    OPP_ID,
    REMINDER_ID,
    _closing_data,
    _make_activity,
    _make_activity_repo,
    _make_notification_service,
    _make_reminder,
    _make_reminder_repo,
)

_SALES_DEVELOPMENT = {
    "CONFERENCE_EXPO", "OEM_PRODUCT_TRAINING", "CERTIFICATION",
    "SALES_TRAINING", "SEMINAR_TRADE_SHOW", "OTHER_DEVELOPMENT",
}
_NEEDS_NEXT_ACTION = {"VISIT", "CALL", "EMAIL", "MEETING", "NOTE"}
_NO_NEXT_ACTION = sorted(_SALES_DEVELOPMENT | {"MANAGER_NOTE", "RELATIONSHIP_SUPPORT"})


def _data(**overrides) -> ActivityCreate:
    fields = dict(
        account_id=ACCOUNT_ID,
        activity_type="VISIT",
        activity_date=NOW,
        notes="Met the HOD",
        next_action_text="Follow up next week",
        next_action_due_date=NOW,
    )
    fields.update(overrides)
    return ActivityCreate(**fields)


def _service(types: dict | None = None):
    repo = _make_activity_repo()
    if types is not None:
        repo.get_activity_type.side_effect = types.get
    repo.create.side_effect = lambda a: a
    return ActivityService(repo, _make_reminder_repo(), _make_notification_service()), repo


class TestSeededRows:
    def test_table_answers_match_the_lists_the_code_held_before(self):
        types = activity_types()
        assert len(types) == 13
        assert {c for c, t in types.items() if t.needs_next_action} == _NEEDS_NEXT_ACTION
        assert {c for c, t in types.items() if not t.needs_account} == _SALES_DEVELOPMENT
        assert {c for c, t in types.items() if t.needs_outcome_notes} == _SALES_DEVELOPMENT
        assert {c for c, t in types.items() if t.counts_as_contact} == {"VISIT", "CALL", "MEETING", "EMAIL"}


class TestLogActivity:
    @pytest.mark.parametrize(
        ("overrides", "message"),
        [
            ({"next_action_text": None}, "Next Action is required to log this activity."),
            (
                {"activity_type": "CALL", "next_action_due_date": None},
                "Next Action Due Date is required to log this activity.",
            ),
            ({"account_id": None}, "Account is required to log this activity."),
            (
                {
                    "activity_type": "RELATIONSHIP_SUPPORT",
                    "account_id": None,
                    "opportunity_id": OPP_ID,
                },
                "Account is required to log this activity.",
            ),
            (
                {"activity_type": "CONFERENCE_EXPO", "account_id": None},
                "Outcome/Learning is required to log this activity.",
            ),
            ({"activity_type": "SITE_SURVEY"}, "This activity type does not exist."),
            (
                # BR-ACT-10
                {"activity_type": "RELATIONSHIP_SUPPORT"},
                "Related Opportunity is required for Relationship Support.",
            ),
        ],
    )
    def test_refused_and_nothing_saved(self, overrides, message):
        svc, repo = _service()

        with pytest.raises(BusinessRuleViolation) as exc:
            svc.log_activity(_data(**overrides), created_by=ACTOR_ID, role_name="Admin")

        assert str(exc.value) == message
        repo.create.assert_not_called()

    def test_a_type_added_to_the_table_is_checked_without_a_code_change(self):
        types = activity_types()
        types["SITE_SURVEY"] = ActivityTypeRef(
            code="SITE_SURVEY", label="Site Survey", sort_order=14, counts_as_contact=True,
            needs_next_action=True, needs_account=True, opportunity_rule="OPTIONAL",
            needs_outcome_notes=False, is_active=True,
        )
        svc, repo = _service(types)

        with pytest.raises(BusinessRuleViolation, match="Next Action is required"):
            svc.log_activity(
                _data(activity_type="SITE_SURVEY", next_action_text=None),
                created_by=ACTOR_ID,
                role_name="Admin",
            )
        svc.log_activity(_data(activity_type="SITE_SURVEY"), created_by=ACTOR_ID, role_name="Admin")

        assert repo.create.call_args.args[0].activity_type == "SITE_SURVEY"


class TestSwitchedOffType:
    """D19: a type switched off in the table takes no new activity."""

    _MESSAGE = "This activity type is no longer available."

    def _types(self) -> dict:
        types = activity_types()
        types["VISIT"].is_active = False
        return types

    def test_log_activity_refused_and_nothing_saved(self):
        svc, repo = _service(self._types())

        with pytest.raises(BusinessRuleViolation) as exc:
            svc.log_activity(_data(activity_type="VISIT"), created_by=ACTOR_ID, role_name="Admin")

        assert str(exc.value) == self._MESSAGE
        repo.create.assert_not_called()

    def test_first_activity_refused(self):
        svc, _ = _service(self._types())
        with pytest.raises(BusinessRuleViolation) as exc:
            svc.check_first_activity_type("VISIT")
        assert str(exc.value) == self._MESSAGE

    def test_change_note_refused(self):
        svc, _ = _service(self._types())
        with pytest.raises(BusinessRuleViolation) as exc:
            svc.check_change_note_type("VISIT")
        assert str(exc.value) == self._MESSAGE

    def test_closing_a_next_action_refused(self):
        repo = _make_reminder_repo()
        activity_repo = _make_activity_repo()
        activity_repo.get_activity_type.side_effect = self._types().get
        svc = ReminderService(repository=repo, activity_repository=activity_repo)
        data = ReminderUpdate(**_closing_data(activity_type="VISIT"))

        with pytest.raises(BusinessRuleViolation) as exc:
            svc.patch_reminder(REMINDER_ID, data, updated_by=ACTOR_ID)

        assert str(exc.value) == self._MESSAGE
        repo.update.assert_not_called()
        activity_repo.create.assert_not_called()

    def test_other_types_still_accepted(self):
        svc, repo = _service(self._types())
        svc.log_activity(_data(activity_type="CALL"), created_by=ACTOR_ID, role_name="Admin")
        assert repo.create.call_args.args[0].activity_type == "CALL"


class TestClosingType:
    def _close(self, activity_type: str):
        repo = _make_reminder_repo()
        activity_repo = _make_activity_repo()
        svc = ReminderService(repository=repo, activity_repository=activity_repo)
        data = ReminderUpdate(**_closing_data(activity_type=activity_type))
        with pytest.raises(BusinessRuleViolation) as exc:
            svc.patch_reminder(REMINDER_ID, data, updated_by=ACTOR_ID)
        repo.update.assert_not_called()
        activity_repo.create.assert_not_called()
        return str(exc.value)

    @pytest.mark.parametrize("activity_type", _NO_NEXT_ACTION)
    def test_type_without_a_next_action_cannot_close_one(self, activity_type):
        # BR-ACT-05 (extended by BR-ACT-09 and BR-ACT-10).
        assert self._close(activity_type) == f"{activity_type} is not a valid closing activity type."

    def test_unknown_type_refused(self):
        assert self._close("SITE_SURVEY") == "This activity type does not exist."


class TestOpportunityRequiredType:
    """D18: a type added to the table with the Opportunity answer "REQUIRED"."""

    def _types(self) -> dict:
        types = activity_types()
        types["DEMO_FOLLOW_UP"] = ActivityTypeRef(
            code="DEMO_FOLLOW_UP", label="Demo Follow-up", sort_order=14, counts_as_contact=True,
            needs_next_action=True, needs_account=True, opportunity_rule="REQUIRED",
            needs_outcome_notes=False, is_active=True,
        )
        return types

    def _closing(self, opportunity_id):
        repo = _make_reminder_repo()
        repo.get_by_id.return_value = _make_reminder(
            activity=_make_activity(opportunity_id=opportunity_id)
        )
        activity_repo = _make_activity_repo()
        activity_repo.get_activity_type.side_effect = self._types().get
        svc = ReminderService(repository=repo, activity_repository=activity_repo)
        data = ReminderUpdate(**_closing_data(activity_type="DEMO_FOLLOW_UP"))
        return svc, data, repo, activity_repo

    def test_logging_without_an_opportunity_refused(self):
        svc, repo = _service(self._types())

        with pytest.raises(BusinessRuleViolation) as exc:
            svc.log_activity(
                _data(activity_type="DEMO_FOLLOW_UP"), created_by=ACTOR_ID, role_name="Admin"
            )

        assert str(exc.value) == "Related Opportunity is required for Demo Follow-up."
        repo.create.assert_not_called()

    def test_logging_with_an_opportunity_saved(self):
        svc, repo = _service(self._types())

        svc.log_activity(
            _data(activity_type="DEMO_FOLLOW_UP", opportunity_id=OPP_ID),
            created_by=ACTOR_ID,
            role_name="Admin",
        )

        repo.create.assert_called_once()

    def test_cannot_close_a_next_action_that_has_no_opportunity(self):
        svc, data, repo, activity_repo = self._closing(None)

        with pytest.raises(BusinessRuleViolation) as exc:
            svc.patch_reminder(REMINDER_ID, data, updated_by=ACTOR_ID)

        assert str(exc.value) == "Related Opportunity is required for Demo Follow-up."
        repo.update.assert_not_called()
        activity_repo.create.assert_not_called()

    def test_closes_a_next_action_on_an_opportunity(self):
        svc, data, _, activity_repo = self._closing(OPP_ID)

        svc.patch_reminder(REMINDER_ID, data, updated_by=ACTOR_ID)

        assert activity_repo.create.call_args.args[0].opportunity_id == OPP_ID


class TestFirstActivityType:
    @pytest.mark.parametrize("activity_type", sorted(_NEEDS_NEXT_ACTION))
    def test_types_with_a_next_action_allowed(self, activity_type):
        svc, _ = _service()
        svc.check_first_activity_type(activity_type)

    @pytest.mark.parametrize("activity_type", _NO_NEXT_ACTION)
    def test_other_types_refused(self, activity_type):
        # BR-OP-21
        svc, _ = _service()
        with pytest.raises(BusinessRuleViolation) as exc:
            svc.check_first_activity_type(activity_type)
        assert str(exc.value) == "This activity type cannot be the first activity of a new lead."

    def test_unknown_type_refused(self):
        svc, _ = _service()
        with pytest.raises(BusinessRuleViolation, match="does not exist"):
            svc.check_first_activity_type("SITE_SURVEY")


class TestChangeNoteType:
    @pytest.mark.parametrize("activity_type", sorted(_NEEDS_NEXT_ACTION))
    def test_types_with_a_next_action_allowed(self, activity_type):
        svc, _ = _service()
        svc.check_change_note_type(activity_type)

    @pytest.mark.parametrize("activity_type", _NO_NEXT_ACTION)
    def test_other_types_refused(self, activity_type):
        # BR-OP-22
        svc, _ = _service()
        with pytest.raises(BusinessRuleViolation) as exc:
            svc.check_change_note_type(activity_type)
        assert str(exc.value) == f"{activity_type} is not a valid type for a stage or status change note."

    def test_unknown_type_refused(self):
        svc, _ = _service()
        with pytest.raises(BusinessRuleViolation, match="does not exist"):
            svc.check_change_note_type("SITE_SURVEY")
