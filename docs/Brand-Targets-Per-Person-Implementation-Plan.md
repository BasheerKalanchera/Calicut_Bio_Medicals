# Brand Targets per Person — Implementation Plan

**Status:** Draft, 2026-12-15, in three stages (Basheer, 15 Dec, Plan &
Chore 2). Aim: on UAT on 19 Dec with every stage that has passed its E2E by
18 Dec. Backup: Target Plan Fixes alone.
**Traceability rows:** 6.5 Product Category Targets (delivered as brand-wise
target splitting) — extends it; no new row.
**Design / discussion:** Progress-Archive 2026-12, 15 Dec (Plan & Chore 2).
**E2E:** steps are in each stage below. On approval they move to
`docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`, one section per
stage, where Pass/Fail is recorded.

## Decisions

Scope and timing

- D1. A brand's quarter figure is divided among the team the way the SBU total is today: one figure per brand for each person, their total is those figures added up. Who sets targets doesn't change (BR-PL-12) — Basheer, 2026-12-15
- D2. Three stages, built and tested one by one, each with its own E2E section: 1 Targets by brand, 2 Plans by brand, 3 Results by brand — Basheer, 2026-12-15
- D3. Build on Dev now. Whatever is ready by 18 Dec goes to UAT on 19 Dec and is used for the Target and Plan meetings; otherwise Target Plan Fixes is the backup (replaces "not in the first quarter" of earlier on 15 Dec) — Basheer, 2026-12-15
- D4. "Ready" means: built, code-reviewed, and every E2E step of that stage passed on Dev by the evening of 18 Dec. A stage that isn't ready stays off `main`, so it can't hold back the ones that are — Basheer, 2026-12-15
- D5. The UAT move on 19 Dec is a full move: it also takes Activity Types, Hand Over Work, Marketing User access and the Date Format Sweep, an exception to "UAT moves wait for adoption" (Deployment-Topology) — Basheer, 2026-12-15
- D6. The Target Plan Fixes clean-up (its section J) and videos 14 and 14b wait until the last stage that will make 19 Dec has been tested — Basheer, 2026-12-15

Stage 1

