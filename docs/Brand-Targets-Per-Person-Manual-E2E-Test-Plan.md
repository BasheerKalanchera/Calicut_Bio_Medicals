<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Brand Targets per Person — Manual E2E Test Plan

**Covers:** `docs/Brand-Targets-Per-Person-Implementation-Plan.md`: Stage 1
(Targets by brand), sections A–G; Stage 2 (Plans by brand), sections H–M;
Stage 3 (Results by brand), sections N–P. Each runs only after the one before has passed.
**Built:** Stage 1: `3c15371`, `b3eafc3`, `47f2e49`, `1350092`, `cb3775c`, `fa27125` (review fixes), then `d064fd4` and `4ec59aa` during the E2E, on `main` 16 Dec 2026; migration 0073 applied to Dev the same day. Stages 2 and 3: see their headings.
**Where:** Dev.

## Checked against live data

Checked read-only on Dev, 2026-12-16, with all three RLS settings (user,
role, SBU) set and verified, as Haroon Sidheeq.

- **Who sees:** Haroon (General Manager) sees every target. Arun Adarsh and Nishad K V (Area Managers, Critical Care) both report to Haroon, neither above the other. Vivek (Sales Staff) reports to Arun. Nishad has no one reporting to them.
- **Who can approve:** n/a — targets need no approval.
- **Who can save:** Haroon for Arun and Nishad; Arun for Vivek. Nobody for themselves (`_settable_person`).
- **Existing values:** Critical Care, Jan–Mar 2027: EDAN ₹75 L, Maquet ₹15 L, Medion ₹10 L; Arun ₹60 L, Nishad ₹40 L, Vivek ₹45 L, none split by brand. Oct–Dec 2026: Arun ₹100 L. Jul–Sep 2026: no brand targets and no person targets. Imaging, Oct–Dec 2026: SonoScape ₹280 L; Fazal ₹160 L.

Stage 1's labels and messages were checked against the built code on 16 Dec
2026 (`fa27125`). The app shows amounts as "₹60.0L"; "₹60 L" below means the
figure, not the style.

## Figures and sources

- People, reporting lines, existing targets and brand targets — Dev read-only check, 2026-12-16
- Per-person brand figures typed in the steps — made-up examples
- Jan–Mar 2027 = 2026-Q4, Oct–Dec 2026 = 2026-Q3 — `scripts/quarter.py`, 2026-12-15

**How it runs:** Basheer clicks, Claude watches and reads each save back in
the app. Sections are in running order, grouped by login; step numbers match
section 3 of the implementation plan, so Stage 1's aren't in sequence. Unless a
step says otherwise: Target & Coverage Planning, Quarterly, Jan–Mar 2027,
Critical Care.

## Pre-flight

- P1. [Simple] Dev backend restarted since the last backend change; Dev is at migration 0073; code review done and its findings fixed. —
- P2. [Complex: Claude — read-only Dev check] Re-check the lines under "Checked against live data" just before step 1. **Expected:** unchanged. Pass, 16 Dec 2026.

## A — Haroon Sidheeq (General Manager)

