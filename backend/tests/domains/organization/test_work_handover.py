"""Hand Over Work (docs/Hand-Over-Work-Implementation-Plan.md, D1-D16):
service rules and the repository pieces that don't need a real database."""

import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock, call, patch

import pytest

from app.core.exceptions import AuthorizationError, BusinessRuleViolation, NotFoundError
from app.domains.notification.service import NotificationService
from app.domains.organization.models import UserProfile, WorkHandover
from app.domains.organization.repository import BlastRadius, UserRepository
from app.domains.organization.schemas import HandoverRequest
from app.domains.organization.service import UserService

IMAGING = uuid.uuid4()
CRITICAL_CARE = uuid.uuid4()
END_OF_TODAY = datetime(2026, 12, 3, 23, 59, 59, tzinfo=UTC)


def _user(role="Sales Staff", sbu_id=IMAGING, active=True, name="Person") -> MagicMock:
    user = MagicMock(spec=UserProfile)
    user.id = uuid.uuid4()
    user.display_name = name
    user.sbu_id = sbu_id
    user.is_active = active
    user.role = SimpleNamespace(role_name=role)
    return user


def _opportunity(name="Ultrasound for Ward 3", sbu_id=IMAGING):
    return SimpleNamespace(id=uuid.uuid4(), name=name, sbu_id=sbu_id)


def _project(name="New Wing"):
    return SimpleNamespace(id=uuid.uuid4(), name=name)


def _lead(label="Mission Hospital", sbu_id=IMAGING):
    return SimpleNamespace(id=uuid.uuid4(), label=label, sbu_id=sbu_id)


def _reminder(target_id, target_name="Mission Hospital", text="Call back", due=None):
    return SimpleNamespace(
        id=uuid.uuid4(),
        reminder_text=text,
        due_date=due or END_OF_TODAY - timedelta(days=2),
        target_id=target_id,
        target_name=target_name,
    )


class _Setup:
    """A service wired to a mocked repository, with a giver, a receiver and an actor."""

    def __init__(self, receiver=None, giver=None, actor_role="General Manager"):
        self.giver = giver or _user(name="Leaver")
        self.receiver = receiver or _user(name="Receiver")
        self.actor = _user(role=actor_role, sbu_id=None, name="Admin Person")
        self.repo = MagicMock(spec=UserRepository)
        users = {u.id: u for u in (self.giver, self.receiver, self.actor)}
        self.repo.get_by_id.side_effect = lambda uid: users.get(uid)
        self.repo.list_open_opportunities.return_value = []
        self.repo.list_open_projects.return_value = []
        self.repo.list_open_marketing_leads.return_value = []
        self.repo.list_open_reminders.return_value = []
        self.repo.list_others_opportunities_with_next_actions.return_value = []
        self.repo.open_reminder_places.return_value = set()
        self.repo.add_work_handover.side_effect = self._save
        self.notifications = MagicMock(spec=NotificationService)
        self.service = UserService(repository=self.repo, notification_service=self.notifications)

    @staticmethod
    def _save(record):
        record.id = uuid.uuid4()
        return record

    def run(self, role_name=None, **request):
        request.setdefault("to_user_id", self.receiver.id)
        with patch("app.domains.organization.service._end_of_today", return_value=END_OF_TODAY):
            return self.service.hand_over_work(
                self.giver.id,
                HandoverRequest(**request),
                actor_id=self.actor.id,
                role_name=role_name or self.actor.role.role_name,
            )

    def assert_nothing_written(self):
        self.repo.move_opportunities.assert_not_called()
        self.repo.move_projects.assert_not_called()
        self.repo.move_marketing_leads.assert_not_called()
        self.repo.move_reminders.assert_not_called()
        self.repo.add_work_handover.assert_not_called()
        self.notifications.notify_work_handed_over.assert_not_called()


