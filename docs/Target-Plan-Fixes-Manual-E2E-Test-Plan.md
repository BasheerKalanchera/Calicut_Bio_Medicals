<!-- e2e-template v1: checked on save by .claude/hooks/test_plan_guard.py -->
# Target Plan Fixes — Manual E2E Test Plan

**Covers:** `docs/Target-Plan-Fixes-Implementation-Plan.md` (Approved 2026-12-12).
**Built:** `af2af2b`, `5e24b0c`, `e5c4fef`, `c031968`, `473bc89` (13 Dec, on the Build branch; reaches Dev at the merge).
**Who runs it:** Build & Test, after it has finished building and testing
the Date Format Sweep (Basheer, 12 Dec). Videos 14 and 14b are recorded
after this E2E and its clean-up (Explainer plan D27).
**Where:** Dev, quarter Jan–Mar 2027 (2026-Q4), Critical Care.
**Status:** Reviewed by Basheer (12 Dec), written before the build. Wording of the new lines (marked
"plan wording") is re-checked against the code once built, before step 1.

**Why this cast:** the same people and steps as explainer videos 14 and 14b
(Explainer plan D25, D26), so the E2E is also a rehearsal of the recording.
Critical Care has several brands, so the brand split cases can be tested
(Basheer, 2026-12-12). Sections A and B follow the storyboards scene by
scene; C onwards test the fixes. Everything the E2E saves for Jan–Mar 2027 is
removed in section J, before the videos are recorded.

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
- **Hospitals in the plans:** not checked yet — step P3.

Button labels, messages and the order of checks are taken from the code,
not the design doc. Today's labels read from the code 12 Dec; new lines
use the plan's wording until the build lands.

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

- P1. [Simple] Dev backend restarted since the fixes' last backend change; Dev `alembic current` = the fixes' migration (head). —
- P2. [Simple] App open on Dev; Haroon, Arun Adarsh, Vivek and Nishad K V can sign in. —
- P3. [Complex: Claude — read-only Dev check] Re-check the reporting lines above, that Jan–Mar 2027 still has no Critical Care targets or plans, and which hospitals Vivek, Arun and Nishad can pick; Claude fixes one hospital per plan here before step C1. —
- P4. [Simple] New lines' wording re-read from the built code and copied into the Expected text below. —

## A — Haroon: brand targets and SBU target (video 14)

1. [Simple] Brand Target Tracking, year 2027, Critical Care. Seasonal pattern 15 / 20 / 30 / 35, **Save pattern**. **Expected:** saved; total 100. —
2. [Simple] Next to EDAN, **Set target**: Brand's own yearly figure ₹400 L, stretch 25 %. **Expected:** stretched target ₹500 L shown below; **Save** saves. —
3. [Simple] Same for Maquet: ₹100 L, no stretch, **Save**. —
4. [Simple] Open EDAN's and Maquet's quarters. **Expected:** Jan–Mar EDAN ₹75 L, Maquet ₹15 L. —
5. [Simple] Year 2026 page, open Medion. **Expected:** Jan–Mar 2027 ₹10 L (unchanged). —
6. [Complex: cross-screen] Target & Coverage Planning, Jan–Mar 2027, Critical Care, **Team Targets**. **Expected:** SBU target ₹100 L (EDAN 75 + Maquet 15 + Medion 10). **Set target** Arun Adarsh ₹60 L, Nishad K V ₹40 L. **Expected:** no warning, no fix 1 line. —
7. [Simple] Fix 1, SBU wording: change Nishad to ₹35 L. **Expected:** "You've passed on ₹95 L of the SBU target of ₹100 L. The other ₹5 L isn't passed on yet: include it in your target plan." (D1, 13 Dec; Haroon is General Manager. An Admin sees it end at "isn't passed on yet."); no warning colour. Set Nishad back to ₹40 L. —
8. [Complex: visual check] Brand Target Tracking and Team Targets: every date shown reads like "11 Dec 2026" or "11 Dec 2026, 10:51 AM". —

## B — Arun Adarsh: pass the target on (video 14b)

1. [Simple] Target & Coverage Planning, Jan–Mar 2027, **My Targets**. **Expected:** ₹60 L. —
2. [Simple] **Team Targets**, **Set target** Vivek ₹45 L, Save. **Expected:** "You've passed on ₹45 L of your ₹60 L target. The other ₹15 L isn't passed on yet: include it in your target plan." (D1), not a warning. —
3. [Simple] Change Vivek to ₹65 L. **Expected:** "You've passed on ₹65 L, ₹5 L more than your ₹60 L target." (D1). Set Vivek back to ₹45 L. —
4. [Complex: phone layout] Phone width, Team Targets as Arun. **Expected:** the fix 1 line wraps under the list as the warning does today; nothing runs past the card. —

## C — Vivek: the rep's plan (nothing changes)

1. [Simple] **My Targets**. **Expected:** ₹45 L, Jan–Mar 2027 (video 14b scene 04). —
2. [Complex: multi-step] **My Plans** → **Plan** for Jan–Mar 2027: the P3 hospital ₹45 L; **Split by Brand** EDAN ₹30 L, Maquet ₹15 L; **Submit for approval**. **Expected:** no "My team" box anywhere on the form; status Pending Approval; Plan total ₹45 L. —

