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
  next action at Aster DM, where Fazal also has one (for D6). — Pass, 4 Dec
  (Claude drove it in the browser as Test - Sales Rep, Basheer's yes before
  the save; read back on the Next Actions screen: 1 pending, "Hand-over
  test — receiver's own", Aster DM, due 11 Dec 2026, owner and logger Test
  - Sales Rep). Visit type, 4 Dec 06:31, no notes; first try at the due
  date typed a wrong year, retyped and checked before saving.
- S3. [Complex: Dev write, other login] As Fazal: log a visit at Al Shifa
  Hospital Perinthalmanna, customer level, next action "Hand-over test — not
  yet due", due a week ahead. **Expected:** saved; Fazal now has 3 open
  next actions: 1 on an Opportunity, 1 overdue, 1 not yet due. — Pass, 4 Dec
  (Claude drove it as Fazal, Basheer's yes before the save; read back on the
  Next Actions screen: 3 pending — "No next action" at Aster DM, overdue
  since 9 Sep; "Follow up" at Al Shifa Hospital Perinthalmanna on an
  Opportunity, overdue since 10 Sep; new "Hand-over test — not yet due" at
  Al Shifa, due 11 Dec 2026). Visit type, 4 Dec 06:37, no notes. Note: both
  older actions are overdue, so the Opportunity one is also the overdue
  one; the count of 3 holds.

## A — As Haroon Sidheeq (General Manager): User Directory and the Deactivate pop-up

1. [Simple] User Directory → Fazal's row. **Expected:** a 📤 icon button
   on the row; hovering shows "Hand over work…" (D1). — Pass, 4 Dec (Claude
   as Haroon: 📤 button on Fazal's row, beside the Deactivate icon; the
   tooltip text "Hand over work…" read from the screen's code, since a
   browser tooltip does not show in a screenshot). Also on every other
   row except the two Marketing Users.
2. [Simple] Fazal's row → Deactivate (do not confirm). **Expected:** the
   pop-up reads "This person currently has:" with 2 direct reports (Fahad
   and Test - Sales Rep, after S1); 8 open
   Opportunities, with 1 next action on Opportunities; 1 overdue and 1
   not yet due customer-level next action(s); 1 open project, with 0 next
   actions on projects; 0 open marketing leads (D9); and an outlined
   "Hand over work…" button. Cancel; Fazal stays active. — Pass, 4 Dec
   (Claude as Haroon: pop-up "Deactivate "Fazal"?" shows exactly these
   counts and the button; Cancel pressed, Fazal still active). The pop-up
   says "2 direct reports" without naming them.
3. [Simple] Click the 📤 on Fazal's row (or the button in step 2).
   **Expected:** pop-up titled `Hand over work from "Fazal"`; it briefly
   says "Checking current work…", then shows tick-boxes (all ticked):
   "Open Opportunities (8), with their next actions (1)", "Open projects
   (1), with their next actions (0)", "Open marketing leads (0)"; and the
   choice "Customer-level next actions": "All (2)", "Only overdue (1)",
   "Only not yet due (1)", "None — they stay with this person". — Pass, 4
   Dec (Claude as Haroon: title, three tick-boxes ticked with the counts
   8/1, 1/0, 0, and the four choices with All (2) selected, as written).
   "Checking current work…" was too brief to catch; not seen. Differs from
   the plan's wording only by an extra: the blue "This will move to the
   receiver:" box is already shown before a person is picked (8
   Opportunities, 1 next action on Opportunities, 1 project, 0, 0 leads, 2
   customer-level next actions).
