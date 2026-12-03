# Hand Over Work — Implementation Plan

**Status:** Approved 2026-12-02 (Basheer). Built by Build (after Marketing User Access; Build & Test runs the E2E) on Dev
in December; to UAT with the next move after usage rises (D13).
**Traceability rows:** none found — beyond contract (search for "deactivat"
and "User Directory" in Traceability, 2 Dec, no hits).
**Design / discussion:** Backlog "People changes SOP"; Progress-Archive
1–2 Dec 2026 (Rudrappa → Abijith P).
**E2E test plan:** `docs/Hand-Over-Work-E2E-Test-Plan.md` (written 2 Dec,
ahead of the build).

## Decisions

- D1. Where: a "Hand over work…" button on each person's row in the User
  Directory, offered again inside the Deactivate pop-up — Basheer, 2026-12-02
- D2. Who can use it: General Manager and Admin only, the same people who
  can deactivate someone today. Area Managers ask them — Basheer, 2026-12-02
- D3. What moves: open Opportunities (owner), the next actions on them,
  open projects (owner), open marketing leads, and customer-level next
  actions by the choice in D4. History stays with the person who did it:
  visits and calls, Won and Lost Opportunities, split shares, targets —
  Basheer, 2026-12-02
- D4. Customer-level next actions are chosen by group — all, overdue only,
  not yet due only, or none — not ticked one by one. Lighter option;
  ticking single rows is in section 4 — Basheer, 2026-12-02
- D5. The receiver must be active and in the same SBU as the person
  handing over (SBU is a security boundary; an Imaging Opportunity can't
  go to a Critical Care rep). A different SBU stops the hand-over —
  Basheer, 2026-12-02
- D6. When the receiver already has an open next action at the same
  customer or Opportunity, the hand-over still moves it and lists those
  places afterwards (he will have two there and must close one before
  logging a new visit). Not skipped silently — Basheer, 2026-12-02