class TestRefusals:
    def test_only_general_manager_and_admin_may_hand_over(self):
        s = _Setup()
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        with pytest.raises(AuthorizationError):
            s.run(role_name="Area Manager")
        s.assert_nothing_written()

    def test_admin_may_hand_over(self):
        s = _Setup(actor_role="Admin")
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        assert s.run().opportunity_count == 1

    def test_cannot_hand_over_to_oneself(self):
        s = _Setup()
        with pytest.raises(BusinessRuleViolation):
            s.run(to_user_id=s.giver.id)
        s.assert_nothing_written()

    def test_unknown_receiver(self):
        s = _Setup()
        with pytest.raises(NotFoundError):
            s.run(to_user_id=uuid.uuid4())

    def test_unknown_giver(self):
        s = _Setup()
        with pytest.raises(NotFoundError):
            s.service.hand_over_work(
                uuid.uuid4(), HandoverRequest(to_user_id=s.receiver.id), actor_id=s.actor.id, role_name="Admin"
            )

    def test_marketing_user_cannot_receive(self):
        s = _Setup(receiver=_user(role="Marketing User", sbu_id=None))
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        with pytest.raises(BusinessRuleViolation, match="Marketing User"):
            s.run()
        s.assert_nothing_written()

    def test_marketing_user_giver_has_nothing_to_hand_over(self):
        s = _Setup(giver=_user(role="Marketing User", sbu_id=None))
        with pytest.raises(BusinessRuleViolation, match="Marketing User"):
            s.run()
        s.assert_nothing_written()

    def test_inactive_receiver(self):
        s = _Setup(receiver=_user(active=False, name="Gone"))
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        with pytest.raises(BusinessRuleViolation, match="not an active user"):
            s.run()
        s.assert_nothing_written()

    def test_nothing_to_hand_over(self):
        s = _Setup()
        with pytest.raises(BusinessRuleViolation, match="nothing to hand over"):
            s.run()
        s.assert_nothing_written()