4. [Simple] Open the "Hand over to" picker (placeholder "Select a
   person"). **Expected:** entries read "Name · Role"; Test - Sales Rep
   is offered; Fazal himself, Test - Admin (switched off) and Marketing
   Users are not. — Pass, 4 Dec (Claude as Haroon: 10 entries — Test - Sales
   Rep, Fahad, Abdul Latheef P, Haroon Sidheeq, Rudrappa, Shruthi, Vivek,
   Nishad K V, Arun Adarsh, Basheer K — each "Name · Role"; not offered:
   Fazal, Test - Admin, the two Marketing Users).
5. [Complex: refusal, nothing saved] Pick Vivek, leave everything ticked,
   press Move. **Expected:** refused in the pop-up with "Vivek is in a
   different SBU from Fazal's work, so nothing was handed over." (D18);
   nothing moved (Fazal's counts in step 3 unchanged). — Pass, 4 Dec (Claude
   as Haroon, Basheer's yes before Move: red box in the pop-up, exact text
   "Vivek is in a different SBU from Fazal's work, so nothing was handed
   over."; pop-up stays open, ticks and counts unchanged — 8, 1, 1, 0, 2).
   Fazal's counts re-read on the next step 7 reopen.
6. [Complex: summary before saving] Pick Test - Sales Rep; keep
   Opportunities and projects ticked, untick marketing leads, choose
   "Only overdue". **Expected:** a blue box in the same pop-up, "This will
   move to Test - Sales Rep:", with 8 open Opportunities, 1 next
   action on Opportunities, 1 open project, 0 next actions on projects, 1
   customer-level next action, then "Won or Lost Opportunities and
   completed projects stay where they are. It is all or nothing." No clash
   list yet (it comes after the move, D6). — Pass, 4 Dec (Claude as
   Haroon, nothing saved: blue box "This will move to Test - Sales Rep:" —
   8 open Opportunities, 1 next action on Opportunities, 1 open project, 0
   next actions on projects, 1 customer-level next action; the marketing
   leads line is gone once unticked; closing sentence as written; no clash
   list). **Finding (small):** the red "Vivek is in a different SBU…"
   box from step 5 stayed on screen after picking Test - Sales Rep and
   changing the ticks; it should clear when the receiver or a tick changes.
   Code read 4 Dec: the box belongs to the shared form pop-up
   (`FormModal.tsx`), which clears its error only when it opens (line 63)
   and when Move is pressed again (line 74), never when a field changes —
   so every form in the app behaves this way, not only this one. Decision
   (Basheer, 4 Dec): document it; fix later as a small batched `fix:`
   (wording/behaviour, no change to what is saved), not now. If fixed, it
   is one change in `FormModal.tsx`, so check the other forms' pop-ups too.
7. [Complex: Dev write] Press Move. **Expected:** a second pop-up "Work
   handed over to Test - Sales Rep": "Moved 8 Opportunities, 1
   project, 0 marketing leads and 2 next actions." and a yellow note
   "Test - Sales Rep already had an open next action at these places,
   so now has two each:" listing "Customer: Aster DM" (D6); press Close.
   Reopen Fazal's hand-over: Open Opportunities (0), Open projects (0),
   "All (1)", "Only overdue (0)", "Only not yet due (1)". — Pass, 4 Dec
   (Claude as Haroon, Basheer's yes before Move: Test - Sales Rep, Imaging
   and projects ticked, leads unticked, "Only overdue". Second pop-up "Work
   handed over to Test - Sales Rep": "Moved 8 Opportunities, 1 project, 0
   marketing leads and 2 next actions." and the yellow note "Test - Sales
   Rep already had an open next action at these places, so now has two
   each:" with "Customer: Aster DM"; Close pressed. Reopened Fazal's
   hand-over: Opportunities (0) with next actions (0), projects (0) with
   (0), leads (0), All (1), Only overdue (0), Only not yet due (1); Cancel
   pressed, nothing moved).
8. [Simple] Open one moved Opportunity, "New USG m/c" (aster medicity).
   **Expected:** owner Test - Sales Rep. — Pass, 4 Dec (Claude as Haroon:
   Opportunity Pipeline, "New USG m/c", aster medicity, Negotiation, Active,
   ₹1.0 L, OWNER "Test - Sales Rep").
9. [Complex: history, cross-screen] Audit Log screen (ADMINISTRATION
   section of the menu), table "Work hand-over" (D8, D16). **Expected:** one
   "Added" line for the hand-over, today, labelled "Fazal · Test - Sales
   Rep" (the hand-over is its own record; the counts and list of what
   moved are in it). Each moved Opportunity, project and lead also has its
   own "Changed" line. — Pass, 4 Dec (Claude as Haroon: table "Work hand-over"
   has one "Added" line, 04 Dec 2026 06:58 am, "Fazal · Test - Sales Rep"
   (the plan's "Sales Manager" is the old name), changed by Haroon Sidheeq;
   its fields show 8 Opportunities, 1 project, 0 leads, 2 next actions and
   the lists. "Opportunity" table: "Changed" lines owner_id Fazal → Test -
   Sales Rep (seen on several, e.g. New USG msg, Usg upgrade ×2). "Project"
   table: one "Changed" line, owner_id Fazal → Test - Sales Rep. Leads: none
   moved, so none to see. Not counted one by one: all 8 Opportunity lines).
   **Finding (small):** the hand-over card's "items" field shows as raw
   machine text (ids and lists run together), hard to read. Fix: screen
   only, show short readable lines; saved data unchanged. Batched with the
   other small fixes (Basheer, 4 Dec).
10. [Complex: cross-screen] Fazal's own past visits (any screen listing
    his activities) and the split shares on his Opportunities.
    **Expected:** still 15 visits and calls in Fazal's name; 3 split
    shares still his (D3). — Pass, 4 Dec (by a read-only Dev query as
    Haroon with all three session settings checked, rolled back — no
    screen lists one person's activities across customers, so not by
    screen; script in the session scratchpad). Fazal: 15 activity rows
    created before 4 Dec, all still his (2 calls, 1 visit, 2 conference/expo,
    8 manager notes, 3 relationship-support, minus today's visit = the 15),
    plus the 1 visit S3 logged today (4 Dec) = 16 now; 3 split shares, still
    his. Test - Sales Rep: only his own S2 visit from today, 0 before, 0
    split shares. Wording: the plan's "15 visits and calls" is all activity
    types, not only visits and calls.)
11. [Complex: phone layout] Phone width (390, 768, 1280 px), User
    Directory → Rudrappa's 📤 (Fazal's is empty now): the picker, every
    tick-box and radio, and the blue summary box (pick Test - Sales
    Rep, do not press Move); then Rudrappa's Deactivate pop-up (do not
    confirm). The "Work handed over" pop-up and the 12 bell pop-up are
    checked at the three widths in steps 12 and 20. **Expected:** as the
    plan's "On a phone" says — picker, then one block per group with count
    and tick, Move at the bottom; Deactivate counts one line each; nothing
    runs past the card. **Pass (4 Dec).** Checked in a fixed-width frame of
    the app (390 and 768 px frames, and a 1280 px frame shown scaled down),
    because the browser window here cannot go below 500 px or reach 1280 px.
    Hand-over pop-up with Test - Sales Rep picked (Move not pressed):
    390 px — card 390 wide, nothing past its edge, Move in view (bottom of
    the frame); 768 and 1280 px — card 448 wide, centred, nothing past its
    edge, Move in view, the list scrolls inside the card. Deactivate pop-up
    for Rudrappa (Cancel, not confirmed): same card widths, no overflow at
    any of the three; five lines, one per count ("0 direct reports", "1 open
    Opportunity, with 0 next actions on Opportunities", "0 overdue and 0
    not yet due customer-level next actions", "0 open projects, with 0 next
    actions on projects", "1 open marketing lead") plus the explanation.
    While driving the frame, an Edit User form opened twice (my clicks, not
    the Deactivate button: its code stops the click reaching the row); I
    cancelled it each time, nothing was saved. Not a finding. —

## B — As Test - Sales Rep (the receiver)

12. [Complex: cross-screen] Notifications bell. **Expected:** one
    notification for the whole hand-over (D7), not eight, reading "Haroon
    Sidheeq handed Fazal's work over to you" (D17). Click it: the pop-up
    "What was handed to you" opens, read-only: "From Fazal · <date time>",
    then groups "Opportunities (8)", "Projects (1)", "Next actions (2)"
    (entries "<target> — <text> (due 9 Sep 2026)"); no "Marketing leads"
    group, since there were none (D14). The notification is marked read.
    Check the bell line and this pop-up at the three widths too. **Pass
    (4 Dec, signed in as Test - Sales Rep by Basheer).** Bell: one
    notification "Haroon Sidheeq handed Fazal's work over to you" (4 Dec,
    06:58 am), bold with a red dot before opening; after opening it, the
    line is no longer bold and the red dot is gone (read). Pop-up "What was
    handed to you": "From Fazal · 4 Dec 2026, 06:58 am"; Opportunities (8)
    (New opportunity; New opportunity for hospital pick; New oppotunity
    fast track; New USG m/c; New USG msg; Test opportunity; Usg upgrade ×2);
    Projects (1) (New project to test the new hospital picker); Next
    actions (2) ("New opportunity for hospital pick — Follow up (due 10
    Sept 2026)", "Aster DM — No next action (due 9 Sept 2026)"); no
    "Marketing leads" group. Wording difference from the plan: the screen
    writes "Sept", the plan said "Sep" (plan text, not the app). The
    second line's text "No next action" is the saved text of that next
    action — to confirm in step 13. Widths (fixed-width frames, as step
    11): bell line inside its card and the card inside the window at 390,
    768 and 1280 px; pop-up card 326, 600 and 600 wide, nothing past its
    edge, Close in view. —
13. [Simple] My Work → next actions. **Expected:** the moved ones — "Follow
    up" on "New opportunity for hospital pick" (Al Shifa Hospital
    Perinthalmanna), due 10 Sep 2026, and Aster DM due 9 Sep 2026 — with
    wording and dates unchanged (D11), plus his own from S2. **Pass
    (4 Dec).** My Work → Next actions → Overdue: 2 rows — "No next action"
    at Aster DM (86 days overdue) and "Follow up" at Al Shifa Hospital
    Perinthalmanna on "New opportunity for hospital pick" (85 days
    overdue); the day counts match due 9 and 10 Sept 2026 against 4 Dec.
    The Next Actions screen: Pending (3) — the same two (Owner: Test -
    Sales Rep, Logged by: Fazal, due 9 Sept and 10 Sept 2026) and "Hand-over
    test — receiver's own" at Aster DM (due 11 Dec 2026, owner and logger
    Test - Sales Rep). His own one is not in My Work's two lists: due 11
    Dec is neither this week nor overdue, and those are the two lists
    (by their names; code not read). —
