<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Demo Qualification — Manual E2E Test Plan

**Covers:** `docs/Demo-Qualification-Implementation-Plan.md`, build steps
1–5 (N1–N22, D1–D8 of the paper). Written 2026-11-30, ahead of the build;
steps 2, 6, 14, 15, 26, 38 and 53–56 reworded 2026-12-05 for the replan
(N17 "On from" date, N21, N22).
**Built:** not yet built.
**Where:** Dev.

**What this run proves.** With the switch off, nothing changes for reps.
With it on, an Opportunity for a ticked product can't move to Demo until
its checklist is filled in and the rep's own manager approves it, or the
GM approves it at once as urgent. The demo outcome is then needed to move
past Demo, and approved demos show on Target vs Actuals. Repeat orders,
Fast-Tracked Opportunities and unticked products are not affected. The
run creates nine test Opportunities, all named "zz DQ …", all at Aster
MIMS Calicut and owned by Fahad, and changes one product's tick box.

**Checklist questions are placeholders.** The final questions come from
Basheer, Haroon and Pranav (D12). Section A adds three made-up questions
so the run can go ahead; this plan is updated once the real list is in.

## Questions found while writing this plan — all decided

All four answered by Basheer on 2026-11-30 and recorded in the
implementation plan as N13–N16; the steps below already follow them.

- **Q1. Opportunities at Demo with no demo end date on switch-on day.**
  N7 covers a demo that has ended and one that hasn't. Six of the eight
  open Opportunities at Demo on Dev have no end date at all. Treat them
  as "not ended" (checklist and approval needed before moving on) or
  leave them as they are? **Decided: "not ended"** (Basheer, 2026-11-30;
  plan N13).
- **Q2. Demos that ended before switch-on.** N7 leaves them as they are.
  Do they still need the demo outcome (N6) to move past Demo?
  **Decided: no** (Basheer, 2026-11-30; plan N14).
- **Q3. Which Opportunities need the demo outcome.** Is N6's outcome
  needed for every Opportunity moving past Demo, or only those whose
  checklist applies (a ticked product)? **Decided: only those; a ticked
  product added at Demo blocks moving past Demo until approved**
  (Basheer, 2026-11-30; plan N15).
- **Q4. Creating an Opportunity straight at Demo** (New Opportunity
  pop-up or converting a marketing lead) for a ticked product. D3 says it
  goes through the checklist and approval before the demo. Refuse it
  ("create it at Qualified first"), or allow it and block it past Demo
  until approved, as N7 does? **Decided: allow; the checklist is filled
  in the pop-up and sent on save** (Basheer, 2026-11-30; plan N16).

## Checked against live data

Checked read-only on Dev, 2026-11-30, with the database's admin
connection (it sees every row, so there are no access settings to set),
read-only and rolled back. Re-run at P2 just before the run.

