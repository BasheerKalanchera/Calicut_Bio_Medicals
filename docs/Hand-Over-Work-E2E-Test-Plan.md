<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Hand Over Work — Manual E2E Test Plan

**Covers:** `docs/Hand-Over-Work-Implementation-Plan.md` (D1–D16, BR-ORG-04).
**Built:** 3 Dec on the Build branch (`a9ee5ea` server, `588d30d` screens,
`78e911f` review fix); on `main` 3 Dec (`f880c2c`), migration 0071 applied
to Dev the same day. Steps 9, 12 and 18 were
brought in line with the build on 3 Dec (Build session); Build & Test still
replaces the rest with the code's exact text before step 1.
**Where:** Dev. (Abijith P exists only on UAT; Dev people are used.)

Written ahead of the build (Plan & Chore, 2 Dec). Button labels and
messages below are the plan's wording in quotes; Build & Test replaces
them with the code's exact text, and re-runs the live-data check, before
step 1.

## Checked against live data

Checked read-only on Dev, 2026-12-02, as an active Admin with all three
RLS settings set and checked (`cabio_app_uid()` set, role Admin; Admin has
no SBU, BR-ORG-03). Scripts and full output in the 2 Dec Plan & Chore
scratchpad (`dev_handover_people.*`, `dev_handover_fazal.*`).

- **Who sees:** the hand-over is GM/Admin only (D2). Hide-check person:
  Shruthi (Area Manager, Imaging, active) must not get "Hand over work…".
- **Who can approve:** n/a — no approval step; the GM/Admin's move is final.
- **Who can save:** "From" is Fazal (Area Manager, Imaging, active; zones
  Mangalore, Kasaragod, Kozhikode, Kannur; 1 active direct report). "To" is
  Test - Sales Manager (Area Manager, Imaging, **switched off**, zone
  Central Kerala — deprecated); owns nothing, so handing it all back
  afterwards restores Fazal exactly. Switched on with zone Mangalore in
  setup S1, switched off again at the end. Different SBU, must be refused
  (D5): Vivek (Sales Staff, Critical Care, active). Not offered as "To"
  (switched off): Test - Admin. Second case: Rudrappa on Dev (Sales Staff,
  Imaging, active).
- **Existing values:** Fazal has 8 open Opportunities, all Active — "New
  opportunity" (Al Shifa Hospital Perinthalmanna), "New opportunity for
  hospital pick" (Al Shifa Hospital Perinthalmanna), "New oppotunity fast
  track" (Aster DM), "New USG m/c" (aster medicity), "New USG msg" (Aster
  MIMS Calicut), "Test opportunity" (Aster DM), "Usg upgrade" (Maulana)
  twice; 0 Won or Lost. 2 open next actions: one on "New opportunity for
  hospital pick" (Al Shifa Hospital Perinthalmanna), due 10 Sep 2026,
  "Follow up"; one at customer level, Aster DM, due 9 Sep 2026 (overdue).
  0 not-yet-due customer-level next actions (setup S3 makes one). 1
  project, Active: "New project to test the new hospital picker" (Aster
  DM). 0 marketing leads (leads are tested with Rudrappa, section D). Must
  stay with Fazal: 15 visits and calls, 3 split shares, 0 target plans.
  Rudrappa on Dev: open Opportunity "Good Marketing lead" (another
  hospital), 1 new marketing lead, 0 next actions, 0 projects.

Button labels, messages and the order of checks are taken from the code,
not the design doc — at build (see top).

## Figures and sources

- Fazal's 8 open Opportunities, 2 open next actions (one overdue at
  customer level), 1 project, 0 leads, 0 Won/Lost, 15 visits and calls,
  3 split shares, 0 target plans, 4 zones, 1 direct report — Dev query,
  2 Dec (`dev_handover_people.py`, `dev_handover_fazal.py`)
- Test - Sales Manager: switched off, Imaging, Central Kerala, owns
  nothing — Dev query, 2 Dec
- Vivek Critical Care; Shruthi Area Manager Imaging; Test - Admin switched
  off — Dev query, 2 Dec
- Rudrappa on Dev: 1 open Opportunity, 1 new lead, 0 next actions — Dev
  query, 2 Dec