14. [Simple] Opportunity list. **Expected:** the 8 Opportunities, owner
    Test - Sales Rep. **Pass (4 Dec).** Opportunity Pipeline → List: 8 rows,
    all "Test - Sales Rep", ACTIVE, the same names as the bell pop-up (New
    oppotunity fast track and New USG m/c at Negotiation; the other six at
    Lead). —
15. [Simple] Projects list. **Expected:** "New project to test the new
    hospital picker" (Aster DM). **Pass (4 Dec).** Account Management →
    Projects, searched "hospital picker": one row, "New project to test the
    new hospital picker", Aster DM, Active, Owner: Test - Sales Rep. —
16. [Complex: one-open-next-action guard] Try to log a new visit at Aster
    DM, customer level. **Expected:** refused with "There is an open next
    action on this customer for this person. Close it, saying what
    happened, instead of logging a new activity." (the word after "this"
    is read at run time — `activity/service.py`, level "customer").
    Do not log it. **Pass, with a wording difference (4 Dec, Basheer's yes
    first).** + LOG → account Aster DM, type Call (default), Opportunity
    "None — customer-level": the form itself stopped it before any save. It
    shows "You have open next actions on this customer. Close them, saying
    what happened, instead of logging a new activity." and lists both open
    ones — "No next action — due 9 Sept 2026" (the handed-over one) and
    "Hand-over test — receiver's own — due 11 Dec 2026". The usual save
    button is replaced by "CLOSE NEXT ACTION"; there was no LOG button to
    press, so nothing was sent and the server's message (the text this step
    expected, `activity/service.py` line 226) was not seen on the screen.
    I cancelled the form; nothing saved. Observation: the handed-over open
    next action counts as the receiver's own and blocks a new log. —