## D — Haroon: before Arun sends his figure (D5, D6)

1. [Complex: cross-role] Target & Coverage Planning, **Team Plans**, Jan–Mar 2027. **Expected:** Arun's row, beside his name, "Figure: not sent yet" with under it "Reps: Vivek ₹45 L waiting for Arun Adarsh" (D6); Nishad's row "not sent yet" with no reps line; the SBU total ₹0 with the note "2 managers haven't sent a figure yet"; a Target column (Arun ₹60 L, Nishad ₹40 L). —
2. [Simple] Brand Target Tracking, Jan–Mar 2027. **Expected:** Team committed ₹0 for EDAN and Maquet — Vivek's plan does not count (D5). —

## E — Arun Adarsh: approve Vivek, send his own figure (fixes 2, 3)

1. [Simple] **Needs Your Approval**: Vivek's plan, **Approve**. **Expected:** Vivek's plan Approved. —
2. [Complex: multi-step] **My Plans** → **Plan**: the P3 hospital ₹15 L; "My team" ₹40 L; **Split by Brand** EDAN ₹40 L, Maquet ₹15 L. **Expected:** Plan total ₹55 L (hospital + "My team"); the split must add up to ₹55 L. **Submit for approval**. —
3. [Simple] **Team Plans**. **Expected:** reps check line "Your reps' plans add up to ₹45 L, ₹5 L above your team figure of ₹40 L" (D9, plan wording; total only, no brand lines). —
4. [Complex: phone layout] Phone width, the plan form as Arun: "My team" is its own block above the hospital blocks (label, then amount); the brand split where it is today; Team Plans cards and the reps check line above them. Nothing runs past the card. —
5. [Complex: visual check] Plan form, Needs Your Approval and Team Plans: every date reads like "11 Dec 2026" or "11 Dec 2026, 10:51 AM". —

## F — Nishad K V: hide-check and a manager without reps

1. [Complex: hide-check] **Team Plans** and **Team Targets**, Jan–Mar 2027. **Expected:** no Arun Adarsh, no Vivek, no reps check line. —
2. [Simple] **My Plans** → **Plan**: the P3 hospital ₹40 L, EDAN ₹40 L, **Submit for approval**. **Expected:** no "My team" box (he has no reps, D2). —

## G — Haroon: approve and check what counts (fix 3)

1. [Complex: cross-role] **Team Plans**. **Expected:** Arun row ₹55 L, target ₹60 L, "₹5 L below target" in neutral words; opening it shows the same reps check line as E3; Vivek's ₹45 L listed under Arun but not in the total; Nishad ₹40 L "on target". SBU total ₹95 L; the "not sent yet" note gone. —
2. [Simple] **Needs Your Approval**: **Approve** Arun's and Nishad's plans. —
3. [Simple] Brand Target Tracking, Jan–Mar 2027. **Expected:** Team committed EDAN ₹80 L (Arun 40 + Nishad 40), Maquet ₹15 L; Vivek's ₹30 L / ₹15 L not added. —
4. [Complex: cross-screen] Target vs Actuals, Quarter, Jan–Mar 2027, Critical Care. **Expected:** Arun's row Plan ₹55 L, Won = the team's Won (his and Vivek's), "own ₹X L" beside it; % = team Won ÷ ₹55 L (D8). —
5. [Complex: phone layout] Phone width: Team Plans (Target and "below target" as extra lines in each card), Brand Target Tracking, Target vs Actuals ("own ₹X L" one more line in the card). Every row and arrow opened; nothing runs past the card. —
6. [Complex: visual check] Team Plans, Brand Target Tracking and Target vs Actuals: every date reads like "11 Dec 2026" or "11 Dec 2026, 10:51 AM". —

## H — A rejected revision counts ₹0 (fix 4)

1. [Complex: multi-step] As Arun: **Revise** his plan, "My team" ₹50 L (total ₹65 L, EDAN ₹50 L, Maquet ₹15 L), note "E2E revision", **Submit for approval**. —
2. [Simple] As Haroon: **Reject** it with a note. —
3. [Complex: cross-screen] As Haroon. **Expected:** Brand Target Tracking Team committed EDAN ₹40 L, Maquet ₹0 (Arun counts ₹0); Team Plans Arun's row "Rejected — last approved ₹55 L" as text, not in the SBU total (₹40 L); Target vs Actuals Arun's row, under Won %, "Rejected — last approved ₹55 L", the same line under the boxes on Arun's own screen (D10). —

## I — Year view

1. [Simple] Target vs Actuals, Year view covering Jan–Mar 2027. **Expected:** the same counting as G4/H3: managers' figures only, Vivek's plan not added. —

## J — Clean-up (after the E2E, before videos 14 and 14b)

1. [Complex: Claude — Dev data clean-up] Claude adapts `dev_remove_jan_mar_2027_test_plans.py` to remove everything this E2E saved for Critical Care: Jan–Mar 2027 plans (with their hospitals and brand splits) and bell notifications about them, the people's targets for Jan–Mar 2027, the 2027 seasonal pattern, and EDAN's and Maquet's 2027 year targets with their quarter rows. Kept: the 2026 page (pattern, EDAN, Maquet, Medion and Medion's ₹10 L) and Fahad's Imaging plan. Dry run shown to Basheer first; applied only on his yes; read back as Haroon. —