1. [Simple] **Team Targets**. **Expected:** Arun ₹60 L and Nishad ₹40 L, each "Not split by brand"; total ₹100 L. Pass, 16 Dec 2026.
2. [Simple] **Change** on Arun. **Expected:** boxes for EDAN, Maquet and Medion only, no way to add another brand, and the note "₹60.0L isn't split by brand yet." Pass, 16 Dec 2026.
3. [Complex: multi-step] Arun EDAN 45, Maquet 15, **Save**. **Expected:** before saving, under the EDAN box "SBU target ₹75 L · ₹30 L left to pass on" and under Maquet "SBU target ₹15 L · ₹0 L left to pass on" (D35); after saving, total ₹60 L, worked out by the app; a line for EDAN (₹30 L) and for Medion (₹10 L) not passed on yet; none for Maquet. Fail, 16 Dec 2026: **Save** gave "Internal Server Error", nothing saved (see Progress-Archive). Pass on rerun after the fix, 16 Dec 2026.
4. [Complex: multi-step] **Change** Nishad: EDAN 30, Medion 10, **Save**. **Expected:** total ₹40 L; no "passed on" lines left. Pass, 16 Dec 2026.
5. [Complex: multi-step] **Change** Nishad: EDAN 35, Medion 5, **Save**. **Expected:** no line for the total; EDAN ₹5 L more than its target; Medion ₹5 L not passed on yet. Then set back to EDAN 30, Medion 10. Pass, 16 Dec 2026.
6. [Simple] **Change** Nishad, type EDAN 40, **Cancel**. **Expected:** nothing saved; EDAN still ₹30 L. Pass, 16 Dec 2026.
7. [Simple] **My Targets**. **Expected:** "Critical Care SBU target" ₹100 L with EDAN ₹75 L, Maquet ₹15 L, Medion ₹10 L. Pass, 16 Dec 2026.
8. [Complex: cross-screen] **Team Plans**, then Insights → Target vs Actuals, Jan–Mar 2027. **Expected:** target totals as before Stage 1: Arun ₹60 L, Nishad ₹40 L, Vivek ₹45 L. Pass, 16 Dec 2026.
17. [Simple] **Team Targets**, Jul–Sep 2026. **Expected:** "No brand has a target for the quarter yet. Set the brand targets on Brand Target Tracking first."; **Set target** can't be used for anyone. Pass, 16 Dec 2026 (on a phone the note sat below the list; moved above it the same day, all screen sizes, to be seen at step 16).

## B — Arun Adarsh (Area Manager)

9. [Simple] **My Targets**. **Expected:** ₹60 L: EDAN ₹45 L, Maquet ₹15 L. Pass, 16 Dec 2026.
10. [Complex: multi-step] **Team Targets**, **Change** Vivek: EDAN 30, Maquet 15, **Save**. **Expected:** boxes for EDAN and Maquet only; total ₹45 L; ₹15 L isn't passed on yet, for the total and for EDAN. Pass, 16 Dec 2026 (Basheer: every message on this card goes above the list; moved the same day).
11. [Complex: multi-step] **Remove** Vivek's target: **Expected:** the question "Remove Vivek's target for Jan–Mar 2027?"; **Cancel** leaves ₹45 L as it was; **Remove** again and confirm. Then **Set target** with EDAN 30, Maquet 15. **Expected:** "Not set" in between, and the boxes open empty; ₹45 L again after saving. Pass, 16 Dec 2026.
16. [Simple] **Team Targets**, Oct–Dec 2026. **Expected:** "Your target isn't split by brand yet. Ask your manager to set it first."; **Change** can't be used; **Remove** still can (don't click it). Pass, 16 Dec 2026.

## C — Vivek (Sales Staff)

12. [Simple] **My Targets**. **Expected:** ₹45 L: EDAN ₹30 L, Maquet ₹15 L. No Team Targets tab. Pass, 16 Dec 2026.
19a. [Complex: cross-screen] The bell. **Expected:** three lines, newest first: "Arun Adarsh set your target for Jan–Mar 2027" and "Arun Adarsh removed your target" (both step 11), and "Arun Adarsh changed your target" (step 10). Only the "set" line names the quarter: step 11 removed the target the other two were about. No amounts; the time under each reads like "16 Dec 2026, 10:51 AM". A click on the "set" line opens **My Targets** on Jan–Mar 2027; a click on either of the other two opens **My Targets** on the current quarter. Pass, 16 Dec 2026.

## D — Nishad K V (Area Manager)

