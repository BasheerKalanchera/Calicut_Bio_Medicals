<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Hand Over Work — Manual E2E Test Plan

**Covers:** `docs/Hand-Over-Work-Implementation-Plan.md` (D1–D18, BR-ORG-04).
**Built:** 3 Dec on the Build branch (`a9ee5ea` server, `588d30d` screens,
`78e911f` review fix); on `main` 3 Dec (`f880c2c`), migration 0071 applied
to Dev the same day. Decisions D17 (bell line) and D18 (SBU refusal
wording) were added 3 Dec after the pre-E2E review; the two small code
changes for them land before step 1 (commits named in the plan's Status).
**Where:** Dev. (Abijith P exists only on UAT; Dev people are used.)
**Who:** Haroon Sidheeq (General Manager) does the Admin/General Manager
steps (Basheer, 3 Dec) — either role may hand over work (D2).

Written ahead of the build (Plan & Chore, 2 Dec). Button labels and
messages below were replaced with the code's exact text, and the
live-data check re-run, on 3 Dec (Build & Test, pre-E2E review).

## Checked against live data

Checked read-only on Dev, 2026-12-02, as an active Admin with all three
RLS settings set and checked (`cabio_app_uid()` set, role Admin; Admin has
no SBU, BR-ORG-03). Scripts and full output in the 2 Dec Plan & Chore
scratchpad (`dev_handover_people.*`, `dev_handover_fazal.*`).

- **Who sees:** the hand-over is GM/Admin only (D2). Hide-check person:
  Shruthi (Area Manager, Imaging, active) must not get "Hand over work…".
- **Who can approve:** n/a — no approval step; the GM/Admin's move is final.
- **Who can save:** "From" is Fazal (Area Manager, Imaging, active; zones
  Mangalore, Kasaragod, Kozhikode, Kannur; 1 active direct report on 2 Dec,
  2 after S1). "To" is Test - Sales Rep (renamed from "Test - Sales
  Manager" by Basheer in S1, 3 Dec; on 2 Dec: Area Manager, Imaging,
  **switched off**, zone Central Kerala — deprecated); owns nothing, so
  handing it all back afterwards restores Fazal exactly. In S1 (3 Dec)
  switched on, Sales Staff, Imaging, zone Mangalore, manager Fazal;
  switched off again at the end. Different SBU, must be refused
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

**Re-checked 3 Dec 2026, 15:41 IST** (read-only, as the active Admin "Abdul
Latheef P", settings checked; script `dev_handover_recheck.py` in the
3 Dec Build & Test scratchpad): every figure above still holds — Fazal 8
open Opportunities (0 Won/Lost), open next actions: 1 on "New opportunity
for hospital pick" (due 10 Sep 2026) and 1 customer-level at Aster DM (due
9 Sep 2026, text "No next action"), none on someone else's Opportunity, 1
project, 0 open leads (his 6 past leads are all Discarded or Converted),
15 visits and calls, 3 split shares, 0 target plans, 1 direct report (2
after S1); "Test - Sales Manager" (now "Test - Sales Rep") switched off,
owns and holds nothing; Rudrappa 1 open
Opportunity, 1 new lead, 0 next actions, 0 projects; Vivek Critical Care;
Shruthi Area Manager, Imaging, active; Test - Admin switched off; no
hand-over exists yet. New: two active Marketing Users, "Marketing Test
User" and "Marketing User" (step 18 uses Marketing Test User).

Button labels, messages and the order of checks are taken from the code,
not the design doc (read 3 Dec: `HandOverWorkDialog.tsx`,
`ReceivedHandoverDialog.tsx`, `UserDirectoryScreen.tsx`,
`notificationDescribe.ts`, `organization/service.py`).

## Figures and sources

- Fazal's 8 open Opportunities, 2 open next actions (one overdue at
  customer level), 1 project, 0 leads, 0 Won/Lost, 15 visits and calls,
  3 split shares, 0 target plans, 4 zones, 1 direct report — Dev query,
  2 Dec (`dev_handover_people.py`, `dev_handover_fazal.py`)
- "Test - Sales Manager" (now "Test - Sales Rep"): switched off, Imaging,
  Central Kerala, owns nothing — Dev query, 2 Dec. After S1 (Dev query,
  3 Dec, 17:56 IST): active, Sales Staff, Imaging, Mangalore, manager Fazal;
  Fazal's direct reports: Fahad and Test - Sales Rep
- Vivek Critical Care; Shruthi Area Manager Imaging; Test - Admin switched
  off — Dev query, 2 Dec
- Rudrappa on Dev: 1 open Opportunity, 1 new lead, 0 next actions — Dev
  query, 2 Dec
- Due dates 9 and 10 Sep 2026 — Dev query, 2 Dec
- Bell wording "Haroon Sidheeq handed Fazal's work over to you" (D17;
  doer, then giver) and the pop-up title "What was handed to you" —
  `notificationDescribe.ts` and `ReceivedHandoverDialog.tsx`, read 3 Dec;
  D17 wording is Basheer's, 3 Dec