class TestSbuRule:
    def test_one_opportunity_in_another_sbu_stops_everything(self):
        s = _Setup()  # receiver is in Imaging
        s.repo.list_open_opportunities.return_value = [_opportunity(), _opportunity("Ventilator", CRITICAL_CARE)]
        s.repo.list_open_projects.return_value = [_project()]
        # D18: receiver, then the giver; no Opportunity names or counts.
        with pytest.raises(BusinessRuleViolation) as refused:
            s.run()
        assert refused.value.message == (
            "Receiver is in a different SBU from Leaver's work, so nothing was handed over."
        )
        s.assert_nothing_written()

    def test_marketing_lead_in_another_sbu_stops_everything(self):
        s = _Setup()
        s.repo.list_open_marketing_leads.return_value = [_lead(sbu_id=CRITICAL_CARE)]
        with pytest.raises(BusinessRuleViolation, match="different SBU"):
            s.run()
        s.assert_nothing_written()

    @pytest.mark.parametrize("role", ["General Manager", "Admin"])
    def test_general_manager_or_admin_receiver_takes_both_sbus(self, role):
        s = _Setup(receiver=_user(role=role, sbu_id=None))
        s.repo.list_open_opportunities.return_value = [_opportunity(), _opportunity("Ventilator", CRITICAL_CARE)]
        assert s.run().opportunity_count == 2

    def test_sbu_not_checked_when_opportunities_are_not_chosen(self):
        s = _Setup()
        s.repo.list_open_projects.return_value = [_project()]
        result = s.run(include_opportunities=False)
        assert result.project_count == 1
        s.repo.list_open_opportunities.assert_not_called()
        s.repo.list_others_opportunities_with_next_actions.assert_not_called()

    def test_someone_elses_opportunity_in_another_sbu_stops_everything(self):
        """The giver's next action on it would move, so the SBU rule covers it."""
        s = _Setup()
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        s.repo.list_others_opportunities_with_next_actions.return_value = [_opportunity("Ventilator", CRITICAL_CARE)]
        with pytest.raises(BusinessRuleViolation, match="different SBU"):
            s.run()
        s.assert_nothing_written()

    def test_giver_and_receiver_in_different_sbus_is_refused_whatever_is_ticked(self):
        """D19: a project and customer-level next actions carry no SBU, so the
        per-item check can't see them -- the people's SBUs are compared first."""
        s = _Setup(giver=_user(name="Leaver", sbu_id=IMAGING), receiver=_user(name="Receiver", sbu_id=CRITICAL_CARE))
        s.repo.list_open_projects.return_value = [_project()]
        with pytest.raises(BusinessRuleViolation) as refused:
            s.run(include_opportunities=False, include_marketing_leads=False)
        assert refused.value.message == (
            "Receiver is in a different SBU from Leaver's work, so nothing was handed over."
        )
        s.assert_nothing_written()

    def test_different_sbus_refused_even_with_only_customer_level_next_actions(self):
        s = _Setup(giver=_user(name="Leaver", sbu_id=IMAGING), receiver=_user(name="Receiver", sbu_id=CRITICAL_CARE))
        with pytest.raises(BusinessRuleViolation, match="different SBU"):
            s.run(include_opportunities=False, include_projects=False, include_marketing_leads=False)
        s.assert_nothing_written()

    @pytest.mark.parametrize("role", ["General Manager", "Admin"])
    def test_different_sbus_allowed_when_the_receiver_is_general_manager_or_admin(self, role):
        s = _Setup(giver=_user(sbu_id=IMAGING), receiver=_user(role=role, sbu_id=None))
        s.repo.list_open_projects.return_value = [_project()]
        assert s.run(include_opportunities=False, include_marketing_leads=False).project_count == 1

    def test_giver_with_no_sbu_keeps_the_per_item_check(self):
        """A General Manager or Admin giver has no SBU to compare: a project alone
        goes through, an Opportunity in another SBU is still refused."""
        s = _Setup(giver=_user(role="General Manager", sbu_id=None, name="Leaver"))
        s.repo.list_open_projects.return_value = [_project()]
        assert s.run(include_opportunities=False, include_marketing_leads=False).project_count == 1
        s.repo.list_open_opportunities.return_value = [_opportunity("Ventilator", CRITICAL_CARE)]
        with pytest.raises(BusinessRuleViolation, match="different SBU"):
            s.run()

    def test_someone_elses_opportunity_in_the_same_sbu_is_fine(self):
        s = _Setup()
        s.repo.list_others_opportunities_with_next_actions.return_value = [_opportunity()]
        s.repo.list_open_reminders.side_effect = lambda user_id, *, level, **kw: (
            [_reminder(uuid.uuid4())] if level == "opportunity" else []
        )
        assert s.run(customer_next_actions="none").next_action_count == 1