- Due dates 9 and 10 Sep 2026 — Dev query, 2 Dec
- Notification wording "<name> handed work over to you" and the pop-up
  title "What was handed to you" — `notificationDescribe.ts` and
  `ReceivedHandoverDialog.tsx`, read 3 Dec
- Setup visits' text ("Hand-over test …") — made-up example

**Tags:** every step starts with `[Simple]` (one click/type/verify-a-value,
Basheer runs it) or `[Complex: <reason>]` (layout shift, multi-step,
cross-screen/cross-role, or a genuine visual check). Basheer runs Complex
steps too, from exact instructions; a step Claude drives in the browser
says so — `[Complex: Claude — <reason>]` — and only when it can't be judged
by eye (e.g. measuring whether something runs past its card), to save
usage credits (Basheer, 2026-10-29). Steps are grouped by login: switch
only when the next step needs a different person; a step whose result is
the same for any role runs as whoever is logged in (Basheer, 2026-11-18).
Saves to
Dev are "Basheer clicks, Claude watches"; Claude reads the record back in
the app.

**Phone:** this is a phone app (PWA). Every screen, card and pop-up the
feature adds or changes gets its own `[Complex: phone layout]` step: at
phone width, every row, arrow and tab opened, nothing runs past the card
and nothing looks squashed. A save-time check refuses a plan without at
least one. Basheer runs it at 390, 768 and 1280 px; nobody checks in a
browser before handover (Basheer, 2026-10-29), so this step is the first
look. Claude measures in the browser only if something looks off.

**Opportunities:** every step that names an Opportunity puts its hospital
beside it in brackets, e.g. "usg m/c" (aster medicity). An Opportunity the
test creates has its hospital fixed in this plan, never "any hospital".

**Dev writes:** setup S1–S3 and every hand-over save change the shared Dev
database. S2 and S3 log visits, which can never be deleted. Each gets
Basheer's yes on the day, before it runs.

## Pre-flight

- P1. [Simple] Dev backend restarted since the feature's last backend change. —
- P2. [Simple] Dev app open, Basheer signed in as Admin. Re-run the
  live-data check; counts above still hold. —

## Setup (Admin, then the two people)

- S1. [Complex: Dev write, cross-screen] As Admin, User Directory → Test -
  Sales Manager → edit: switch on, zone Mangalore, save. **Expected:**
  active, zone Mangalore. —
- S2. [Complex: Dev write, other login] As Test - Sales Manager: log a visit
  at Aster DM, customer level, next action "Hand-over test — receiver's own",
  due a week ahead. **Expected:** saved; the receiver now has his own open
  next action at Aster DM, where Fazal also has one (for D6). —
- S3. [Complex: Dev write, other login] As Fazal: log a visit at Al Shifa
  Hospital Perinthalmanna, customer level, next action "Hand-over test — not
  yet due", due a week ahead. **Expected:** saved; Fazal now has 3 open
  next actions: 1 on an Opportunity, 1 overdue, 1 not yet due. —

## A — As Admin: User Directory and the Deactivate pop-up

1. [Simple] User Directory → Fazal's row. **Expected:** a "Hand over
   work…" action is there (D1). —
2. [Simple] Fazal's row → Deactivate (do not confirm). **Expected:** the
   pop-up counts 1 direct report, 8 open Opportunities, 3 open next
   actions, 1 open project, 0 marketing leads (D9), and offers "Hand over
   work…". Cancel; Fazal stays active. —
3. [Simple] Open "Hand over work…" for Fazal. **Expected:** "From" is
   Fazal; groups shown with counts — Opportunities 8 (with 1 next action
   on them), projects 1, marketing leads 0, customer-level next actions:
   overdue 1, not yet due 1. —
4. [Simple] Open the "To" picker. **Expected:** Test - Sales Manager is
   offered; Test - Admin (switched off) is not. —
