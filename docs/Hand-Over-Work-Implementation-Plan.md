# Hand Over Work — Implementation Plan

**Status:** Approved 2026-12-02 (Basheer; D14–D16 added 3 Dec). Built 3 Dec
on the Build branch (`a9ee5ea`, `588d30d`, review fix `78e911f`), merged to
`main` 3 Dec (`f880c2c`); migration 0071 applied to Dev 3 Dec (`alembic
current` = `0071 (head)`); E2E fixes D17/D18/D19 pushed 5 Dec (`c2bb9e6`,
`433fd1f`); manual E2E 22 of 22 Pass (Build & Test). To UAT with
the Target and Plan meetings' move (Basheer, 15 Dec; Brand Targets per
Person plan D5; replaces D13's timing).
**On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`).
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
  Basheer, 2026-12-02. **Revised 3 Dec (Basheer):** "the next actions on
  them" means the person's open next actions on *any* open Opportunity or
  open project, whoever owns it, not only those they own — a follow-up
  on someone else's Opportunity is still theirs to do. Ticking
  "Opportunities" moves all of them; the SBU rule (D5) then also checks
  those other people's Opportunities. Next actions on a Won or Lost
  Opportunity, or a completed project, stay with the person.
- D4. Customer-level next actions are chosen by group — all, overdue only,
  not yet due only, or none — not ticked one by one. Lighter option;
  ticking single rows is in section 4 — Basheer, 2026-12-02
- D5. The receiver must be active. A receiver who has an SBU can take
  only work in that SBU (SBU is a security boundary; an Imaging
  Opportunity can't go to a Critical Care rep), checked per Opportunity;
  a different SBU stops the hand-over. A General Manager or Admin as
  receiver can take work from both SBUs (so one General Manager can hand
  over to another); a Marketing User can never receive (BR-ORG-05).
  Refined 3 Dec; first version was "same SBU as the giver", which would
  have blocked General Manager to General Manager — Basheer, 2026-12-02,
  3 Dec
- D6. When the receiver already has an open next action at the same
  customer or Opportunity, the hand-over still moves it and lists those
  places afterwards (he will have two there and must close one before
  logging a new visit). Not skipped silently — Basheer, 2026-12-02
- D7. The receiver gets one notification for the whole hand-over ("12
  Opportunities and 45 next actions handed to you by Basheer"), not one
  per Opportunity — Basheer, 2026-12-02
- D8. Each hand-over is recorded in the change history (who, from, to,
  when, what moved). Next actions have no change history of their own
  today, so this adds one line per hand-over; the line comes from the
  hand-overs table in D16 — Basheer, 2026-12-02, 3 Dec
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
- D14. The receiver can see what came to them: clicking the "work handed
  over to you" bell message opens a read-only list (Opportunities, next
  actions, projects, marketing leads, as they were at hand-over time). The
  list is stored in the hand-overs table (D16). First version said "in
  the change history line, no migration"; that fails because only General
  Manager and Admin can read the change history — Basheer, 2026-12-03
- D15. The "Hand over work…" button is hidden for a Marketing User: they
  own nothing that moves (their leads go to a rep; what they entered stays
  as their record), so leaving one only needs Deactivate — Basheer,
  2026-12-03
- D16. A new small "hand-overs" table, one row per hand-over: who gave,
  who received, who did it, when, the counts, and the list of what moved.
  The receiver, the giver, and General Manager or Admin can read it; only
  General Manager and Admin can add to it. The change history's automatic
  logging is attached to it, so each hand-over shows there as one Added
  line. This needs one migration (the first plan said none) — Basheer,
  2026-12-03. Found at build: the database refuses the app writing into
  the change history, and a receiver cannot read it.
- D17. The bell line names both people: "Abdul Latheef P handed Fazal's
  work over to you" (who did it, then whose work). The first build showed
  only who did it, so the receiver learned whose work it was only after
  clicking. Replaces the D7 example wording — Basheer, 2026-12-03
- D18. When the receiver's SBU does not fit the work (D5), the refusal
  reads "Vivek is in a different SBU from Fazal's work, so nothing was
  handed over." — the receiver, then the giver. No Opportunity names or
  counts in it. The first build listed the Opportunities that did not fit
  — Basheer, 2026-12-03
- D19. The SBU check also looks at the people, not only the Opportunities
  and leads (D5 refined 4 Dec). Found in the E2E: with Opportunities
  unticked, Fazal's project and customer-level next actions went to Vivek
  (Critical Care) because they carry no SBU, so nothing was checked.
  Now: if the giver and the receiver both have an SBU and the SBUs
  differ, the whole hand-over is refused, whatever is ticked (same
  wording as D18). A giver with no SBU (General Manager or Admin) keeps the
  per-Opportunity and per-lead check; a General Manager or Admin receiver
  stays exempt. Not covered, accepted (option A): a giver with no SBU
  handing over only project and customer-level next actions, which carry
  no SBU, and a single project's owner edit on the Project screen —
  Basheer, 2026-12-04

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
- Plan approvals go to the owner's manager, read live from
  `user_profile.manager_id`; a gate override must name the owner's own
  manager (stored on the Opportunity) — `planning/service.py` lines
  117–129 and 414–417, `opportunity/service.py` line 47 and 330, read
  3 Dec. A hand-over does not change anyone's manager (see section 4).
- The app cannot write to `audit_log` (only a SELECT policy for Admin and
  General Manager) and a receiver cannot read it — `Physical-Schema.sql`
  lines 3478–3487, migration 0030; read, not run, 3 Dec. Hence D16.
- A Marketing User's leads are assigned to a rep, not to them — checked
  in the code (`marketing_lead/service.py`), not on Dev data, 3 Dec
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

1. **Server:** the hand-overs table and its migration (D16, written and
   tested in the worktree, applied to Dev only after the merge); a "what
   does this person have" count (extends today's Deactivate count) and a
   hand-over action that moves the chosen groups in one transaction, with
   the SBU check (D5), the clash list (D6), one notification (D7) and one
   hand-overs row (D8, D14). Tests for each role and each group.
   Checkpoint commit. Nothing on Dev changes for users yet.
   **Built:** `a9ee5ea` (3 Dec). Also moves a person's open next actions
   on others' open Opportunities and projects (D3, revised 3 Dec). Open
   project = not AWARDED, LOST or CLOSED (BR-PROJ-01).
2. **Screen:** the "Hand over work" pop-up in the User Directory (button
   hidden for a Marketing User, D15) and the wider Deactivate pop-up (D9);
   the bell wording and the read-only "what was handed to you" list (D14);
   the Audit Log screen's table list gets "Work hand-over" (D16).
   Checkpoint commit.
   **Built:** `588d30d` (3 Dec; tsc, lint and the MUI check clean; not run
   in a browser).
3. **Pre-E2E review and E2E** on Dev with Dev people; then the User
   Manual and help text.
   **Review done** (3 Dec, `/code-review high`, `a9ee5ea^..588d30d`): 7
   findings. One fixed in `78e911f` (the giver's unread "lead assigned"
   bell items for moved marketing leads are cleared). Two dropped as
   not real (next actions with no hospital: none on Dev or UAT, read-only
   check 3 Dec; the receiver can see moved next actions). Three left
   alone (B, F, G) and one (E) is the schema apply after the merge. Backend 1965 passed, 10
   skipped; ruff, tsc and lint clean. E2E since passed, 22 of 22. **User Manual and
   in-app help text: Build & Test writes them after the E2E, not the Build
   session (Basheer, 3 Dec).**

Rough size: one to two Build & Test days, plus about half a day for the
list in D14 (estimate, not counted).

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
- (c) Notifications bell for the receiver: new wording and click target
  for `WORK_HANDED_OVER` in `NotificationBell.tsx` and
  `utils/notificationDescribe.ts` (D14)

Each gets a before/after check in the E2E plan.

## 4. Not in this plan (with reasons)

- Ticking single next actions (Shruthi's "row numbers" option): the group
  choice covered the one real case so far; add it if a hand-over needs it.
- Area Managers doing hand-overs themselves: moving work across people is
  a GM/Admin decision today (Deactivate is GM/Admin only).
- Moving split shares, targets or past visits: they record work already
  done.
- Moving the leaver's direct reports to a new manager (Basheer, 3 Dec:
  parked for a second pass). Plan approvals and gate overrides follow the
  reporting line (`manager_id`), so after a manager hands over, their
  reports' approvals still go to them until each report's manager is
  changed on the User Directory edit form. Backlog "Moving a manager's
  direct reports at hand-over".
- Moving across SBUs: needs the split-shares gap settled first (Backlog,
  "moving a person to another SBU").
- The SOP document itself: written after this screen is built, so it
  describes the real steps (Backlog "People changes SOP").

## 5. Business rules and records to update

- New BR-ORG-04 "Handing over work" (D2–D11) in `docs/Business-Rules.md`.
- Backlog "People changes SOP": point to this plan; the in-app step is
  now this plan.
- Traceability: a beyond-contract row, if Basheer wants one.
- User Manual and in-app help: the User Directory section — written by
  Build & Test once the E2E is done (Basheer, 3 Dec).

## 6. Technical addendum

- Server: new `POST /users/{from_id}/hand-over` (GM/Admin) taking
  `to_user_id` and the chosen groups; extends
  `UserRepository.blast_radius` to count reminders (on Opportunity,
  customer-level overdue / not yet due, project), open projects and open
  marketing leads. One transaction: `opportunity.owner_id`,
  `project.owner_id`, `marketing_lead.assigned_to_user_id`,
  `reminder.assigned_to_user_id` (open only); `updated_by` = the GM/Admin.
- SBU check (D5): each moved Opportunity's `sbu_id` against the receiver's
  `user_profile.sbu_id`; receivers with role Admin or General Manager are
  exempt; a Marketing User receiver is refused via `core/user_rules.py`.
- Clash list (D6): receiver's open reminders at the same
  `opportunity_id` / `project_id` / customer-level `account_id`.
- One notification (D7): type `WORK_HANDED_OVER`, `entity_type`
  `user_profile`, `entity_id` = the giver (the table requires both); the
  per-Opportunity
  owner-change notification in `opportunity/service.py` (~line 544) is
  not sent for a hand-over.
- History (D8, D16): new table `work_handover` (from user, to user, done
  by, done at, counts, `items` jsonb with the ids and names of what moved,
  which feeds the receiver's list, D14). Read policy: receiver, giver,
  Admin, General Manager; insert policy: Admin, General Manager (pattern
  of `0047_add_marketing_lead_comment_table.py`; grants to `cabio_app`
  to confirm, as a table made after migration 0008 needs its own).
  `audit_log_row_change()` trigger attached (it is `SECURITY DEFINER`, so
  it can write to `audit_log`); `AuditLogRepository._TABLE_SPECS` and the
  screen's `TABLE_OPTIONS` get a `work_handover` entry, and the resolver
  map names the two user columns. Why not an app write to `audit_log`:
  its only policy is SELECT for Admin/GM (`audit_log_admin_gm_read`,
  migration 0030), so an app INSERT is refused and a receiver could not
  read it back. Reminder has no audit trigger. `opportunity`, `project`,
  `marketing_lead` already have audit triggers, so each of those changes
  is logged too, on the same save.
- Frontend: `UserDirectoryScreen.tsx` — Deactivate pop-up counts, new
  `HandOverWorkDialog`. MUI only.
- One migration (D16): `work_handover` table, RLS policies, grants. No
  new notification type value is needed (`notification.type` has no
  allowed-values check, read 3 Dec). Number: next free after 0070 on
  `main`, re-checked when writing it.
- Tests: `tests/domains/organization/` — each group, all-or-nothing, SBU
  stop, clash list, roles.