- D7. Team Targets: setting a target shows one box for each brand that has a figure to divide (Haroon: the SBU's brands with a target that quarter; a manager: the brands in their own target), plus "Add brand" for any other active brand. The total is worked out, not typed — proposed
- D8. The "passed on" line stays for the total, and one line is added for each brand whose figures don't match. Shown, never blocked — proposed
- D9. A person's brand breakdown is seen by the people who see their target today: the person, those above them, Admin and General Manager. Brand Target Tracking stays Admin and General Manager only — proposed
- D10. My Targets shows the brand breakdown under the total — proposed
- D11. Targets set before this ships keep their total everywhere. In an SBU with one active brand the app puts the whole figure on that brand; in the others it shows "Not split by brand" until the manager next changes the target — Basheer, 2026-12-15

Stage 2

- D12. A manager's plan form has two brand splits, headed "Own Plan" and "My Team". "My Team" starts filled in from the brand targets given to the reps and is changeable (extends Target Plan Fixes D15, replaces its D4 "one split for the whole plan") — Basheer, 2026-12-15
- D13. The "Own Plan" split starts filled in too: a rep's brand targets; for a manager, their brand targets less what they passed on. Changeable, and must add up to the customers' total before sending — Basheer, 2026-12-15
- D14. Each brand shows its target beside the planned figure; below target gives a warning and never blocks sending — Basheer, 2026-12-15
- D15. Reps' plans never change the manager's plan by themselves; Team Plans shows the difference — Basheer, 2026-12-15
- D16. If a brand target changes after a plan is started, the plan keeps its figures and shows the new target beside them — Basheer, 2026-12-15
- D17. Team Plans: below today's total line, one line for each brand where the reps' plans differ from the manager's "My Team" figure for that brand — Basheer, 2026-12-15
- D23. The "My Team" total is worked out from its brand figures, not typed separately — proposed
- D18. Customers and brands stay two separate splits; a customer row doesn't name a brand. Brand per customer goes to the Backlog — proposed

Stage 3

- D19. Target vs Actuals, Quarter view, a person's "By brand" table gets a Target column beside Planned and Won. A target not split shows as one line "Not split by brand" — proposed
- D20. Brand Target Tracking's quarter table gets a Won column: everyone's Won (paid) for that brand in that quarter — proposed

Other

- D21. No customer targets from above: the rep decides which customers deliver each brand's figure — proposed
- D22. The Backlog's "Brand-split on/off switch per SBU" is dropped once Stage 2 ships, because the split arrives filled in — proposed

## Figures and sources

- 1 active brand in Imaging — `docs/Brand-Level-Target-Planning-Implementation-Plan.md`, note of 2026-09-23; not counted again
- 13 active brands in Critical Care — Dev, 2026-12-12, Target Plan Fixes test plan
- Jan–Mar 2027 = 2026-Q4; Oct–Dec 2026 = 2026-Q3 — `scripts/quarter.py`, 2026-12-15
- 18 and 19 Dec — Basheer, 2026-12-15; meetings 19–23 Dec — Basheer, 2026-12-15
- 121 commits and 3 migrations (0070, 0071, 0072) on `main`, not on UAT — git, `origin/uat..origin/main`, 2026-12-15
- 5 Area Managers on UAT with Oct–Dec 2026 targets — UAT read-only check, 2026-12-01, Progress-Archive
- People, reporting lines, and the existing Jan–Mar 2027 targets (SBU ₹100 L = EDAN 75 + Maquet 15 + Medion 10; Arun ₹60 L, Nishad ₹40 L, Vivek ₹45 L) — Target Plan Fixes test plan, set on Dev 15 Dec
- Per-person brand figures in the E2E steps, and every figure in section 1 — made-up examples

## 1. In plain terms

**Today.** Brand Target Tracking holds each brand's quarter figure and adds
them into the SBU target. Haroon divides that total among the Area Managers,
and they divide theirs among their reps, one figure per person. The brand
figures stop at Haroon, so a rep's split by brand is a guess.

**After Stage 1, Targets by brand.** On Team Targets, the person setting a
target enters a figure per brand and the app adds them up. On My Targets,
each person sees their total and its brands. Plans still work as today.

**After Stage 2, Plans by brand.** The plan form opens with the brand split
filled in from those targets. A manager's form has two splits: "Own Plan"
(their own customers) and "My Team". On Team Plans the manager sees, brand by brand,
where the reps' plans differ from their "My Team" figures.

**After Stage 3, Results by brand.** Target vs Actuals shows Target, Planned
and Won for each brand. Brand Target Tracking shows each brand's Won beside
its target.

**If only some stages make it to UAT.** Stage 1 works alone: people see
their brand targets and type the plan's split themselves, as today. Stages 1
and 2 work without Stage 3. Stages 2 and 3 both need Stage 1, except the Won
column, which needs nothing.

**Targets already set.** Their totals stay and count everywhere. Imaging's
go onto its one brand automatically. Critical Care's show "Not split by
brand"; nobody has to go back and split Oct–Dec.

### On a phone

- Team Targets: each person stays a card. While editing, the brand boxes sit one under the other, then "Add brand", the total, Save and Cancel. Otherwise the card shows the total with the brands in small text below.
- "Passed on" lines: the total line, then the brand lines stacked under it.
- My Targets: the brand list wraps under the total. Annual view: the same under each quarter.
- Plan form, "My Team": one row per brand (name, amount), then the worked-out total. "Own Plan" (a rep's form: "Split by Brand"): one row per brand, with the target in grey under the name.
- Plan form, manager only: a short "Whole plan by brand" list, one line per brand: planned, target.
- Team Plans: brand lines stacked under the reps' total line in the manager's card.
- Target vs Actuals "By brand": each brand is a card with Target, Planned, Won.
- Brand Target Tracking: the quarter card gets a Won line.

## 2. Build order

**Before Stage 1 starts**

1. Target Plan Fixes finishes its E2E, and its remaining code is committed and pushed. Both change the same files, and it is the backup, so it must be complete on its own first.
2. Its Dev data stays (D6): the three targets without a brand split are the "older target" cases Stage 1 needs.

**Working rule for each stage:** build on a branch, automated tests, code
review, then merge to `main`, then E2E on Dev, with Basheer's go before the
next stage starts. If a stage's E2E fails and can't be fixed by 18 Dec, its
commits are taken back off `main` before the UAT move.

**Target days:** Stage 1 on 16 Dec, Stage 2 on 17 Dec, Stage 3 on 18 Dec.
These follow from the 18 Dec date; they are not estimates.

### Stage 1 — Targets by brand

Build:

1. New table for a target's brand figures, with the same access as the target itself (migration 0073). It also puts existing one-brand-SBU targets on their brand (D11).
2. Server: saving a target takes brand figures and works out the total, both saved together or not at all. Reading Team Targets also returns each person's brands, the viewer's own brands, and the brand figures to compare with.
3. Team Targets (D7, D8), Quarter and Annual views.
4. My Targets (D10), Quarter and Annual views. Haroon's card lists the SBU's brands.

Stops working on Dev meanwhile: nothing once merged. A phone still running
the old screen can't save a target until it is refreshed; the message says so.

**E2E, Stage 1** (Dev, Jan–Mar 2027, Critical Care)

Pre-flight:

- P1. [Simple] Dev backend restarted; Dev is at migration 0073.
- P2. [Complex: Claude — read-only Dev check] Reporting lines, the figures above, and that Nishad K V is not above or below Arun Adarsh.

Haroon Sidheeq (General Manager):

1. [Simple] Target & Coverage Planning, **Team Targets**. **Expected:** Arun ₹60 L and Nishad ₹40 L, each "Not split by brand"; the total line is unchanged.
2. [Simple] **Change** Arun. **Expected:** boxes for EDAN, Maquet and Medion only, "Add brand" for the rest, and a note that ₹60 L isn't split yet.
3. [Complex: multi-step] Arun EDAN ₹45 L, Maquet ₹15 L, Save. **Expected:** total ₹60 L worked out; lines for EDAN and Medion not fully passed on; none for Maquet.
4. [Complex: multi-step] Nishad EDAN ₹30 L, Medion ₹10 L, Save. **Expected:** total ₹40 L; no lines left.
5. [Simple] Change Nishad's Medion to ₹5 L, EDAN to ₹35 L. **Expected:** no total line, but brand lines: EDAN ₹5 L more, Medion ₹5 L not passed on. Set both back.
6. [Simple] **Add brand** on Nishad, pick a brand with no target, then Cancel. **Expected:** nothing saved.
7. [Simple] **My Targets**. **Expected:** the SBU's ₹100 L with EDAN 75, Maquet 15, Medion 10.
8. [Complex: cross-screen] **Team Plans**, Target vs Actuals. **Expected:** Arun's and Nishad's target totals are the same as before Stage 1.

Arun Adarsh (Area Manager):

9. [Simple] **My Targets**. **Expected:** ₹60 L: EDAN ₹45 L, Maquet ₹15 L.
10. [Complex: multi-step] **Team Targets**, **Change** Vivek: EDAN ₹30 L, Maquet ₹15 L, Save. **Expected:** boxes for EDAN and Maquet only; total ₹45 L; "₹15 L isn't passed on yet" for the total and for EDAN.
11. [Simple] **Remove** Vivek's target, then set it again. **Expected:** "Not set" in between, no brands left behind.

Vivek (Sales Staff):

12. [Simple] **My Targets**. **Expected:** ₹45 L: EDAN ₹30 L, Maquet ₹15 L. No Team Targets tab.

Nishad K V (Area Manager):

13. [Complex: hide-check] **My Targets** and Target vs Actuals. **Expected:** own brands only; nothing of Arun's or Vivek's; Brand Target Tracking doesn't open.

An Imaging Area Manager (chosen in P2):

14. [Simple] **My Targets**, a quarter with an older target. **Expected:** the whole figure on the one brand.

Layout:

15. [Complex: phone layout] Team Targets (Quarter while editing with three brands, Annual) and My Targets (both views) at 390, 768 and 1280 px. **Expected:** nothing runs past the card.

### Stage 2 — Plans by brand

Build:

1. The saved brand split keeps the whole plan's figure per brand and gets a second figure: how much of it is "My Team" (migration 0074). Everything that reads the split today keeps working unchanged.
2. Server: on sending, the "My Team" brand figures must add up to "My Team", and the rest to the customers' total. A draft may be incomplete, as today.
3. Plan form (D12–D14, D16), and the plan details the approver sees.
4. Team Plans brand lines (D17).

Stops working on Dev meanwhile: nothing once merged. Plans sent earlier show
no brand lines on Team Plans until revised.

**E2E, Stage 2** (same quarter and people)

Pre-flight:

- P3. [Simple] Dev backend restarted; Dev is at migration 0074.
- P4. [Complex: Claude — Dev data] The Target Plan Fixes plans of Arun and Vivek for Jan–Mar 2027 are removed, so new plans can be started. Shown first; only on Basheer's yes.

Vivek:

1. [Simple] **My Plans**, **Plan**. **Expected:** "Split by Brand" already EDAN ₹30 L, Maquet ₹15 L, targets beside them; no "My Team".
2. [Complex: multi-step] Add KIMS Hospital Trivandrum ₹45 L; Maquet ₹10 L, EDAN ₹35 L. **Expected:** "Fully allocated"; a warning that Maquet is ₹5 L below target. **Submit for approval** works.

Arun Adarsh:

3. [Simple] **My Plans**, **Plan**. **Expected:** "My Team" EDAN ₹30 L, Maquet ₹15 L, total ₹45 L; "Own Plan" EDAN ₹15 L.
4. [Complex: multi-step] Add aster medicity ₹15 L. **Expected:** plan total ₹60 L; "Whole plan by brand" EDAN ₹45 L of ₹45 L, Maquet ₹15 L of ₹15 L; no warning. **Save draft**, reopen: the same figures.
5. [Complex: multi-step] Change "My Team" Maquet to ₹20 L. **Expected:** "My Team" ₹50 L. Set back to ₹15 L, **Submit for approval**.
6. [Complex: cross-role] **Team Plans**. **Expected:** the total line says matching; EDAN reps ₹35 L, ₹5 L above ₹30 L; Maquet reps ₹10 L, ₹5 L below ₹15 L.
7. [Complex: cross-tab] **Team Targets**: Vivek EDAN ₹25 L. Open Arun's plan with **Revise**. **Expected:** "My Team" EDAN still ₹30 L. Close without saving; set Vivek back to ₹30 L.

Haroon:

8. [Complex: cross-role] **Needs Your Approval**, Arun's plan. **Expected:** "Own Plan" and "My Team" splits shown apart. **Approve**. Team Plans shows the two brand lines under Arun.
9. [Simple] Brand Target Tracking, Jan–Mar 2027. **Expected:** Team committed counts Arun's EDAN ₹45 L and Maquet ₹15 L; Vivek's not added on top.
10. [Simple] **My Plans**, **Plan** (after setting Nishad's EDAN to ₹25 L). **Expected:** own split EDAN ₹5 L; no "My Team". Close; set Nishad back.

Nishad K V:

11. [Complex: hide-check] **Team Plans**, and **Plan**. **Expected:** no lines about Arun or Vivek; own split filled with EDAN ₹30 L, Medion ₹10 L; no "My Team".

Layout:

12. [Complex: phone layout] Plan form as Arun and as Vivek, plan details, Team Plans cards with brand lines, at 390, 768 and 1280 px. **Expected:** nothing runs past the card.

### Stage 3 — Results by brand

Build:

1. Won column on Brand Target Tracking (D20). No migration. It needs neither earlier stage, so it can be built while Stage 1 or 2 is being tested.
2. Target column in "By brand" (D19). No migration.

Stops working on Dev meanwhile: nothing.

**E2E, Stage 3**

Pre-flight:

- P5. [Complex: Claude — read-only Dev check] A Critical Care brand with Won in Oct–Dec 2026, its amount, and one shared Opportunity if there is one.

Haroon:

1. [Complex: cross-screen] Brand Target Tracking, Oct–Dec 2026, the P5 brand. **Expected:** Won equals the P5 amount; a shared Opportunity is counted once.
2. [Simple] Jan–Mar 2027, EDAN. **Expected:** Won ₹0; Target, Team committed and Gap unchanged.
3. [Complex: cross-screen] Target vs Actuals, Jan–Mar 2027, Arun, "By brand". **Expected:** EDAN Target ₹45 L, Planned ₹45 L; Maquet ₹15 L, ₹15 L; "as of" date written like 15 Dec 2026.
4. [Simple] Nishad, "By brand". **Expected:** EDAN ₹30 L and Medion ₹10 L.
5. [Simple] Oct–Dec 2026, a person with an older target (chosen in P5). **Expected:** "Not split by brand" with their total.

Nishad K V:

6. [Complex: hide-check] Target vs Actuals. **Expected:** own brand targets only.

Layout:

7. [Complex: phone layout] "By brand" and the Brand Target Tracking quarter table at 390, 768 and 1280 px. **Expected:** nothing runs past the card.

### UAT move, 19 Dec

1. 18 Dec evening: list the stages that are ready (D4); Basheer says go or falls back to Target Plan Fixes.
2. UAT backup, the fresh-install check, then the move (`docs/Deployment-Topology.md`), each with its own approval.
3. Haroon checks on UAT that Jan–Mar 2027 brand figures are set on Brand Target Tracking. Without them there are no brands to divide. Not checked yet: needs Basheer's yes to read UAT.
4. User Manual sections for the changed screens, the last step of every UAT move.
5. After the last stage: Target Plan Fixes section J clean-up, extended to the new brand figures; then videos 14 and 14b.

## 3. What could be affected

Code search 15 Dec. Each is checked before and after in the stage named.

(a) Screens that ask for a person's target directly:
- Team Targets, Quarter and Annual — Stage 1 steps 1–6, 10, 15
- My Targets, Quarter and Annual — Stage 1 steps 7, 9, 12, 14, 15
- Plan form ("My Team" starting figure) — Stage 2 steps 3–5
- Target & Coverage Planning, the tab list (who gets Team Targets) — Stage 1 steps 12, 13

(b) Screens that show the target's total from another request, and must not change:
- Team Plans' Target column and "Nothing to plan" — Stage 1 step 8
- Target vs Actuals, Quarter and Year — Stage 1 step 8

(c) Screens that reuse or refresh the same data:
- Brand Target Tracking refreshes Team Targets after a save; it must refresh the brand boxes too — Stage 1 step 2
- Brand Target Tracking's Team committed and Gap, and Target vs Actuals' Planned per brand, read the plan's brand split that Stage 2 extends — Stage 2 step 9, Stage 3 steps 2, 3
- Plan details for the approver — Stage 2 step 8

## 4. Not in this plan (with reasons)

- Customer targets set from above (D21): the rep knows their customers best.
- Brand per customer row (D18): heavier; Backlog.
- Product-category targets: Phase 2, as in the Brand-Level plan.
- Brands in Target vs Actuals' Year view: it has no brand table today.
- A bell notification when a target is set: already its own Backlog entry.
- Three levels of managers: the roll-up stays one level deep (BR-PL-13).

## 5. Business rules and records to update

Each with the stage that ships it:
- Stage 1: BR-PL-12 (one figure per brand, total worked out; older targets). Brand-Level plan decision 3 ("no top-down cascade") and Annual plan D33 ("not per brand") marked replaced.
- Stage 2: BR-PL-07 ("My Team" split) and BR-PL-13 (brand lines). Target Plan Fixes D4 marked replaced. Backlog: drop the on/off switch (D22), add brand per customer (D18).
- Stage 3: the Target vs Actuals lines in BR-PL-12.
- UAT move: the adoption exception (D5) in Deployment-Topology.
- Team Training plan: which stages the meetings use.

## 6. Technical addendum

Read from the working tree, 2026-12-15 (backend paths under `backend/app/domains/planning/`).

**Stage 1**
- Migration 0073: `person_quarter_target_brand` (`target_id` FK ON DELETE CASCADE, `brand_id`, `amount_lakhs` NUMERIC(15,2) ≥ 0, unique target + brand), modelled on `TargetPlanBrandSplit` (`models.py:63`). RLS by EXISTS on the parent: read as `person_quarter_target`, write as its insert/update/delete policies. `updated_at` and audit triggers, the audit one passing the parent as `target_plan_brand_split` does. Backfill for SBUs with exactly one active brand; check the row count under forced RLS.
- `target_amount_lakhs` stays and equals the brand sum, so every reader of the total is untouched: `service.py:658`, `:1179`, `:1415`; `repository.py:478`, `:830`. Set in `PersonTargetService.set_target` (`service.py:1032`), same transaction; no brand rows = not split.
- `PersonQuarterTargetSet` takes `brand_amounts`. Total-only is accepted only for an SBU with no active brand; otherwise a 422 asking to refresh. Brands must be active and of the person's SBU; duplicates refused; ₹0 rows not stored.
- `TeamTargetsResponse` gains `own_brands`, `compare_to_brands` and `brands` per report. For Admin/GM `compare_to_brands` reads `BrandVendorTarget`, active brands only, matching `active_sbu_targets`.
- The audit history reader has no entry for `person_quarter_target` (`audit/repository.py`); the trigger still records changes. Not extended here.
- Frontend: `TeamTargetsPanel.tsx`, `MyTargetsCard.tsx`, `types/targetPlanning.ts`, regenerated `api.ts`. Query key unchanged (`planning / team-targets`).

**Stage 2**
- Migration 0074: `target_plan_brand_split.team_split_amount_lakhs` NUMERIC(15,2) NULL, check 0 ≤ team ≤ split. `split_amount_lakhs` stays the whole plan's figure, so `get_brand_rollups` and Target vs Actuals are untouched. NULL = sent before Stage 2.
- `_apply_brand_splits` (`service.py:296`): on submit also sum(team) = `team_amount_lakhs`.
- `TargetPlanDialog.tsx`: prefill only for a new plan and until typed, as `typedTeamAmount` does today (`:93`).
- `get_roster` (`service.py:1407`): `reps_brand_totals` beside `reps_total`, counting the same waiting or approved plans; lines in `TargetPlanningScreen.tsx` `repsCheckText` (`:154`). `TargetPlanDetails.tsx:95` for the two splits.

**Stage 3**
- `BrandRollupResponse` gains `won_lakhs`: one grouped query by brand over Won items by `closed_at`, not through the credit join, so a shared Opportunity counts once. Same Admin/GM check as today. Items without a product have no brand and are left out, as in `won_by_person_brand` (`repository.py:679`).
- `TargetVsActualBrand` gains `target_lakhs`; a brand with only a target still gets a row (`service.py:1513`). `TargetVsActualsPerson.tsx`, `BrandTargetTrackingScreen.tsx:197`.

**Tests per stage:** access for each role (including a peer manager), total = brand sum, rollback when one brand row fails, older targets, the submit rules, and unchanged totals on Team Plans and Target vs Actuals.

**UAT route (D5):** the target-only alternative is a `hotfix/` branch from `uat`; migrations 0072–0074 would have to be re-pointed past 0070 and 0071 and reconciled afterwards.