## C — Hide checks (Shruthi, a Marketing User's row) and as Fazal

17. [Simple] As Shruthi (Area Manager): look at the menu. **Expected:**
    there is no "User Directory" at all, so no way to reach "Hand over
    work…" (D2). **Pass (4 Dec, Basheer signed in as Shruthi, Area Manager,
    Bangalore, Imaging).** Whole menu read from the page: Sales Execution
    (My Work, Account Management, Opportunity Pipeline, Marketing Lead
    Queue, Next Actions, Insights Dashboard, Target & Coverage Planning,
    Product Catalog) and Reports (Daily Activity Report, Stagnant
    Opportunities, Customer with No Activity, Opportunities On Hold,
    Product Performance, Pipeline Report, Sales Report, Sales Loss
    Report). No "User Directory", no admin section, and the words "Hand
    over work" appear nowhere on the page. —
18. [Simple] As Haroon, User Directory → the row of "Marketing Test User"
    (active Marketing User on Dev, 3 Dec). **Expected:** no 📤 on that row
    (D15), and its Deactivate pop-up has no "Hand over work…" button. Do
    not deactivate. **Pass (4 Dec, Basheer signed in as Haroon, General
    Manager; Claude read it).** User Directory: "Marketing Test User"
    row shows only the red Deactivate icon, no 📤 (the other rows
    — Test - Sales Rep, Fahad, Fazal, Abdul Latheef P, Haroon, Rudrappa —
    have it). Its Deactivate pop-up lists 0 direct reports, 0 Opportunities,
    0 customer-level next actions, 0 projects, 0 marketing leads, and has
    only Cancel and Deactivate, no "Hand over work…". Cancelled; nothing
    saved. (Another Marketing User row, "Marketing User", also has no 📤.) —