- Refusal "Vivek is in a different SBU from Fazal's work, so nothing was
  handed over." — D18, Basheer, 3 Dec
- Pop-up texts (title, picker, tick-boxes, summary, result) —
  `HandOverWorkDialog.tsx`, read 3 Dec; Deactivate pop-up lines —
  `UserDirectoryScreen.tsx`, read 3 Dec
- Marketing Users on Dev, Shruthi's role, 2 hand-over rows (none yet) —
  Dev query, 3 Dec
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

- P1. [Simple] Dev backend and app restarted since the last code change
  (the D17 and D18 changes). — Pass, 3 Dec (Basheer restarted both
  servers; not checked by Claude).
- P2. [Simple] Dev app open, signed in as Haroon Sidheeq (General
  Manager); "User Directory" is in the menu. Live-data check re-run 3 Dec;
  re-run again if the day changes. — Pass, 3 Dec (Basheer: signed in as
  Haroon, did S1 from User Directory).

## Setup (Haroon, then the two people)

- S1. [Complex: Dev write, cross-screen] As Haroon, User Directory → the
  person then named "Test - Sales Manager" → edit: switch on, zone
  Mangalore, save. **Expected:** active, zone Mangalore. — Pass, 3 Dec
  (Basheer saved it at 17:56 IST; Claude read it back from Dev): active,
  zone Mangalore. **Differs from the plan, approved by Basheer 3 Dec:** he
  also renamed the person "Test - Sales Rep", role Sales Staff (was Area
  Manager), SBU Imaging, manager Fazal — so Fazal now has 2 direct reports
  (Fahad, Test - Sales Rep), not 1. The plan below uses the new name.
- S2. [Complex: Dev write, other login] As Test - Sales Rep: log a visit
  at Aster DM, customer level, next action "Hand-over test — receiver's own",
  due a week ahead. **Expected:** saved; the receiver now has his own open
  next action at Aster DM, where Fazal also has one (for D6). —
- S3. [Complex: Dev write, other login] As Fazal: log a visit at Al Shifa
  Hospital Perinthalmanna, customer level, next action "Hand-over test — not
  yet due", due a week ahead. **Expected:** saved; Fazal now has 3 open
  next actions: 1 on an Opportunity, 1 overdue, 1 not yet due. —

## A — As Haroon Sidheeq (General Manager): User Directory and the Deactivate pop-up

1. [Simple] User Directory → Fazal's row. **Expected:** a 📤 icon button
   on the row; hovering shows "Hand over work…" (D1). —
2. [Simple] Fazal's row → Deactivate (do not confirm). **Expected:** the
   pop-up reads "This person currently has:" with 2 direct reports (Fahad
   and Test - Sales Rep, after S1); 8 open
   Opportunities, with 1 next action on Opportunities; 1 overdue and 1
   not yet due customer-level next action(s); 1 open project, with 0 next
   actions on projects; 0 open marketing leads (D9); and an outlined
   "Hand over work…" button. Cancel; Fazal stays active. —
3. [Simple] Click the 📤 on Fazal's row (or the button in step 2).
   **Expected:** pop-up titled `Hand over work from "Fazal"`; it briefly
   says "Checking current work…", then shows tick-boxes (all ticked):
   "Open Opportunities (8), with their next actions (1)", "Open projects
   (1), with their next actions (0)", "Open marketing leads (0)"; and the
   choice "Customer-level next actions": "All (2)", "Only overdue (1)",
   "Only not yet due (1)", "None — they stay with this person". —
4. [Simple] Open the "Hand over to" picker (placeholder "Select a
   person"). **Expected:** entries read "Name · Role"; Test - Sales Rep
   is offered; Fazal himself, Test - Admin (switched off) and Marketing
   Users are not. —
5. [Complex: refusal, nothing saved] Pick Vivek, leave everything ticked,
   press Move. **Expected:** refused in the pop-up with "Vivek is in a
   different SBU from Fazal's work, so nothing was handed over." (D18);
   nothing moved (Fazal's counts in step 3 unchanged). —
6. [Complex: summary before saving] Pick Test - Sales Rep; keep
   Opportunities and projects ticked, untick marketing leads, choose
   "Only overdue". **Expected:** a blue box in the same pop-up, "This will
   move to Test - Sales Rep:", with 8 open Opportunities, 1 next
   action on Opportunities, 1 open project, 0 next actions on projects, 1
   customer-level next action, then "Won or Lost Opportunities and
   completed projects stay where they are. It is all or nothing." No clash
   list yet (it comes after the move, D6). —
7. [Complex: Dev write] Press Move. **Expected:** a second pop-up "Work
   handed over to Test - Sales Rep": "Moved 8 Opportunities, 1
   project, 0 marketing leads and 2 next actions." and a yellow note
   "Test - Sales Rep already had an open next action at these places,
   so now has two each:" listing "Customer: Aster DM" (D6); press Close.
   Reopen Fazal's hand-over: Open Opportunities (0), Open projects (0),
   "All (1)", "Only overdue (0)", "Only not yet due (1)". —
8. [Simple] Open one moved Opportunity, "New USG m/c" (aster medicity).
   **Expected:** owner Test - Sales Rep. —
9. [Complex: history, cross-screen] Audit Log screen (ADMINISTRATION
   section of the menu), table "Work hand-over" (D8, D16). **Expected:** one
   "Added" line for the hand-over, today, labelled "Fazal · Test - Sales
   Manager" (the hand-over is its own record; the counts and list of what
   moved are in it). Each moved Opportunity, project and lead also has its
   own "Changed" line. —
10. [Complex: cross-screen] Fazal's own past visits (any screen listing
    his activities) and the split shares on his Opportunities.
    **Expected:** still 15 visits and calls in Fazal's name; 3 split
    shares still his (D3). —