5. [Complex: refusal, nothing saved] Pick Vivek as "To", tick everything,
   Move. **Expected:** refused — different SBU (D5), message from the code;
   nothing moved (Fazal's counts in step 3 unchanged). —
6. [Complex: summary before saving] Pick Test - Sales Manager; tick
   Opportunities, projects, and customer-level "overdue only". Go to the
   summary. **Expected:** 8 Opportunities, 1 next action on them, 1
   project, 1 overdue customer-level next action; the clash list names
   Aster DM (the receiver already has a next action there, D6). The
   not-yet-due one is not in the list. —
7. [Complex: Dev write] Move. **Expected:** done message; Fazal's "Hand
   over work…" now shows Opportunities 0, projects 0, overdue 0, not yet
   due 1. —
8. [Simple] Open one moved Opportunity, "New USG m/c" (aster medicity).
   **Expected:** owner Test - Sales Manager. —
9. [Complex: history, cross-screen] Audit Log screen, table "Work
   hand-over" (D8, D16). **Expected:** one "Added" line for the hand-over,
   today, naming Fazal and Test - Sales Manager (the hand-over is its own
   record; the counts and list of what moved are in it). Each moved
   Opportunity, project and lead also has its own "Changed" line. —
10. [Complex: cross-screen] Fazal's own past visits (any screen listing
    his activities) and the split shares on his Opportunities.
    **Expected:** still 15 visits and calls in Fazal's name; 3 split
    shares still his (D3). —
11. [Complex: phone layout] Phone width (390, 768, 1280 px), User
    Directory → Fazal's row → "Hand over work…": pickers, every group
    block, the summary and the done message; then the Deactivate pop-up.
    **Expected:** as the plan's "On a phone" says — pickers one under the
    other, one block per group with count and tick, Move at the bottom;
    pop-up counts one line each; nothing runs past the card. —

## B — As Test - Sales Manager (the receiver)

12. [Complex: cross-screen] Notifications bell. **Expected:** one
    notification for the whole hand-over (D7), not eight, reading "<name>
    handed work over to you". Click it: the pop-up "What was handed to
    you" opens, read-only, listing the Opportunities, projects, marketing
    leads and next actions as they were at hand-over time (D14), and the
    notification is marked read. —
13. [Simple] My Work → next actions. **Expected:** the moved ones — "Follow
    up" on "New opportunity for hospital pick" (Al Shifa Hospital
    Perinthalmanna), due 10 Sep 2026, and Aster DM due 9 Sep 2026 — with
    wording and dates unchanged (D11), plus his own from S2. —
14. [Simple] Opportunity list. **Expected:** the 8 Opportunities, owner
    Test - Sales Manager. —
15. [Simple] Projects list. **Expected:** "New project to test the new
    hospital picker" (Aster DM). —
16. [Complex: one-open-next-action guard] Try to log a new visit at Aster
    DM, customer level. **Expected:** refused with "There is an open next
    action on this … for this person. Close it, saying what happened,
    instead of logging a new activity." Do not log it. —

## C — Hide checks (Shruthi, a Marketing User's row) and as Fazal

17. [Simple] As Shruthi: User Directory. **Expected:** no "Hand over
    work…" on any row (D2). —
18. [Simple] As Admin, User Directory → the row of any active Marketing
    User on Dev (Build & Test picks one; not checked on Dev yet).
    **Expected:** no "Hand over work…" on that row (D15), and the
    Deactivate pop-up for them has no "Hand over work…" button. Do not
    deactivate. —
19. [Simple] As Fazal: My Work → next actions. **Expected:** only "Hand-over
    test — not yet due" (Al Shifa Hospital Perinthalmanna) is left. —

## D — As Admin: second case (Rudrappa, leads only) and putting Dev back

20. [Complex: Dev write] "Hand over work…" for Rudrappa → Test - Sales
    Manager, tick marketing leads only, Move. **Expected:** 1 lead moved;
    his Opportunity "Good Marketing lead" (another hospital) stays his (an
    unticked group does not move). —
21. [Simple] Reports → overdue actions and weekly follow-up, filtered to
    Test - Sales Manager. **Expected:** the moved Aster DM next action
    shows under him, not under Fazal. —
22. [Complex: Dev write, put back] Hand everything from Test - Sales
    Manager back: the lead to Rudrappa (leads only), then to Fazal with
    Opportunities, projects and customer-level "overdue only" ticked (so
    the receiver's own S2 next action, not yet due, stays). **Expected:** Fazal back to 8 Opportunities, 1 project and his
    next actions; Rudrappa back to 1 lead. Then, as Test - Sales Manager,
    close his S2 next action; as Admin, switch him off again. —