class TestMoves:
    def test_moves_every_group_and_records_once(self):
        s = _Setup()
        opp, project, lead = _opportunity(), _project(), _lead()
        s.repo.list_open_opportunities.return_value = [opp]
        s.repo.list_open_projects.return_value = [project]
        s.repo.list_open_marketing_leads.return_value = [lead]
        on_opp = _reminder(opp.id, opp.name)
        on_project = _reminder(project.id, project.name)
        at_customer = _reminder(uuid.uuid4())
        s.repo.list_open_reminders.side_effect = lambda user_id, *, level, **kw: {
            "opportunity": [on_opp],
            "project": [on_project],
            "customer": [at_customer],
        }[level]

        result = s.run()

        assert (result.opportunity_count, result.project_count, result.marketing_lead_count) == (1, 1, 1)
        assert result.next_action_count == 3
        s.repo.move_opportunities.assert_called_once_with([opp.id], s.receiver.id, s.actor.id)
        s.repo.move_projects.assert_called_once_with([project.id], s.receiver.id, s.actor.id)
        s.repo.move_marketing_leads.assert_called_once_with([lead.id], s.receiver.id)
        s.repo.move_reminders.assert_called_once_with(
            [on_opp.id, on_project.id, at_customer.id], s.receiver.id, s.actor.id
        )
        record: WorkHandover = s.repo.add_work_handover.call_args.args[0]
        assert (record.from_user_id, record.to_user_id, record.done_by) == (s.giver.id, s.receiver.id, s.actor.id)
        assert record.next_action_count == 3
        assert record.items["opportunities"] == [{"id": str(opp.id), "label": opp.name}]
        assert record.items["marketing_leads"] == [{"id": str(lead.id), "label": "Mission Hospital"}]
        assert {a["level"] for a in record.items["next_actions"]} == {"opportunity", "project", "customer"}
        s.notifications.notify_work_handed_over.assert_called_once_with(
            recipient_user_id=s.receiver.id, from_user_id=s.giver.id, actor_id=s.actor.id
        )

    def test_givers_unread_marketing_lead_notifications_are_cleared(self):
        s = _Setup()
        lead_a, lead_b = _lead(), _lead()
        s.repo.list_open_marketing_leads.return_value = [lead_a, lead_b]
        s.run()
        assert s.notifications.mark_read_for_entity.call_args_list == [
            call(s.giver.id, "marketing_lead", lead_a.id),
            call(s.giver.id, "marketing_lead", lead_b.id),
        ]

    def test_no_notifications_cleared_when_marketing_leads_are_not_chosen(self):
        s = _Setup()
        s.repo.list_open_marketing_leads.return_value = [_lead()]
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        s.run(include_marketing_leads=False)
        s.notifications.mark_read_for_entity.assert_not_called()

    def test_next_actions_on_someone_elses_open_opportunity_move_too(self):
        """Plan D3, revised 3 Dec: the giver's follow-ups on an Opportunity
        they don't own are theirs, so they go to the receiver with the choice."""
        s = _Setup()
        owned, others = _opportunity(), _opportunity("Aster stands")
        s.repo.list_open_opportunities.return_value = [owned]
        s.repo.list_others_opportunities_with_next_actions.return_value = [others]
        on_others = _reminder(others.id, others.name)
        s.repo.list_open_reminders.side_effect = lambda user_id, *, level, **kw: (
            [on_others] if level == "opportunity" else []
        )

        result = s.run(customer_next_actions="none")

        assert (result.opportunity_count, result.next_action_count) == (1, 1)
        s.repo.move_opportunities.assert_called_once_with([owned.id], s.receiver.id, s.actor.id)
        s.repo.move_reminders.assert_called_once_with([on_others.id], s.receiver.id, s.actor.id)
        # Only the Opportunity they own is "handed over"; the other shows as a next action.
        record: WorkHandover = s.repo.add_work_handover.call_args.args[0]
        assert [o["id"] for o in record.items["opportunities"]] == [str(owned.id)]
        assert record.items["next_actions"][0]["target_name"] == "Aster stands"

    def test_next_actions_on_opportunities_move_even_if_the_giver_owns_none(self):
        s = _Setup()
        others = _opportunity("Aster stands")
        s.repo.list_others_opportunities_with_next_actions.return_value = [others]
        s.repo.list_open_reminders.side_effect = lambda user_id, *, level, **kw: (
            [_reminder(others.id, others.name)] if level == "opportunity" else []
        )
        result = s.run(customer_next_actions="none")
        assert (result.opportunity_count, result.next_action_count) == (0, 1)
        s.repo.move_opportunities.assert_not_called()
        s.repo.move_reminders.assert_called_once()

    def test_next_actions_are_looked_up_by_level_only(self):
        s = _Setup()
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        s.run(customer_next_actions="none")
        calls = s.repo.list_open_reminders.call_args_list
        assert [c.kwargs["level"] for c in calls] == ["opportunity", "project"]
        assert all("target_ids" not in c.kwargs for c in calls)

    def test_next_actions_on_opportunities_stay_when_opportunities_are_not_chosen(self):
        s = _Setup()
        s.repo.list_open_projects.return_value = [_project()]
        s.run(include_opportunities=False, customer_next_actions="none")
        levels = [c.kwargs["level"] for c in s.repo.list_open_reminders.call_args_list]
        assert levels == ["project"]

    @pytest.mark.parametrize(
        ("choice", "before", "after"),
        [("all", None, None), ("overdue", END_OF_TODAY, None), ("not_yet_due", None, END_OF_TODAY)],
    )
    def test_customer_level_choice(self, choice, before, after):
        s = _Setup()
        s.repo.list_open_reminders.return_value = [_reminder(uuid.uuid4())]
        s.run(customer_next_actions=choice)
        kwargs = s.repo.list_open_reminders.call_args.kwargs
        assert kwargs["level"] == "customer"
        assert kwargs["due_on_or_before"] == before
        assert kwargs["due_after"] == after

    def test_customer_level_none_does_not_look_them_up(self):
        s = _Setup()
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        s.run(customer_next_actions="none")
        assert all(c.kwargs["level"] != "customer" for c in s.repo.list_open_reminders.call_args_list)

    def test_no_notification_when_the_actor_is_the_receiver(self):
        s = _Setup()
        s.repo.list_open_opportunities.return_value = [_opportunity()]
        s.actor = s.receiver
        s.service.hand_over_work(
            s.giver.id, HandoverRequest(to_user_id=s.receiver.id), actor_id=s.receiver.id, role_name="Admin"
        )
        s.notifications.notify_work_handed_over.assert_not_called()