- **Who sees:** testers Fahad (Sales Staff, Imaging, manager Fazal),
  Fazal (Area Manager, Imaging, manager Haroon Sidheeq), Haroon Sidheeq
  (General Manager). Hide-check people: Shruthi (Area Manager, Imaging,
  not Fahad's manager) must NOT be offered Approve or Reject, nor get
  Fahad's checklists in "Demos to approve"; Fahad and Fazal must NOT see
  the Configuration screen.
- **Who can approve:** Fahad's checklists: Fazal (his manager) or any
  General Manager; on Dev the only General Manager is Haroon Sidheeq. The
  GM urgent override: Haroon Sidheeq.
- **Who can save:** Fahad owns all nine test Opportunities. Configuration,
  the question editor and the Product Catalog tick box: Admin (Abdul
  Latheef P) and General Manager (Haroon Sidheeq).
- **Existing values:** Fahad has 6 open Opportunities, none at Lead or
  Qualified, so the test creates its own. Open Opportunities: Imaging 3 at
  Qualified and 8 at Demo, Critical Care 1 at Qualified and 0 at Demo.
  None of the 8 at Demo has SonoScape S80 USG Machine. 6 of the 8 have no
  demo end date (Q1). The only open repeat-order or Fast-Tracked
  Opportunity at Lead, Qualified or Demo is "USG M/c - Test Aug 18"
  (Aster MIMS Calicut), Fast-Tracked, with SonoScape E2, so the test
  makes its own. "Sonoscape S80 interest" (Baby Memorial Hospital):
  Basheer K's, Qualified, SonoScape S80 USG Machine, no demo dates.

Not yet built: button labels and messages below come from the
implementation plan. At the pre-E2E review they are checked against the
code and corrected here before step P1.

## Figures and sources

- Fahad, Fazal, Shruthi, Haroon Sidheeq, Rudrappa, Abdul Latheef P: roles, SBUs, managers — Dev query, 2026-11-30
- Fahad's 6 open Opportunities, none at Lead or Qualified — Dev query, 2026-11-30
- Open Opportunities by SBU and stage (Imaging 3 Qualified, 8 Demo; Critical Care 1 Qualified, 0 Demo) — Dev query, 2026-11-30
- 6 of 8 at Demo with no demo end date — counted from the Dev query output, 2026-11-30
- "USG M/c - Test Aug 18" (Aster MIMS Calicut), Fast-Tracked, SonoScape E2 — Dev query, 2026-11-30
- "Sonoscape S80 interest" (Baby Memorial Hospital), Basheer K, Qualified, SonoScape S80 USG Machine — Dev query, 2026-11-30
- Products SonoScape S80 USG Machine and SonoScape E1 EXP Portable USG Machine, both Imaging — Dev query, 2026-11-30
- 13 lead sources including REPEAT_ORDER — Dev query, 2026-11-30
- Today's demo gate (demo start date only, waived for Repeat Order and Fast-Track) — `backend/app/domains/opportunity/validators.py:90-95`, read 2026-11-30
- Demo dates 1 Dec – 31 Dec 2026 fall in 2026-Q3 (Oct–Dec) — `scripts/quarter.py 2026-12-01`, 2026-11-30
- Test Opportunity names, hospital choice, demo dates, rejection and override reasons, the three checklist questions — made-up examples
- Approved demos count, by demo end date, for the owner; created at Clinical Evaluation needs no approval — implementation plan section 1 and D5, D6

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
All nine test Opportunities: hospital Aster MIMS Calicut, SBU Imaging,
owner Fahad, lead source Referral unless the step says otherwise.

## Pre-flight

- P1. [Simple] Dev backend restarted since the feature's last backend change; Dev `alembic current` = head. —
- P2. [Simple] Claude re-runs the read-only Dev check above and picks the marketing lead for step 28. —
- P3. [Simple] The switch "Demo qualification" is off on Dev at the start. —

## A — Setup, as Haroon Sidheeq (General Manager), switch off

1. [Simple] Open the Administration menu. **Expected:** a "Configuration" item. —
2. [Simple] Open Configuration. **Expected:** one feature, "Demo qualification", with a line on what it does, its "On from" date empty (off). It offers one company-wide date, no per-SBU choice (N11, N17). —
3. [Complex: multi-step] Open the checklist question editor for Imaging. Add: (1) "Is the budget approved?", yes/no, required; (2) "Who signs off the purchase?", text, required; (3) "When do they expect to order?", choice: This quarter / Next quarter / Later, not required. Use the arrows to move (3) to the top, then back. Save, leave, reopen. **Expected:** the three questions in order 1, 2, 3, as entered. —
4. [Simple] Product Catalog → Edit Product on "SonoScape S80 USG Machine". Tick "Needs customer qualification before a demo"; save; reopen. **Expected:** ticked. —
5. [Simple] Product Catalog → Edit Product on "SonoScape E1 EXP Portable USG Machine". **Expected:** the tick box is there and unticked; close without saving. —
6. [Complex: phone layout] Phone width, Administration → Configuration. **Expected:** one block per feature: name, a line on what it does, and its "On from" date (blank when off); nothing runs past the card. —
7. [Complex: phone layout] Phone width, the checklist question editor, every question opened. **Expected:** one block per question: wording, answer type, required, up/down arrows; nothing runs past the card. —
8. [Complex: phone layout] Phone width, Product Catalog → Add Product and Edit Product pop-ups. **Expected:** the new tick box on its own row; nothing squashed. —

## B — Switch off, as Fahad

9. [Simple] Administration menu. **Expected:** no Configuration item (hide-check). —
10. [Complex: multi-step] New Opportunity "zz DQ off" (Aster MIMS Calicut), Qualified, product SonoScape S80 USG Machine, indicative value 30. Open it. **Expected:** saves; no checklist is asked for. —
11. [Simple] Edit "zz DQ off" (Aster MIMS Calicut): demo start 1 Dec 2026, demo end 31 Dec 2026, stage Demo; save. **Expected:** saves, as today. —
12. [Simple] On "zz DQ off" (Aster MIMS Calicut), record the demo outcome "Positive", note "Liked the image quality"; save. **Expected:** saves; the outcome shows (N6: optional and recordable while off). —
13. [Complex: multi-step] New Opportunity "zz DQ ended" (Aster MIMS Calicut), Qualified, SonoScape S80 USG Machine, indicative value 30; then Edit: demo start 20 Nov 2026, demo end 25 Nov 2026, stage Demo; save. **Expected:** saves. Used in section F (a demo that ended before switch-on). —

## C — Switch on, as Haroon Sidheeq

14. [Simple] Configuration → "Demo qualification": turn it on (fills in today's date); save. **Expected:** shows on, "On from <today>" (N17). —
15. [Simple] Audit Log, newest first. **Expected:** a row for the change: Haroon Sidheeq, today, off → on from <today> (N9). —

## D — Switch on, as Fahad

16. [Complex: multi-step] New Opportunity "zz DQ main" (Aster MIMS Calicut), Qualified, SonoScape S80 USG Machine, indicative value 30. Open it. **Expected:** a "Demo checklist" card, status "Not started", the three questions in order, "Send for approval" at the bottom. —
17. [Simple] Edit "zz DQ main" (Aster MIMS Calicut): demo start 2 Dec 2026, demo end 3 Dec 2026, stage Demo; save. **Expected:** refused, with a message that the demo checklist must be approved first; the stage stays Qualified. —
18. [Complex: cross-screen] Pipeline board: drag "zz DQ main" (Aster MIMS Calicut) from Qualified to Demo. **Expected:** refused with the same message; the card goes back to Qualified. —
19. [Simple] On "zz DQ main" (Aster MIMS Calicut), answer question 1 only, "Send for approval". **Expected:** refused: question 2 is required. —
20. [Simple] Answer question 1 "Yes", question 2 "Medical Superintendent", leave question 3 empty; "Send for approval". **Expected:** status "Waiting for Fazal". —
21. [Complex: multi-step] New Opportunity "zz DQ unticked" (Aster MIMS Calicut), Qualified, SonoScape E1 EXP Portable USG Machine, indicative value 20; then Edit: demo start 2 Dec 2026, stage Demo; save. **Expected:** no checklist card; saves to Demo as today. —
22. [Complex: multi-step] New Opportunity "zz DQ repeat" (Aster MIMS Calicut), lead source REPEAT_ORDER, Qualified, SonoScape S80 USG Machine, indicative value 30; then Edit: stage Demo; save. **Expected:** no checklist card; no demo-date boxes; saves (repeat orders skip it, D7). —
23. [Complex: multi-step] New Opportunity "zz DQ urgent" (Aster MIMS Calicut), Qualified, SonoScape S80 USG Machine, indicative value 30. Edit: demo start 4 Dec 2026, demo end 4 Dec 2026; save. Then Edit: lead source REPEAT_ORDER; save. **Expected:** the first save works; the second is refused: an Opportunity with a demo date needs an approved checklist before it can be a repeat order (D7). —
24. [Simple] On "zz DQ urgent" (Aster MIMS Calicut), answer questions 1 and 2, "Send for approval". **Expected:** "Waiting for Fazal". —
25. [Complex: multi-step] New Opportunity "zz DQ fasttrack" (Aster MIMS Calicut), Qualified, SonoScape S80 USG Machine, indicative value 30; Fast-Track it as today (approved by Fazal, any listed reason), then Edit: stage Negotiation; save. **Expected:** saves with no checklist and no demo outcome; Fast-Track skips the demo (plan section 4). —
26. [Complex: multi-step] New Opportunity "zz DQ at clinical" (Aster MIMS Calicut), created straight at Clinical Evaluation, SonoScape S80 USG Machine, indicative value 30. Try to save with the checklist empty, then fill questions 1 and 2 and save. **Expected:** the pop-up asks for the checklist; the empty save is refused; the filled one saves with no approval asked for, and its Demo checklist card shows "Recorded" (D6, N21). —
27. [Complex: multi-step] New Opportunity "zz DQ at demo" (Aster MIMS Calicut), created straight at Demo, SonoScape S80 USG Machine, indicative value 30, demo start 5 Dec 2026, demo end 5 Dec 2026. Fill questions 1 and 2 in the pop-up; save. Then Edit: stage Clinical Evaluation; save. **Expected:** the pop-up asks for the checklist; the Opportunity saves at Demo with "Waiting for Fazal" (N16); the move to Clinical Evaluation is refused until approved. —
28. [Complex: cross-screen] Marketing Leads: open a lead assigned to Fahad (picked at P2), start "Convert", choose stage Demo and SonoScape S80 USG Machine. **Expected:** the pop-up asks for the checklist, as in step 27. Cancel without saving; the lead stays unconverted. —
29. [Complex: phone layout] Phone width, "zz DQ main" (Aster MIMS Calicut) → Demo checklist card, every question opened. **Expected:** one question per row, the answer below it, full width; the status line; "Send for approval" at the bottom; nothing runs past the card. —
30. [Complex: phone layout] Phone width, the New Opportunity pop-up at Clinical Evaluation with the checklist showing. **Expected:** questions full width; nothing squashed. —

## E — Approval, by login

As Shruthi (hide-check):

31. [Complex: cross-role] My Work; then open "zz DQ main" (Aster MIMS Calicut) if Shruthi can see it; then the bell. **Expected:** no "Demos to approve" list; no Approve or Reject on the checklist card; no bell notice about it. —

As Fazal:

32. [Simple] The bell. **Expected:** notices that Fahad sent "zz DQ main", "zz DQ urgent" and "zz DQ at demo" (all Aster MIMS Calicut) for approval. —
33. [Simple] My Work → "Demos to approve". **Expected:** "zz DQ main", "zz DQ urgent" and "zz DQ at demo" (all Aster MIMS Calicut), rep Fahad, demo dates 2 Dec, 4 Dec and 5 Dec, each with "Open". —
34. [Complex: multi-step] Open "zz DQ main" (Aster MIMS Calicut) → "Reject" with no reason; then with reason "Budget not confirmed — check with the purchase committee". **Expected:** the empty reject is refused; the second shows "Rejected: Budget not confirmed — check with the purchase committee"; it leaves "Demos to approve". —
35. [Complex: phone layout] Phone width, My Work → "Demos to approve". **Expected:** one block per Opportunity: name (hospital), rep, demo date, "Open"; nothing runs past the card. —

As Fahad:

36. [Complex: multi-step] Bell: the rejection notice. Open "zz DQ main" (Aster MIMS Calicut), change question 2 to "Purchase committee", "Send for approval". **Expected:** notice shows the reason; status back to "Waiting for Fazal". —

As Fazal:

37. [Simple] Open "zz DQ main" (Aster MIMS Calicut) → "Approve". **Expected:** "Approved by Fazal on <today>"; it leaves "Demos to approve". —

As Haroon Sidheeq:

38. [Complex: multi-step] Open "zz DQ urgent" (Aster MIMS Calicut) → GM urgent override with no reason; then with reason "Customer's committee meets on 4 Dec". **Expected:** the empty one is refused; the second shows approved, marked urgent, by Haroon Sidheeq, not Fazal, who was asked (N4, N22). —
39. [Complex: multi-step] Checklist question editor, Imaging: change question 1 to "Is the budget approved by the purchase committee?"; save. Open "zz DQ main" (Aster MIMS Calicut). **Expected:** its saved answer still shows the old wording "Is the budget approved?" (N1). —

As Fazal:

40. [Simple] The bell; My Work. **Expected:** a notice that Haroon Sidheeq approved "zz DQ urgent" (Aster MIMS Calicut) as urgent, with the reason; it is no longer in "Demos to approve". —

## F — Moving past Demo, as Fahad

41. [Simple] Edit "zz DQ main" (Aster MIMS Calicut): stage Demo; save. **Expected:** saves now that it is approved. —
42. [Simple] Edit "zz DQ main" (Aster MIMS Calicut): stage Clinical Evaluation, no demo outcome; save. **Expected:** refused: the demo outcome is required (N6). —
43. [Simple] Record outcome "Needs follow-up", note "Wants a second look with the radiologist"; stage Clinical Evaluation; save. **Expected:** saves. —
44. [Simple] Edit "zz DQ off" (Aster MIMS Calicut), at Demo since section B, demo ending 31 Dec: stage Clinical Evaluation; save. **Expected:** refused until its checklist is approved (N7, demo not ended). —
45. [Simple] Edit "zz DQ ended" (Aster MIMS Calicut), demo ended 25 Nov: stage Clinical Evaluation, no outcome; save. **Expected:** saves; it is left as it is (N14). —
46. [Complex: multi-step] Edit "zz DQ unticked" (Aster MIMS Calicut), at Demo: add product SonoScape S80 USG Machine; save; then stage Clinical Evaluation; save. Then remove the S80 line; save; then stage Clinical Evaluation, no outcome; save. **Expected:** adding S80 saves, but the move is refused until a checklist is approved (N15); with S80 removed, the move saves with no outcome asked for (N15). —
47. [Simple] Open "Sonoscape S80 interest" (Baby Memorial Hospital), Basheer K's, at Qualified; do not edit. **Expected:** the Demo checklist card shows "Not started" (switch-on day, N7). —
48. [Complex: phone layout] Phone width, "zz DQ main" (Aster MIMS Calicut) → demo outcome. **Expected:** three choice buttons stacked, the note below; nothing runs past the card. —

## G — Reports, as Haroon Sidheeq

49. [Complex: cross-screen] Target vs Actuals, Quarter view, 2026-Q3 (Oct–Dec). **Expected:** "Qualified demos" column; Fahad's row 2 ("zz DQ main" ends 3 Dec, "zz DQ urgent" 4 Dec). "zz DQ off", "zz DQ ended", "zz DQ at demo" (not approved) and "zz DQ at clinical" (no approval) don't count. —
50. [Simple] Target vs Actuals, Year view, 2026–27. **Expected:** Fahad's "Qualified demos" 2. —
51. [Simple] Pipeline Report and Stagnant Opportunities: open a drill-down that lists an Opportunity at Demo, then open that Opportunity. **Expected:** both open as before (plan section 3b). —
52. [Complex: phone layout] Phone width, Target vs Actuals, Quarter view. **Expected:** the new column fits the card or table layout; nothing runs past the card. —

## H — Turn-on date and leaving it off, as Haroon Sidheeq

53. [Complex: multi-step] Configuration: clear "Demo qualification"'s "On from" date; save. Then try yesterday's date; then tomorrow's; save. **Expected:** off after the first save; yesterday is refused; then it shows "Turns on <tomorrow, e.g. 6 Dec>"; Audit Log has the changes (N12, N17). —
54. [Simple] As whoever is logged in: Edit "zz DQ off" (Aster MIMS Calicut): stage Clinical Evaluation; save, then set it back to Demo. **Expected:** both save (feature off until tomorrow). —
55. [Simple] Configuration: set the "On from" date to today; save. **Expected:** "Demo qualification" now shows on. —
56. [Simple] Configuration: clear the "On from" date; save. **Expected:** off, no date. Dev is left with the feature off (N10). —

After the run: the nine "zz DQ …" Opportunities and the S80 tick are a Dev clean-up chore (how to remove them decided then).