- D7. The receiver gets one notification for the whole hand-over ("12
  Opportunities and 45 next actions handed to you by Basheer"), not one
  per Opportunity — Basheer, 2026-12-02
- D8. Each hand-over is recorded in the change history (who, from, to,
  when, what moved). Next actions have no change history of their own
  today, so this adds one line per hand-over — Basheer, 2026-12-02
- D9. The Deactivate pop-up also counts open next actions, open projects
  and open marketing leads, not just direct reports and open
  Opportunities, so nobody misses them again — Basheer, 2026-12-02
- D10. Works for a person who is still active (moving zone or role), not
  only for someone leaving — Basheer, 2026-12-02
- D11. Due dates and wording of moved next actions stay as they are —
  Basheer, 2026-12-02
- D12. `scripts/move_next_actions.py` (2 Dec) is kept until this screen is
  on UAT, then deleted — Basheer, 2026-12-02
- D13. Timing: build on Dev in December; to UAT with the next UAT move
  after usage rises ("Adoption first", Basheer, 1 Dec) — Basheer, 2026-12-02

## Figures and sources

- Rudrappa's 153 open next actions: 7 on an Opportunity, 38 overdue
  customer-level, 108 not yet due — UAT read 1 Dec (archive 1 Dec)
- 7 moved to Abijith P, 146 left — UAT, `scripts/move_next_actions.py`,
  2 Dec (archive 2 Dec)
- Shruthi's choice "only the 7 on an Opportunity" — Basheer, 2 Dec
- Deactivate pop-up today shows direct reports and open Opportunities only
  — `sales-os-app/src/screens/UserDirectoryScreen.tsx` lines 403–428, read
  2 Dec
- Deactivating leaves Opportunities, next actions and history where they
  are — `backend/app/domains/organization/service.py` `deactivate_user`,
  read 2 Dec
- One open next action per person per customer/Opportunity/project —
  `backend/app/domains/activity/service.py` `_open_next_action_level`,
  read 2 Dec
- Tables that carry a person: activity, marketing_lead, opportunity,
  person_quarter_target, project, reminder, split, target_plan,
  user_profile (manager), user_zone — `docs/Physical-Schema.sql`, 2 Dec
- "12 Opportunities and 45 next actions" in D7 — made-up example

## 1. In plain terms

Today, when someone leaves, the Admin deactivates them and then changes
the owner of each of their Opportunities one at a time. Their next
actions stay in their name, so nobody sees them — this happened with
Rudrappa (153 left behind) and needed a one-off script to fix.

The new "Hand over work" step lets the General Manager or Admin pick the
person handing over and the person taking over, see what each has, choose
what moves, and move it in one go:

1. Pick "from" and "to". The screen shows, for the "from" person: open
   Opportunities, next actions on them, open projects, open marketing
   leads, and customer-level next actions split into overdue and not yet
   due.
2. Tick which groups move. Opportunities and their next actions move
   together; customer-level ones by group (all / overdue / not yet due /
   none).
3. Before saving, a summary: what will move, and any customer or
   Opportunity where the receiver already has a next action of his own.
4. Move. Everything moves or nothing does. The receiver gets one
   notification; the change history records the hand-over.

What doesn't move: past visits and calls, Won and Lost Opportunities,
split shares and targets — these are the leaver's record of work done.
Zones and manager are already changed on the User Directory's edit form.

The Deactivate pop-up will count everything still in the person's name
and offer "Hand over work…" before deactivating.

Environments: built and tested on Dev with Dev people (Abijith P exists
only on UAT). Reaches UAT only with a later UAT move (D13).

### On a phone

Admin work is usually done on a laptop, but the screen works at phone
width: "from" and "to" pickers one under the other; each group a block
with its count and a tick box; the summary as a list; Move at the bottom.
The Deactivate pop-up's counts become one line each.

## 2. Build order

1. **Server:** a "what does this person have" count (extends today's
   Deactivate count) and a hand-over action that moves the chosen groups
   in one transaction, with the SBU check (D5), the clash list (D6), one
   notification (D7) and one history line (D8). Tests for each role and
   each group. Checkpoint commit. Nothing on Dev changes for users yet.
2. **Screen:** the "Hand over work" pop-up in the User Directory and the
   wider Deactivate pop-up (D9). Checkpoint commit.
3. **Pre-E2E review and E2E** on Dev with Dev people; then the User
   Manual and help text.

Rough size: one to two Build & Test days (estimate, not counted).

## 3. What could be affected

Moving next actions and Opportunities changes whose lists they appear in.
Every place that reads them by person (code search, 2 Dec):

- (a) My Work next actions list and count —
  `activity/repository.py` `list_for_user`, `count_for_user`
- (a) Opportunity list filtered by owner — `opportunity/router.py` owner
  filter
- (b) Overdue actions report — `reporting/repository.py`
  `overdue_actions`
- (b) Weekly follow-up report (next actions and planned customers) —
  `reporting/repository.py` `weekly_followup_next_actions`,
  `weekly_followup_planned_customers`
- (c) "One open next action per place" guard on logging a visit —
  `activity/service.py` `_open_next_action_level` (D6)
- (c) Marketing leads list and its own reassign — `marketing_lead`
  service
- (c) Projects list by owner — `project` domain (to confirm at build)
- (c) Notifications bell for the receiver

Each gets a before/after check in the E2E plan.

## 4. Not in this plan (with reasons)

- Ticking single next actions (Shruthi's "row numbers" option): the group
  choice covered the one real case so far; add it if a hand-over needs it.
- Area Managers doing hand-overs themselves: moving work across people is
  a GM/Admin decision today (Deactivate is GM/Admin only).
- Moving split shares, targets or past visits: they record work already
  done.
- Moving across SBUs: needs the split-shares gap settled first (Backlog,
  "moving a person to another SBU").
- The SOP document itself: written after this screen is built, so it
  describes the real steps (Backlog "People changes SOP").

## 5. Business rules and records to update

- New BR-ORG-04 "Handing over work" (D2–D11) in `docs/Business-Rules.md`.
- Backlog "People changes SOP": point to this plan; the in-app step is
  now this plan.
- Traceability: a beyond-contract row, if Basheer wants one.
- User Manual and in-app help: the User Directory section.

## 6. Technical addendum

- Server: new `POST /users/{from_id}/hand-over` (GM/Admin) taking
  `to_user_id` and the chosen groups; extends
  `UserRepository.blast_radius` to count reminders (on Opportunity,
  customer-level overdue / not yet due, project), open projects and open
  marketing leads. One transaction: `opportunity.owner_id`,
  `project.owner_id`, `marketing_lead.assigned_to_user_id`,
  `reminder.assigned_to_user_id` (open only); `updated_by` = the GM/Admin.
- SBU check against `user_profile.sbu_id` (D5); roles with no SBU
  (BR-ORG-03) — decide at build if they can hand over.
- Clash list (D6): receiver's open reminders at the same
  `opportunity_id` / `project_id` / customer-level `account_id`.
- One notification (D7): new notification type; the per-Opportunity
  owner-change notification in `opportunity/service.py` (~line 544) is
  not sent for a hand-over.
- History (D8): `audit_log` row (`table_name` = `user_profile`,
  `record_id` = from person, `new_data` = counts and to person); reminder
  has no audit trigger. `opportunity`, `project`, `marketing_lead`
  already have audit triggers, so each of those changes is logged too.
- Frontend: `UserDirectoryScreen.tsx` — Deactivate pop-up counts, new
  `HandOverWorkDialog`. MUI only.
- No migration expected unless D7 needs a new notification type value
  (check the notification table's allowed values at build).
- Tests: `tests/domains/organization/` — each group, all-or-nothing, SBU
  stop, clash list, roles.