class TestClashes:
    def test_places_where_the_receiver_already_has_an_open_next_action_are_listed(self):
        s = _Setup()
        hospital_a, hospital_b = uuid.uuid4(), uuid.uuid4()
        at_hospitals = [_reminder(hospital_a, "Hospital A"), _reminder(hospital_b, "Hospital B")]
        s.repo.list_open_reminders.side_effect = lambda user_id, *, level, **kw: (
            at_hospitals if level == "customer" else []
        )
        s.repo.open_reminder_places.return_value = {("customer", hospital_b), ("opportunity", hospital_a)}

        result = s.run()

        # Hospital A matches only at the "opportunity" level, which is a different place.
        assert [(c.level, c.target_id, c.target_name) for c in result.clashes] == [
            ("customer", hospital_b, "Hospital B")
        ]
        # Still moved, never skipped (plan D6).
        assert result.next_action_count == 2
        s.repo.open_reminder_places.assert_called_once_with(s.receiver.id)

    def test_no_clashes_when_the_receiver_has_none(self):
        s = _Setup()
        s.repo.list_open_reminders.return_value = [_reminder(uuid.uuid4())]
        assert s.run().clashes == []


class TestBlastRadius:
    def test_non_admin_refused(self):
        s = _Setup()
        with pytest.raises(AuthorizationError):
            s.service.user_blast_radius(s.giver.id, role_name="Area Manager")

    def test_returns_repository_figures(self):
        s = _Setup()
        figures = BlastRadius(1, 2, 3, 4, 5, 6, 7, 8)
        s.repo.blast_radius.return_value = figures
        with patch("app.domains.organization.service._end_of_today", return_value=END_OF_TODAY):
            assert s.service.user_blast_radius(s.giver.id, role_name="Admin") == figures
        s.repo.blast_radius.assert_called_once_with(s.giver.id, END_OF_TODAY)


class TestReceivedList:
    def test_builds_records_with_items(self):
        s = _Setup()
        opp_id = uuid.uuid4()
        record = SimpleNamespace(
            id=uuid.uuid4(),
            from_user_id=s.giver.id,
            to_user_id=s.receiver.id,
            done_by=s.actor.id,
            done_at=END_OF_TODAY,
            opportunity_count=1,
            project_count=0,
            marketing_lead_count=0,
            next_action_count=1,
            items={
                "opportunities": [{"id": str(opp_id), "label": "Ultrasound"}],
                "next_actions": [
                    {
                        "id": str(uuid.uuid4()),
                        "level": "customer",
                        "target_name": "Mission Hospital",
                        "reminder_text": "Call back",
                        "due_date": END_OF_TODAY.isoformat(),
                    }
                ],
            },
        )
        s.repo.list_received_handovers.return_value = [(record, "Leaver")]

        [result] = s.service.list_received_handovers(s.receiver.id)

        assert result.from_user_name == "Leaver"
        assert result.items.opportunities[0].id == opp_id
        assert result.items.next_actions[0].target_name == "Mission Hospital"
        assert result.items.projects == []
        s.repo.list_received_handovers.assert_called_once_with(s.receiver.id)