13. [Complex: hide-check] **My Targets**, then Insights → Target vs Actuals, then the menu. **Expected:** My Targets ₹40 L: EDAN ₹30 L, Medion ₹10 L; nothing of Arun's or Vivek's anywhere; no Brand Target Tracking in the menu. Pass, 16 Dec 2026 (Insights shows the plan's brand figure, ₹40 L EDAN, as expected before Stage 3).

## E — Fazal (Area Manager, Imaging)

14. [Simple] **My Targets**, Oct–Dec 2026. **Expected:** ₹160 L, "Not split by brand", the same as Critical Care's older targets (D11). Pass, 16 Dec 2026.

## F — A brand added later, and its bell

18. [Complex: cross-role] As Haroon, **Team Targets**, **Change** Arun: add Medion 5, **Save**. Then as Arun. **Expected:** My Targets ₹65 L with Medion ₹5 L; Team Targets says Medion ₹5 L isn't passed on yet; **Change** on Vivek shows an empty Medion box (**Cancel**); Vivek still ₹45 L. Pass, 16 Dec 2026.
19b. [Complex: cross-role] As Arun, the bell. **Expected:** "Haroon Sidheeq changed your target for Jan–Mar 2027", no amount; a click opens **My Targets** on Jan–Mar 2027. Pass, 16 Dec 2026.
19c. [Complex: cross-role] As Haroon, **Change** Arun: Medion 0, **Save**. Then **Change** Arun again and **Save** with nothing changed. **Expected:** Arun's target is ₹60 L with no Medion; Arun's bell has one new line, not two. Pass, 16 Dec 2026.

## G — Layout

15. [Complex: phone layout] At 390, 768 and 1280 px, as Haroon: **Team Targets**, Quarterly with **Change** open on Arun (three brand boxes), then Annual. **Expected:** on a phone each person is a card; the brand boxes sit one under the other, then the total, Save and Cancel; nothing runs past the card. Pass, 16 Dec 2026 (Claude drove it: no overflow. On a phone Save and Cancel sit at the top of the card, not after the total; passed as built).
15b. [Complex: phone layout] Same widths, as Arun: **My Targets**, Quarterly and Annual, and the bell's list. **Expected:** the brands wrap under the total, and under each quarter in Annual; the bell's text wraps; nothing runs past the card. Pass, 16 Dec 2026.

# Stage 2 — Plans by brand

**Built:** `8b51713`, `33968df`, `b3ab0b3`, `bf92693`, `c9663c9`, `9f3952c`, on `main` (`eca86b4`) 16 Dec 2026; migration 0074 applied to Dev the same day. Pop-up changes found in the E2E: `e468501`, 17 Dec 2026.

Checked read-only on Dev, 2026-12-16, as Haroon, all three RLS settings
verified:

- **Plans for Jan–Mar 2027:** Arun ₹65 L, rejected (aster medicity ₹15 L, "My team" ₹50 L); Vivek ₹45 L, approved (KIMS Hospital Trivandrum); Nishad ₹40 L, approved (Baby Memorial Hospital, all EDAN); Haroon ₹10 L, draft (Al Shifa Hospital Perinthalmanna). All were made before Stage 2.
- **Who can approve:** Haroon approves Arun's plan; Arun approves Vivek's.
- **Hospitals:** KIMS Hospital Trivandrum is in Vivek's area, aster medicity in Arun's.
- **Targets needed at the start** (what Stage 1 leaves after step 19c): Arun EDAN ₹45 L, Maquet ₹15 L; Nishad EDAN ₹30 L, Medion ₹10 L; Vivek EDAN ₹30 L, Maquet ₹15 L.

Amounts typed in the steps are made-up. New labels come from the plan: Build
& Test checks them against the built code before step 20. The plan form shows
amounts as "₹45.00L" today; "₹45 L" below means the figure, not the style.

## Pre-flight, Stage 2

- P3. [Simple] Dev backend restarted since the last backend change; Dev is at migration 0074; code review done and its findings fixed. Pass, 16 Dec 2026 (the backend reloaded itself at 19:01, after the 18:59 merge).
- P4. [Complex: Claude — Dev data] The Jan–Mar 2027 plans of Arun and Vivek, and Haroon's draft, are removed, so new plans can be started. Shown first; only on Basheer's yes. Nishad's approved plan stays: step 30 needs it. — Pass, 16 Dec 2026 (Basheer's yes; 3 plans and 7 bell notifications removed; Nishad's plan and the three targets unchanged).
- P5. [Complex: Claude — read-only Dev check] The targets listed above are in place. **Expected:** unchanged since step 19c. Pass, 16 Dec 2026 (targets and the four plans as listed).

## H — Vivek (Sales Staff)

20. [Simple] **My Plans**, **Plan**. **Expected:** the top line says only "Your target ₹45 L"; "Split by Brand" already has EDAN ₹30 L and Maquet ₹15 L, each with its target under its name; no "My Team"; the split says "Add customers for ₹45 L more, or reduce the brand amounts" (D29). — Pass, 16 Dec 2026.
21. [Complex: multi-step] **Submit for approval** with no customers. **Expected:** refused, "Add at least one customer to the plan." Add KIMS Hospital Trivandrum ₹40 L and submit. **Expected:** refused, with "Add customers for ₹5 L more, or reduce the brand amounts". Change it to ₹45 L, EDAN to ₹35 L and Maquet to ₹10 L. **Expected:** "Fully allocated"; a warning that Maquet is ₹5 L below its target. **Submit for approval** works. — Pass, 16 Dec 2026.

## I — Arun Adarsh (Area Manager)

22. [Simple] **My Plans**, **Plan**. **Expected:** top line "Your target ₹60 L · passed on ₹45 L · left for you ₹15 L"; "My Team" EDAN ₹30 L, Maquet ₹15 L, total ₹45 L worked out, with no box to type it; "Own Plan" EDAN ₹15 L with "left for you ₹15 L". — Pass, 16 Dec 2026.
22b. [Complex: cross-tab] Close without saving. **Team Targets**, **Change** Vivek: EDAN 50, **Save**. **My Plans**, **Plan**. **Expected:** the top line reads "Your target ₹60 L · passed on ₹65 L · ₹5 L more than your target" (D32); "Own Plan" EDAN ₹0 with "passed on ₹5 L more than your target" (D30). Close without saving; set Vivek's EDAN back to 30. — Pass, 16 Dec 2026.
23. [Complex: multi-step] **Plan**: add aster medicity ₹10 L, "Own Plan" EDAN 10. **Expected:** "₹5 L below what is left for you", in neutral words. Change both to ₹15 L. **Expected:** that note goes; plan total ₹60 L; "Whole plan by brand" EDAN ₹45 L of ₹45 L, Maquet ₹15 L of ₹15 L; no warning. **Save draft**, then **Continue**. **Expected:** the same figures. — Pass, 16 Dec 2026, second run (first run's saved draft had aster medicity at ₹10 L, not ₹15 L).
24. [Complex: multi-step] "My Team" Maquet 20. **Expected:** "My Team" ₹50 L, plan total ₹65 L. Set it back to 15, **Submit for approval**. — Pass, 16 Dec 2026, second run. The first run failed (₹55 L, submit refused) because aster medicity was still ₹10 L; not an app fault.
25. [Complex: cross-role] **Team Plans**. **Expected:** "Your reps' plans add up to ₹45 L, matching your team figure of ₹45 L"; below it, EDAN: reps ₹35 L, ₹5 L above your ₹30 L; Maquet: reps ₹10 L, ₹5 L below your ₹15 L. — Pass, 16 Dec 2026.
26. [Complex: cross-tab] **Team Targets**, **Change** Vivek: EDAN 25, **Save**. **My Plans**, **Revise**. **Expected:** the plan keeps its figures ("My Team" EDAN ₹30 L, "Own Plan" EDAN ₹15 L) and shows the new ones beside them ("left for you" ₹20 L for EDAN). Close without saving; set Vivek's EDAN back to 30. — Pass, 16 Dec 2026.

## J — Haroon Sidheeq (General Manager)

27. [Complex: cross-role] **Needs Your Approval**, open Arun's plan. **Expected:** the "Own Plan" and "My Team" splits shown apart; total ₹60 L. **Approve**. **Team Plans** shows the same two brand lines under Arun as step 25, worded with Arun's name. — Pass, 16 Dec 2026.
28. [Simple] **Brand Target Tracking**, Jan–Mar 2027. **Expected:** Team committed EDAN ₹85 L (Arun ₹45 L + Nishad ₹40 L) and Maquet ₹15 L (Arun); Vivek's ₹35 L and ₹10 L not added on top. — Pass, 16 Dec 2026.
29. [Complex: multi-step] **My Plans**. **Expected:** "Nothing to plan — full target passed on" and no **Plan** button. **Team Targets**, **Change** Nishad: EDAN 25, **Save**. **My Plans**, **Plan**. **Expected:** top line "SBU target ₹100 L · passed on ₹95 L · left for you ₹5 L"; "Own Plan" EDAN ₹5 L; no "My Team", even though Team Targets was opened first (D24). Close without saving; set Nishad's EDAN back to 30. — Pass, 16 Dec 2026.

## K — Nishad K V (Area Manager, plan made before Stage 2)

30. [Complex: hide-check] **Team Plans**, then **My Plans**, **Revise**. **Expected:** nothing about Arun or Vivek; EDAN still ₹40 L with its ₹30 L target under its name; a Medion row at ₹0 with its ₹10 L target and the below-target warning (D16, D27); no "My Team". Close without saving; the plan is still approved at ₹40 L. — Pass, 16 Dec 2026, after setting Nishad's EDAN target back to ₹30 L (it was still ₹25 L from step 29; not an app fault).

## L — A brand added after the plan is approved

31. [Complex: cross-role] As Haroon, **Team Targets**, **Change** Arun: add Medion 5, **Save**. As Arun, **My Plans**. **Expected:** the plan is still approved at ₹60 L; **Revise** shows "Own Plan" Medion ₹0 with "left for you ₹5.00L" and "₹5.00L below what is left for you" under it, and the "Whole plan" box shows Medion "₹5.00L below target". Close without saving; as Haroon, set Arun's Medion back to 0. — Pass, 16 Dec 2026.

## M — Layout

32. [Complex: phone layout] At 390, 768 and 1280 px, the plan form: as Arun with **Revise** (the three boxes "Own Plan", "My Team" and "Whole plan" (D39), and the top line) and as Vivek with **Revise** (one "Own Plan" box holding "Split by Customers" and "Split by Brand"; Arun's "Own Plan" box holds the same two). Close without saving. **Expected:** one row per brand with its target in grey under the name; the top line wraps at the "·" marks; nothing runs past the pop-up. — Pass, 16 Dec 2026, run by Claude in the browser at Basheer's request (overflow measured, none). At 390 px "Visits"/"Amount" first stacked and "Select brand" was cut short; fixed and re-checked as Arun.
32b. [Complex: phone layout] Same widths, as Haroon: **Team Plans**, Arun's plan opened. **Expected:** the brand lines sit one under the other below the reps' total line; the two splits in the opened plan wrap; nothing runs past the card. — Pass, 16 Dec 2026, run by Claude in the browser at Basheer's request (390, 768, 1280 px; overflow measured, none).

# Stage 3 — Results by brand

**Built:** `934642c`, `61e8fca`, `ffc2506` (review fix), 16 Dec 2026, on `main` (`0b5da3f`) 17 Dec 2026; no migration. Change found in the E2E (D40): `79f4ee9`, 17 Dec 2026.

Checked read-only on Dev, 2026-12-16, as Haroon, all three RLS settings
verified:

- **Won by brand, Oct–Dec 2026:** SonoScape (Imaging) ₹120 L from 6 Opportunities, none shared. No Critical Care brand has any Won, so step 33 uses SonoScape. Its brand year starts in January; it has no dated Won before October.
- **Not in the ₹120 L:** a ₹2 L buyback line on "zz E2E Margin – win" (Baby Memorial Hospital), which has no brand; and one SonoScape Won of ₹4 L with no closed date, which belongs to no quarter.
- **Shared Opportunity:** no Won one on Dev, so "counted once" can't be checked by eye. An automated test must cover it.
- **Older targets, Oct–Dec 2026:** Arun ₹100 L, with an approved plan (EDAN ₹25 L, Magnamed ₹25 L); Nishad ₹85 L, with no plan. Neither has any Won.
- **Needed at the start** (what Stage 2 leaves after step 31): Arun's approved plan EDAN ₹45 L, Maquet ₹15 L; Nishad's approved plan ₹40 L, all EDAN; targets as listed under Stage 2.

New labels come from the plan: Build & Test checks them against the built code
before step 33.

## Pre-flight, Stage 3

- P6. [Complex: Claude — read-only Dev check] Re-check the lines above just before step 33. **Expected:** unchanged; if SonoScape's Won has moved, step 33 uses the new figure. — Pass, 17 Dec 2026 (unchanged).
- P7. [Simple] Dev backend restarted since the last backend change; code review done and its findings fixed; the automated test for a shared Won Opportunity passes. No migration in this stage. — Pass, 17 Dec 2026 (Dev backend started 06:40, after the merge).

## N — Haroon Sidheeq (General Manager)

33. [Complex: cross-screen] **Brand Target Tracking**, 2026, SBU Imaging, open SonoScape. **Expected:** a "Won (paid)" column after Gap: Oct–Dec 2026 ₹120 L; the three quarters before it show a dash (D33). — Pass, 17 Dec 2026.
34. [Simple] Same screen, 2027, SBU Critical Care, open EDAN. **Expected:** Jan–Mar 2027 Won ₹0; Target ₹75 L and Team committed ₹85 L as in step 28, and the same Gap as before. — Pass, 17 Dec 2026.
35. [Complex: cross-screen] Insights → **Target vs Actuals**, Critical Care, Jan–Mar 2027, then Arun, "By brand". **Expected:** EDAN Target ₹45 L, Planned ₹45 L; Maquet Target ₹15 L, Planned ₹15 L. The line at the top reads "as of" and the day's date, written like 15 Dec 2026. — Pass, 17 Dec 2026.
36. [Simple] Back, then Nishad, "By brand". **Expected:** EDAN Target ₹30 L, Planned ₹40 L; Medion Target ₹10 L, Planned ₹0. — Pass, 17 Dec 2026.
37. [Simple] Oct–Dec 2026, Arun, then Nishad. **Expected:** Arun: a line "Not split by brand" ₹100 L with dashes under Planned and Won; EDAN and Magnamed still Planned ₹25 L each. Nishad: only the line "Not split by brand" ₹85 L, with the same dashes. — Pass, 17 Dec 2026.
38. [Simple] Jan–Mar 2027, Haroon's own page, "By brand". **Expected:** the column is headed "SBU target": EDAN ₹75 L, Maquet ₹15 L, Medion ₹10 L; the Target box above still says "Same as SBU target" (D34). — Pass, 17 Dec 2026. Basheer then asked for the amount above those words (D40); changed during the run and checked by Basheer in the list, the own page and the Year view — Pass, 17 Dec 2026.

## O — Nishad K V (Area Manager)

39. [Complex: hide-check] Insights → **Target vs Actuals**, Jan–Mar 2027. **Expected:** own brand targets only (EDAN ₹30 L, Medion ₹10 L), nothing of Arun's or Vivek's; the column is headed "Target". — Pass, 17 Dec 2026.

## P — Layout

40. [Complex: phone layout] At 390, 768 and 1280 px, as Haroon: **Target vs Actuals**, "By brand" for Arun in Jan–Mar 2027 and in Oct–Dec 2026, and for Haroon; then **Brand Target Tracking**, 2026, Imaging, SonoScape opened. **Expected:** on a phone each brand and each quarter is a card with its own labels, Target and Won included; nothing runs past the card. Haroon's Target (the list, his own page and the Year view) shows the amount with "Same as SBU target" under it (D40). — Pass, 17 Dec 2026 (run by Claude in the browser at Basheer's request: 390, 768 and 1280 px in a page frame; nothing past a card or the screen).
