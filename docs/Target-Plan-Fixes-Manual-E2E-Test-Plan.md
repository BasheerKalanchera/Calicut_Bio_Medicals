<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Target Plan Fixes — Manual E2E Test Plan

**Covers:** `docs/Target-Plan-Fixes-Implementation-Plan.md` (Approved 2026-12-12).
**Built:** `af2af2b`, `5e24b0c`, `e5c4fef`, `c031968`, `473bc89`, `b40767c` (on `main` and Dev since 15 Dec), `f3d9e27` (15 Dec), `6a571b4` (D15), `98450de` (D16 and the wording fixes), `c055236` (16 Dec, pop-up fix found at G8).
**Who runs it:** Build & Test, after it has finished building and testing
the Date Format Sweep (Basheer, 12 Dec). Videos 14 and 14b are recorded
after the Brand Targets per Person E2E and its clean-up (that plan's D6).
**Where:** Dev, quarter Jan–Mar 2027 (2026-Q4), Critical Care.
**Status:** Reviewed by Basheer (12 Dec), written before the build. New lines
re-checked against the built code and corrected 15 Dec (Basheer's yes).
The four separate date checks (A8, E5, G6, I2) removed 15 Dec (Basheer):
the only full date these screens show is Target vs Actuals' "as of", now
checked inside G4 and I1.

**Why this cast:** the same people and steps as explainer videos 14 and 14b
(Explainer plan D25, D26), so the E2E is also a rehearsal of the recording.
Critical Care has several brands, so the brand split cases can be tested
(Basheer, 2026-12-12). Sections A and B follow the storyboards scene by
scene; C onwards test the fixes. What the E2E saves for Jan–Mar 2027 stays on
Dev for the Brand Targets per Person E2E and is removed after that, before the
videos are recorded (see section J).

## Checked against live data

Checked read-only on Dev, 2026-12-12, as Haroon Sidheeq (General Manager),
with all three RLS settings set and verified, rolled back. Output:
`dev_target_fixes_e2e_check.txt` and `dev_cc_brand_targets_check.txt` in the
Plan & Chore 2 scratchpad; summary in Progress-Archive, 12 Dec.

- **Who sees:** Critical Care: Arun Adarsh (Area Manager) ← Vivek (Sales
  Staff); Nishad K V (Area Manager) has no reps; both report to Haroon.
  Nishad is the hide-check: he must not see Arun's team line or Vivek's plan.
- **Who can approve:** Vivek's plan → Arun; Arun's and Nishad's plans → Haroon.
- **Who can save:** each person saves their own plan; Haroon sets the
  managers' targets, Arun sets Vivek's.
- **Existing values:** Jan–Mar 2027: no people's targets, no Critical Care
  plans (the 3 old test plans were removed 11 Dec). One Imaging plan
  (Fahad ₹20 L Approved, 4 Nov) is left alone. Critical Care 2027: no
  seasonal pattern, no brand year targets. 2026 page: pattern 10/20/30/40;
  EDAN ₹200 L + 50 %, Maquet ₹100 L + 0 %, Medion ₹100 L + 0 % (year starts
  April); Medion's Jan–Mar 2027 target ₹10 L set by hand (30 Oct). These
  stay. 13 active Critical Care brands.
- **Hospitals in the plans** (step P3, 15 Dec): Vivek — KIMS Hospital
  Trivandrum; Arun — aster medicity; Nishad — Baby Memorial Hospital.

Button labels, messages and the order of checks are taken from the code,
not the design doc. Today's labels read from the code 12 Dec; new lines
read from the built code 15 Dec.

**Amounts on screen:** screens write one decimal ("₹95.0L"); the plan form
and plan details write two ("₹55.00L"). Where a step quotes a line, it is
quoted as shown; elsewhere "₹95 L" means the same figure.

## Figures and sources

- Jan–Mar 2027 = 2026-Q4 — `scripts/quarter.py`, 12 Dec
- People, reporting lines, existing targets and plans — Dev queries above, 12 Dec
- Seasonal pattern 15/20/30/35, EDAN ₹400 L + 25 % = ₹500 L, EDAN Jan–Mar ₹75 L, SBU target ₹100 L, Arun ₹60 L, Nishad ₹40 L, Vivek ₹45 L — video 14 and 14b storyboards
- Maquet ₹100 L, no stretch (Jan–Mar ₹15 L); SBU ₹100 L = EDAN ₹75 L + Maquet ₹15 L + Medion ₹10 L; Arun ₹60 L, Nishad ₹40 L (Basheer, 12 Dec; ₹300 L was too large)
- Arun's own share ₹15 L — ₹60 L − ₹45 L (Basheer, 11 Dec: his own share, he sells)
- Plan figures in C–H (Vivek ₹45 L split EDAN ₹30 L / Maquet ₹15 L; Arun own ₹15 L + "My team" ₹40 L; Nishad ₹40 L; revision ₹65 L; ₹65 L over-pass check) — made-up examples
- Line wordings for fixes 1, 3, 4 — plan D1, D6, D9, D10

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

**Opportunities:** no step names an Opportunity.

## Pre-flight

- P1. [Simple] Dev backend restarted since the fixes' last backend change; Dev `alembic current` = the fixes' migration (head). **Pass** (15 Dec)
- P2. [Simple] App open on Dev; Haroon, Arun Adarsh, Vivek and Nishad K V can sign in. **Pass** (15 Dec, all four signed in during the steps)
- P3. [Complex: Claude — read-only Dev check] Re-check the reporting lines above, that Jan–Mar 2027 still has no Critical Care targets or plans, and which hospitals Vivek, Arun and Nishad can pick; Claude fixes one hospital per plan here before step C1. **Pass** (15 Dec)
- P4. [Simple] New lines' wording re-read from the built code and copied into the Expected text below. **Pass** (15 Dec)

## A — Haroon: brand targets and SBU target (video 14)

1. [Simple] Brand Target Tracking, year 2027, Critical Care. Seasonal pattern 15 / 20 / 30 / 35, **Save pattern**. **Expected:** saved; total 100. **Pass** (15 Dec)
2. [Simple] Next to EDAN, **Set target**: Brand's own yearly figure ₹400 L, stretch 25 %. **Expected:** stretched target ₹500 L shown below; **Save** saves. **Pass** (15 Dec)
3. [Simple] Same for Maquet: ₹100 L, no stretch, **Save**. **Pass** (15 Dec)
4. [Simple] Open EDAN's and Maquet's quarters. **Expected:** Jan–Mar EDAN ₹75 L, Maquet ₹15 L. **Pass** (15 Dec)
5. [Simple] Year 2026 page, open Medion. **Expected:** Jan–Mar 2027 ₹10 L (unchanged). **Pass** (15 Dec)
6. [Complex: cross-screen] Target & Coverage Planning, Jan–Mar 2027, Critical Care, **Team Targets**. **Expected:** SBU target ₹100 L (EDAN 75 + Maquet 15 + Medion 10). **Set target** Arun Adarsh ₹60 L, Nishad K V ₹40 L. **Expected:** no warning, no fix 1 line. **Pass** (15 Dec)
7. [Simple] Fix 1, SBU wording: change Nishad to ₹35 L. **Expected:** "You've passed on ₹95.0L of the SBU target of ₹100.0L. The other ₹5.0L isn't passed on yet: include it in your target plan." (D1, 13 Dec; Haroon is General Manager. An Admin sees it end at "isn't passed on yet."); no warning colour. Set Nishad back to ₹40 L. **Pass** (15 Dec)

## B — Arun Adarsh: pass the target on (video 14b)

1. [Simple] Target & Coverage Planning, Jan–Mar 2027, **My Targets**. **Expected:** ₹60 L. **Pass** (15 Dec)
2. [Simple] **Team Targets**, **Set target** Vivek ₹45 L, Save. **Expected:** "You've passed on ₹45.0L of your ₹60.0L target. The other ₹15.0L isn't passed on yet: include it in your target plan." (D1), not a warning. **Pass** (15 Dec)
3. [Simple] Change Vivek to ₹65 L. **Expected:** "You've passed on ₹65.0L, ₹5.0L more than your ₹60.0L target." (D1). Set Vivek back to ₹45 L. **Pass** (15 Dec)
4. [Complex: phone layout] Phone width, Team Targets as Arun. **Expected:** the fix 1 line wraps under the list as the warning does today; nothing runs past the card. **Pass** (15 Dec)

## C — Vivek: the rep's plan (nothing changes)

1. [Simple] **My Targets**. **Expected:** ₹45 L, Jan–Mar 2027 (video 14b scene 04). **Pass** (15 Dec)
2. [Complex: multi-step] **My Plans** → **Plan** for Jan–Mar 2027: the P3 hospital ₹45 L; **Split by Brand** EDAN ₹30 L, Maquet ₹15 L; **Submit for approval**. **Expected:** no "My team" box anywhere on the form; status Pending Approval; "Plan total: ₹45.00L". **Pass** (15 Dec)

## D — Haroon: before Arun sends his figure (D5, D6)

1. [Complex: cross-role] Target & Coverage Planning, **Team Plans**, Jan–Mar 2027. **Expected:** Arun's row, under the name, "Figure: not sent yet" and then "Reps: Vivek ₹45.0L waiting for Arun Adarsh" (D6; changed during this step, 15 Dec: now "waiting for approval", below "reports to …", with "Figure:" and "Reps:" bold); Vivek's row says "included in Arun Adarsh's figure"; Nishad's row "Not started", with no "Figure" or "Reps" line (no reps); total ₹0.0L with the note "1 manager hasn't sent a figure yet"; a Target column (Arun ₹60.0L, Nishad ₹40.0L). **Pass** (15 Dec)
2. [Simple] Brand Target Tracking, Jan–Mar 2027. **Expected:** Team committed ₹0 for EDAN and Maquet — Vivek's plan does not count (D5). **Pass** (15 Dec)

## E — Arun Adarsh: approve Vivek, send his own figure (fixes 2, 3)

1. [Simple] **Needs Your Approval**: Vivek's plan, **Approve**. **Expected:** Vivek's plan Approved. **Pass** (15 Dec)
2. [Complex: multi-step] **My Plans** → **Plan**: the P3 hospital ₹15 L; "My team" ₹40 L; **Split by Brand** EDAN ₹40 L, Maquet ₹15 L. **Expected:** "Plan total: ₹55.00L (customers ₹15.00L + My team ₹40.00L)"; the split must add up to ₹55 L. **Submit for approval**. **Pass** (15 Dec)
3. [Simple] **Team Plans**. **Expected:** reps check line "Your reps' plans add up to ₹45.0L, ₹5.0L above your team figure of ₹40.0L" (D9; total only, no brand lines). **Pass** (15 Dec)
4. [Complex: phone layout] Phone width, the plan form as Arun: "My team" is its own block above the hospital blocks (label, then amount); the brand split where it is today; Team Plans cards and the reps check line above them. Nothing runs past the card. **Pass** (15 Dec)

## E2 — Arun Adarsh and Haroon: the normal case, "My team" starts at the targets given (D15)

Added 15 Dec (Basheer): E typed ₹40 L against the ₹45 L given to Vivek, an
exception from the start. This section runs the normal case first, in Jan–Mar,
then goes back to the exception so G and H run as written. Run it after F, before G.

1. [Complex: Dev data] Claude removes Arun Adarsh's Jan–Mar 2027 plan (E2, waiting for Haroon) from Dev, because "My team" starts at the given targets only on a new plan. Vivek's approved plan and all targets stay. Claude shows the record first and removes it only on Basheer's yes. **Pass** (15 Dec: Basheer said yes; the plan, ₹55.00L pending, with its 1 hospital and 2 brand lines, was removed; read back: no plan lines left, Vivek ₹45.00L approved and Nishad ₹40.00L pending still there)
2. [Complex: multi-step] As Arun Adarsh: **My Plans** → **Plan**. **Expected:** "My team" already shows ₹45 L (the target given to Vivek), nothing typed. Add the P3 hospital ₹15 L; **Split by Brand** EDAN ₹45 L, Maquet ₹15 L. **Expected:** "Plan total: ₹60.00L (customers ₹15.00L + My team ₹45.00L)". **Submit for approval**. **Pass** (15 Dec: "My team" was pre-filled with ₹45 L, Basheer)
3. [Simple] As Arun: **Team Plans**. **Expected:** "Your reps' plans add up to ₹45.0L, matching your team figure of ₹45.0L". **Pass** (15 Dec, Basheer)
4. [Complex: cross-role] As Haroon: **Team Plans**. **Expected:** Arun's row ₹60.0L, target ₹60.0L, "same as target". Do not approve. **Pass** (15 Dec, Basheer)
5. [Complex: multi-step] As Arun: **Revise** the plan, "My team" ₹40 L (the box opens at the saved ₹45 L and can be changed), EDAN ₹40 L, Maquet ₹15 L, note "E2E exception"; **Submit for approval**. **Expected:** total ₹55.00L; the reps check line says ₹5.0L above the team figure of ₹40.0L (the state E3 left). **Pass** (15 Dec, Basheer; he also saw "₹5.0L below target" under the Target number in Arun's card and asked for it under the Amount instead, see Progress-Archive)

## F — Nishad K V: hide-check and a manager without reps

1. [Complex: hide-check] Target & Coverage Planning, Jan–Mar 2027. **Expected:** no **Team Targets** tab (he has no reps; wording corrected 15 Dec); on **Team Plans**, no Arun Adarsh, no Vivek, no reps check line. **Pass** (15 Dec)
2. [Simple] **My Plans** → **Plan**: the P3 hospital ₹40 L, EDAN ₹40 L, **Submit for approval**. **Expected:** no "My team" box (he has no reps, D2). **Pass** (15 Dec)

## G — Haroon: approve and check what counts (fix 3)

1. [Complex: cross-role] **Team Plans**. **Expected:** Arun row ₹55.0L, target ₹60.0L, "₹5.0L below target" in neutral words; under Arun's name (no need to open the row) "Arun Adarsh's reps' plans add up to ₹45.0L, ₹5.0L above the team figure of ₹40.0L"; Vivek's ₹45.0L listed under Arun, "included in Arun Adarsh's figure"; Nishad ₹40.0L "same as target". Total ₹95.0L; the "hasn't sent a figure" note gone. **D16 (added 15 Dec):** Haroon passed on the full ₹100 L (60 + 40), so his own row reads "Nothing to plan — full target passed on" (not "Not started") and the count line reads "all 3 submitted" (Arun, Nishad, Vivek), not "1 of 4 haven't submitted". **Pass** (15 Dec)
2. [Simple] **Needs Your Approval**: **Approve** Arun's and Nishad's plans. **Pass** (15 Dec)
3. [Simple] Brand Target Tracking, Jan–Mar 2027. **Expected:** Team committed EDAN ₹80 L (Arun 40 + Nishad 40), Maquet ₹15 L; Vivek's ₹30 L / ₹15 L not added. **Pass** (15 Dec)
4. [Complex: cross-screen] Target vs Actuals, Quarter, Jan–Mar 2027, Critical Care. **Expected:** "Upcoming quarter · as of <today, written like 15 Dec 2026>"; no Plan column. Arun's row: Won (paid) is the team's Won (Arun's and Vivek's) with "own ₹X L" under it; under the Won % bar "of plan ₹55.0L"; % = team Won ÷ ₹55 L (D8). **Pass** (15 Dec)
5. [Complex: phone layout] Phone width: Team Plans (Target as its own line in each card, "below target" as an extra line under the Amount), Brand Target Tracking, Target vs Actuals ("own ₹X L" one more line in the card). Every row and arrow opened; nothing runs past the card. **Pass** (15 Dec; Claude measured in the browser as Haroon, Jan–Mar 2027 Critical Care: Team Plans, Brand Target Tracking with EDAN open, and Target vs Actuals with Arun's detail, at 390, 768 and 1280 px. Page never wider than the screen; the only wider boxes are the deliberate full-width header and the user name in the top bar, nothing runs past a card.)
6. [Complex: cross-role] **D16, part of the target not passed on** (added 15 Dec). Haroon, Target & Coverage Planning, Jan–Mar 2027, Critical Care, **Team Targets**: set Nishad K V to ₹35 L (the same change as A7; ₹5 L of the ₹100 L is now not passed on). Then **Team Plans**. **Expected:** Haroon's own row says "Not started" (not "Nothing to plan"); the count line reads "1 of 4 haven't submitted". Then set Nishad back to ₹40 L. **Expected:** Haroon's row says "Nothing to plan — full target passed on" again and the count line reads "all 3 submitted". **Pass** (15 Dec, run before G2)
7. [Complex: cross-tab] **D16, My Plans follows Team Targets** (added 15 Dec). Haroon, Jan–Mar 2027, Critical Care. With the full ₹100 L passed on, **My Plans** shows "Nothing to plan — full target passed on" and no Plan button (Quarter view; in Annual view the Jan–Mar 2027 row says the same). On **Team Targets** set Nishad K V to ₹35 L and go straight back to **My Plans** without refreshing. **Expected:** the Plan button is back at once. Set Nishad back to ₹40 L; **Expected:** the button goes at once. **Pass** (15 Dec, Basheer)
8. [Complex: multi-step, Dev data] **D16, the warning on a draft plan** (added 15 Dec; built in `98450de`, the Dev backend restarted first). Haroon, Jan–Mar 2027, Critical Care. **Team Targets:** set Arun Adarsh to ₹50 L (₹90 L passed on, ₹10 L left). **My Plans** → **Plan**: one hospital ₹10 L, **Save draft** (not sent). **Team Targets:** set Arun back to ₹60 L. **My Plans** → open the draft (**Continue**). **Expected:** an amber line in the pop-up, "You have passed the whole target on. Submitting this plan takes the total above the SBU target; the approver can reject it."; nothing blocks **Submit for approval** (do not press it). Close the pop-up; **Team Plans** count line reads "2 of 4 haven't submitted" (the draft counts as not sent; Arun's plan is still Rejected from section H, and a rejected plan doesn't count as sent either). At 390 px the amber line wraps and nothing runs past the pop-up. The draft is removed by J (deferred, Brand Targets D6). **Pass** (16 Dec; Basheer logged in as Haroon, Claude drove the browser. Found first: the Plan pop-up showed a "My team" box for Haroon and Save draft failed — fixed before this run, see the pop-up fix commit. Then: no "My team" box; draft ₹10 L saved; Arun back to ₹60 L; Continue showed the amber line with Submit enabled; Team Plans "2 of 4 haven't submitted"; at 390 px (page frame) pop-up and amber line fit, nothing past the edge, Haroon's own draft row "Needs Brand Split". Then logged in as Arun (Area Manager): Revise on his rejected plan still shows the "My team" box, ₹50.00 L, plan total ₹65.00 L; cancelled, nothing saved.)

## H — A rejected revision counts ₹0 (fix 4)

1. [Complex: multi-step] As Arun: **Revise** his plan, "My team" ₹50 L (total ₹65 L, EDAN ₹50 L, Maquet ₹15 L), note "E2E revision", **Submit for approval**. **Pass** (15 Dec, Basheer; the ₹10 L "still to allocate" went on EDAN ₹40 → ₹50 L).
2. [Simple] As Haroon: **Reject** it with a note. **Pass** (15 Dec, Basheer).
3. [Complex: cross-screen] As Haroon. **Expected:** Brand Target Tracking Team committed EDAN ₹40 L, Maquet ₹0 (Arun counts ₹0); Team Plans Arun's row shows the rejected ₹65.0L with "Rejected — last approved ₹55.0L" under it, and it is not in the total (₹40.0L); Target vs Actuals Arun's row, under Won %, "Rejected — last approved ₹55.0L", the same line under the boxes on Arun's own screen (D10). **Pass** (15 Dec; Claude read all three as Haroon, Jan–Mar 2027 Critical Care: EDAN Team committed ₹40.0L, Maquet ₹0.0L; Team Plans total ₹40.0L, Arun ₹65.0L "Rejected — last approved ₹55.0L"; Target vs Actuals Arun's row and his own screen show the same line).

## I — Year view

1. [Simple] Target vs Actuals, **View** Year, the current year (Apr 2026 – Mar 2027). **Expected:** "This year · as of <today, written like 15 Dec 2026> · counted from Oct–Dec 2026, when this year's targets start"; no Plan column. Jan–Mar 2027 hasn't started, so it is not counted: Arun's "Target so far" does not include the ₹60 L set in this E2E, nor Nishad's the ₹40 L. **Pass** (15 Dec; Claude read it as Haroon, Critical Care: header line as expected, no Plan column; Arun ₹100.0L and Nishad ₹85.0L "Target so far" equal their Oct–Dec 2026 quarter targets, so Jan–Mar 2027 is left out).
2. [Complex: phone layout] Phone width, Target vs Actuals, Year view: every card and arrow opened; "own ₹X L" is one more line under Won where shown; nothing runs past the card. **Pass** (15 Dec; Claude measured in the browser as Haroon, Critical Care, FY 2026-27, in a 390 px frame: page and card list never wider than the screen, no element past the card edge. The Year view has no arrows to open (read `TargetVsActualsYear.tsx`); Arun's card shows "own ₹0.0L" as one more line under Won (paid) so far, Vivek's card is pushed in under Arun.)

## J — Clean-up (after the E2E, before videos 14 and 14b)

1. [Complex: Claude — Dev data clean-up] Claude adapts `dev_remove_jan_mar_2027_test_plans.py` to remove everything this E2E saved for Critical Care: Jan–Mar 2027 plans (with their hospitals and brand splits) and bell notifications about them, the people's targets for Jan–Mar 2027, the 2027 seasonal pattern, and EDAN's and Maquet's 2027 year targets with their quarter rows. Kept: the 2026 page (pattern, EDAN, Maquet, Medion and Medion's ₹10 L) and Fahad's Imaging plan. Dry run shown to Basheer first; applied only on his yes; read back as Haroon. — **Not needed** (16 Dec, Basheer): this data stays on Dev for the Brand Targets per Person E2E; one clean-up follows its last stage (that plan's D6). **Done** 17 Dec as that one clean-up, on Basheer's yes: 3 plans, 3 people's targets, the 2027 pattern, EDAN's and Maquet's 2027 targets and 29 bell notifications removed; kept rows unchanged.