class TestRepositoryPieces:
    """Only what can be checked without a real database: the Python around the queries."""

    def _repo(self):
        db = MagicMock()
        return UserRepository(db), db

    def test_open_reminder_places_classifies_by_the_creating_activity(self):
        repo, db = self._repo()
        opp, project, account = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
        db.execute.return_value.all.return_value = [
            (opp, project, account),  # has an Opportunity: Opportunity level, whatever else is set
            (None, project, account),  # project, no Opportunity
            (None, None, account),  # hospital only
        ]
        assert repo.open_reminder_places(uuid.uuid4()) == {
            ("opportunity", opp),
            ("project", project),
            ("customer", account),
        }

    def test_marketing_lead_label_falls_back_to_the_event_name(self):
        repo, db = self._repo()
        sbu = uuid.uuid4()
        db.execute.return_value.all.return_value = [
            SimpleNamespace(id=uuid.uuid4(), name="Mission Hospital", event_name="Arab Health", sbu_id=sbu),
            SimpleNamespace(id=uuid.uuid4(), name=None, event_name="Arab Health", sbu_id=sbu),
            SimpleNamespace(id=uuid.uuid4(), name=None, event_name=None, sbu_id=sbu),
        ]
        labels = [lead.label for lead in repo.list_open_marketing_leads(uuid.uuid4())]
        assert labels == ["Mission Hospital", "Arab Health", "Marketing lead"]

    @pytest.mark.parametrize("method", ["move_opportunities", "move_projects", "move_reminders"])
    def test_moves_are_one_bulk_update_each(self, method):
        repo, db = self._repo()
        getattr(repo, method)([uuid.uuid4()], uuid.uuid4(), uuid.uuid4())
        db.execute.assert_called_once()

    def test_marketing_lead_move_is_one_bulk_update(self):
        repo, db = self._repo()
        repo.move_marketing_leads([uuid.uuid4()], uuid.uuid4())
        db.execute.assert_called_once()

    @pytest.mark.parametrize("level", ["opportunity", "project"])
    def test_next_action_queries_keep_only_open_targets_whoever_owns_them(self, level):
        """Opportunity / project next actions are limited to open ones, but not to
        ones the person owns (D3, revised 3 Dec)."""
        repo, db = self._repo()
        db.execute.return_value.all.return_value = []
        repo.list_open_reminders(uuid.uuid4(), level=level)
        sql = str(db.execute.call_args.args[0])
        owner = "opportunity.owner_id" if level == "opportunity" else "project.owner_id"
        assert owner not in sql
        assert ("is_terminal" if level == "opportunity" else "status_code") in sql

    def test_others_opportunities_query_excludes_the_persons_own(self):
        repo, db = self._repo()
        db.execute.return_value.all.return_value = []
        repo.list_others_opportunities_with_next_actions(uuid.uuid4())
        sql = str(db.execute.call_args.args[0])
        assert "opportunity.owner_id !=" in sql
        assert "is_terminal" in sql

    def test_blast_radius_collects_every_count(self):
        repo, db = self._repo()
        opp_ids = [uuid.uuid4(), uuid.uuid4()]
        with (
            patch.object(repo, "list_open_opportunities", return_value=[SimpleNamespace(id=i) for i in opp_ids]),
            patch.object(repo, "list_open_projects", return_value=[SimpleNamespace(id=uuid.uuid4())]),
            patch.object(repo, "list_open_marketing_leads", return_value=[object(), object(), object()]),
            patch.object(repo, "_count_reminders", side_effect=[11, 22, 33, 44]),
        ):
            db.scalar.return_value = 5  # direct reports
            result = repo.blast_radius(uuid.uuid4(), END_OF_TODAY)
        assert result == BlastRadius(
            direct_report_count=5,
            open_opportunity_count=2,
            opportunity_next_action_count=11,
            customer_overdue_next_action_count=22,
            customer_not_yet_due_next_action_count=33,
            open_project_count=1,
            project_next_action_count=44,
            open_marketing_lead_count=3,
        )