11. [Complex: phone layout] Phone width (390, 768, 1280 px), User
    Directory → Rudrappa's 📤 (Fazal's is empty now): the picker, every
    tick-box and radio, and the blue summary box (pick Test - Sales
    Manager, do not press Move); then Rudrappa's Deactivate pop-up (do not
    confirm). The "Work handed over" pop-up and the 12 bell pop-up are
    checked at the three widths in steps 12 and 20. **Expected:** as the
    plan's "On a phone" says — picker, then one block per group with count
    and tick, Move at the bottom; Deactivate counts one line each; nothing
    runs past the card. —

## B — As Test - Sales Rep (the receiver)

12. [Complex: cross-screen] Notifications bell. **Expected:** one
    notification for the whole hand-over (D7), not eight, reading "Haroon
    Sidheeq handed Fazal's work over to you" (D17). Click it: the pop-up
    "What was handed to you" opens, read-only: "From Fazal · <date time>",
    then groups "Opportunities (8)", "Projects (1)", "Next actions (2)"
    (entries "<target> — <text> (due 9 Sep 2026)"); no "Marketing leads"
    group, since there were none (D14). The notification is marked read.
    Check the bell line and this pop-up at the three widths too. —
13. [Simple] My Work → next actions. **Expected:** the moved ones — "Follow
    up" on "New opportunity for hospital pick" (Al Shifa Hospital
    Perinthalmanna), due 10 Sep 2026, and Aster DM due 9 Sep 2026 — with
    wording and dates unchanged (D11), plus his own from S2. —
14. [Simple] Opportunity list. **Expected:** the 8 Opportunities, owner
    Test - Sales Rep. —
15. [Simple] Projects list. **Expected:** "New project to test the new
    hospital picker" (Aster DM). —
16. [Complex: one-open-next-action guard] Try to log a new visit at Aster
    DM, customer level. **Expected:** refused with "There is an open next
    action on this customer for this person. Close it, saying what
    happened, instead of logging a new activity." (the word after "this"
    is read at run time — `activity/service.py`, level "customer").
    Do not log it. —

## C — Hide checks (Shruthi, a Marketing User's row) and as Fazal

17. [Simple] As Shruthi (Area Manager): look at the menu. **Expected:**
    there is no "User Directory" at all, so no way to reach "Hand over
    work…" (D2). —
18. [Simple] As Haroon, User Directory → the row of "Marketing Test User"
    (active Marketing User on Dev, 3 Dec). **Expected:** no 📤 on that row
    (D15), and its Deactivate pop-up has no "Hand over work…" button. Do
    not deactivate. —
19. [Simple] As Fazal: My Work → next actions. **Expected:** only "Hand-over
    test — not yet due" (Al Shifa Hospital Perinthalmanna) is left. —

## D — As Haroon: second case (Rudrappa, leads only) and putting Dev back

20. [Complex: Dev write] 📤 on Rudrappa's row → Test - Sales Rep;
    untick Opportunities and projects, keep "Open marketing leads (1)"
    ticked, choose "None — they stay with this person", press Move.
    **Expected:** "Work handed over" pop-up: "Moved 0 Opportunities, 0
    projects, 1 marketing lead and 0 next actions."; his Opportunity "Good
    Marketing lead" (another hospital) stays his (an unticked group does
    not move). Check this pop-up at the three widths too. —
21. [Simple] Reports → overdue actions and weekly follow-up, filtered to
    Test - Sales Rep. **Expected:** the moved Aster DM next action
    shows under him, not under Fazal. —
22. [Complex: Dev write, put back] Hand everything from Test - Sales
    Manager back: the lead to Rudrappa (leads only), then to Fazal with
    Opportunities, projects and customer-level "Only overdue" chosen (so
    the receiver's own S2 next action, not yet due, stays). **Expected:**
    Fazal back to 8 Opportunities, 1 project and his next actions;
    Rudrappa back to 1 lead. Then, as Test - Sales Rep, close his S2
    next action; as Haroon, switch him off again. Hand-over rows and
    bell messages stay on Dev (permanent). —