19. [Simple] As Fazal: My Work → next actions. **Expected:** only "Hand-over
    test — not yet due" (Al Shifa Hospital Perinthalmanna) is left.
    **Pass (4 Dec, Basheer signed in as Fazal, Area Manager, Kasaragod,
    Imaging; Claude read it).** Next Actions screen, Pending (1): "Hand-over
    test — not yet due", Al Shifa Hospital Perinthalmanna, due 11 Dec 2026,
    owner Fazal. Nothing else pending. (My Work → Next actions tab shows 0
    because it lists only this week's and overdue ones.) **Run order
    changed (agreed 4 Dec):** 19 first (it has to come before 22), then
    Haroon's 18, 20, 21, 22. —

## D — As Haroon: second case (Rudrappa, leads only) and putting Dev back

20. [Complex: Dev write] 📤 on Rudrappa's row → Test - Sales Rep;
    untick Opportunities and projects, keep "Open marketing leads (1)"
    ticked, choose "None — they stay with this person", press Move.
    **Expected:** "Work handed over" pop-up: "Moved 0 Opportunities, 0
    projects, 1 marketing lead and 0 next actions."; his Opportunity "Good
    Marketing lead" (another hospital) stays his (an unticked group does
    not move). Check this pop-up at the three widths too.
    **Pass for the move (4 Dec, Basheer clicked as Haroon).** Pop-up read
    "Moved 0 Opportunities, 0 projects, 1 marketing lead and 0 next
    actions." Line under it, confirmed by Basheer afterwards: "No clashes
    with Test - Sales Rep's existing next actions." (matches
    `HandOverWorkDialog.tsx` 224–241). Opportunity Pipeline
    → List, owner Rudrappa: "Good Marketing lead" (another hospital) still
    his (read by Claude in the browser). **The three-width check of the
    pop-up was not done here; it moved to step 22's two pop-ups and passed
    there (4 Dec).** —
21. [Simple] Insights Dashboard → Overdue tab, and My Work → Next actions
    tab (the weekly follow-up view), filtered to Test - Sales Rep.
    **Expected:** the moved Aster DM next action shows under him, not under
    Fazal. **Pass (4 Dec, Claude read it as Haroon).** Insights Dashboard
    → Overdue: Test - Sales Rep 2 overdue next actions; Fazal is not in
    the list at all (0 overdue). My Work (Showing: Test - Sales Rep) →
    Next actions → Overdue next actions · 2: "No next action", customer
    Aster DM, 86 days overdue (the moved customer-level one), and "Follow
    up", Al Shifa Hospital Perinthalmanna, "New opportunity for hospital
    pick", 85 days overdue. (Plan wording fixed 4 Dec: it said "Reports";
    Basheer: the screen is Insights Dashboard → Overdue and the weekly
    follow-up is My Work's Next actions tab. The "Next actions due this
    week" list there was not opened in this run.) —
22. [Complex: Dev write, put back] Hand everything from Test - Sales
    Rep back: the lead to Rudrappa (leads only), then to Fazal with
    Opportunities, projects and customer-level "Only overdue" chosen (so
    the receiver's own S2 next action, not yet due, stays). **Expected:**
    Fazal back to 8 Opportunities, 1 project and his next actions;
    Rudrappa back to 1 lead. Then, as Test - Sales Rep, close his S2
    next action; as Haroon, switch him off again. Hand-over rows and
    bell messages stay on Dev (permanent).
    **Parts A–C Pass (4 Dec, Basheer clicked as Haroon).** A: lead back to
    Rudrappa as described (Opportunities and projects unticked, customer-
    level "None"). B: form summary read "8 open Opportunities, 1 next action
    on Opportunities, 1 open project, 0 next actions on projects, 1
    customer-level next action"; pop-up "Work handed over to Fazal — Moved 8
    Opportunities, 1 project, 0 marketing leads and 2 next actions. No
    clashes with Fazal's existing next actions." C (📤 forms read, then
    cancelled): Rudrappa 1 open Opportunity, 0 next actions, 1 open marketing
    lead; Fazal 8 open Opportunities, 1 next action on Opportunities, 1
    open project, 0 marketing leads, 2 customer-level next actions (so 3 in
    all, as before). Three-width pop-up check (390, 768, 1280 px) on both
    pop-ups A and B: Pass (Basheer).
    **Part D Pass (4 Dec, Basheer).** As Test - Sales Rep, "Hand-over test —
    receiver's own" marked complete; the screen required a follow-up, so he
    was left with one new pending next action (plan did not expect this;
    closing one always needs a follow-up). Extra hand-over, as Haroon,
    Test - Sales Rep → Fazal, only customer-level next actions ("All"),
    everything else unticked: pop-up "Moved 0 Opportunities, 0 projects, 0
    marketing leads and 1 next action. Fazal already had an open next
    action at these places, so now has two each: Customer: Aster DM" —
    the clash warning shown for real. Then Haroon → User Directory →
    Deactivate Test - Sales Rep: pop-up all 0 (0 direct reports, 0
    Opportunities, 0 customer-level next actions, 0 projects, 0 marketing
    leads); Deactivate went through. Left on Dev: Fazal holds one extra
    open follow-up at Aster DM (two there); one more hand-over row than the
    plan listed (the extra one); bell messages. **Step 22 Pass.** —

## E (added 4 Dec) — red-box check after the 22 steps: a gap found, fixed, retest pending

All 22 steps: 22 of 22 Pass (4 Dec). The check of the batched red-box fix
(step 6 finding) was run by Basheer as Haroon on Fazal's pop-up and found
a real gap in the SBU rule:

- **What happened:** with "Open Opportunities" unticked (Basheer meant to
  untick "Open marketing leads" — step wording in chat), Fazal (Imaging) →
  Vivek (Critical Care) went through: "Moved 0 Opportunities, 1 project, 0
  marketing leads and 3 next actions. No clashes with Vivek's existing next
  actions." Audit Log, 4 Dec 03:38 pm: the project's owner Fazal → Vivek and
  3 customer-level next actions (Aster DM "No next action" 09 Sept; Aster DM
  "Follw up with the doctor" 05 Dec; Al Shifa Hospital Perinthalmanna
  "Hand-over test — not yet due" 11 Dec). Cause (code read): the SBU check
  (D5) looked only at Opportunities and marketing leads; a project and
  customer-level next actions carry no SBU, so nothing was checked. Basheer's
  expectation: nothing of Fazal's may go to another SBU.
- **Decision:** plan D19 (Basheer, 4 Dec): giver and receiver both with an
  SBU and different → whole hand-over refused whatever is ticked; a giver
  with no SBU keeps the per-Opportunity and per-lead check; a General Manager
  or Admin receiver stays exempt; option A — not covered, accepted: a no-SBU
  giver moving only project and customer-level next actions, and a single
  project's owner edit on the Project screen.
- **Built:** `c2bb9e6` (D18 wording + D19 rule, `organization/service.py` + 4
  tests; pytest 1971 passed, ruff clean) and `433fd1f` (D17 bell wording,
  red-box clear, Audit Log lines; tsc and lint clean); both pushed 5 Dec.
- **Dev put back (Basheer, 4 Dec, through the app):** project owner changed
  to Fazal on the Project's Edit pop-up (Audit Log shows Vivek → Fazal);
  hand-over Vivek → Fazal with only "Only not yet due (2)": "Moved 0
  Opportunities, 0 projects, 0 marketing leads and 2 next actions. No clashes
  with Fazal's existing next actions." (04:13 pm; no clash, since those
  places had moved to Vivek.) A full undo was not possible: Vivek's pop-up
  before it read 0 Opportunities (2 next actions on Opportunities), 4 open
  projects, 0 leads, customer-level All 4 / overdue 2 / not yet due 2, so
  the third next action (Aster DM, 09 Sept, overdue) could not be separated
  from Vivek's own overdue one. **Left on Dev:** Vivek holds that 1 overdue
  next action; two extra hand-over rows (Fazal → Vivek 03:38 pm, Vivek →
  Fazal 04:13 pm).
- **Also checked, read-only (Claude, Haroon, Audit Log):** the "Work
  hand-over" card shows readable lines — Opportunities, Projects, Next
  actions ("Customer Aster DM — "No next action", due 09 Sept 2026"), "done
  at" as "04 Dec 2026, 10:29 am", ids hidden in `items` (Pass, batched fix).
- **E1 [Complex: refusal, nothing saved] — Pass (Basheer, as Haroon, 5 Dec;
  Dev backend started 08:01, after the D19 edit at 18:30 on 4 Dec):** Hand over work on Fazal →
  Vivek with Opportunities unticked and projects ticked. **Expected:** the
  red box "Vivek is in a different SBU from Fazal's work, so nothing was
  handed over."; nothing moves. Then with Opportunities ticked.
- **E2 [Complex: red box clears] — Pass (Basheer, as Haroon, 5 Dec; the full
  list of 6 checks across E1–E2, as Basheer reported):** keep
  Opportunities ticked. Fazal → Vivek, Move → red box; untick "Open
  marketing leads" → box clears; Move → box returns; pick Rudrappa → clears;
  Vivek, Move, then "Only overdue" → clears; Cancel (never Move with
  Rudrappa; Test - Sales Rep is deactivated, so not in the list).
- **E3 [Simple] — Pending:** a hand-over inside one SBU (an Imaging giver to
  an Imaging receiver) and to a General Manager or Admin still works — covered
  by the new tests; Dev check optional.

Test run: 22 of 22 (100 %); E1–E2 Pass; E3 optional (covered by tests).
