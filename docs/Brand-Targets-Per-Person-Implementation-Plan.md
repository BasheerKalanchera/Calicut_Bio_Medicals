# Brand Targets per Person — Implementation Plan

**Status:** Approved — Basheer, 2026-12-16 (each stage under its own heading
in section 2). Stage 1 built and its E2E passed, 16 Dec (`4ec59aa`); Stage 2
on `main` and Dev, E2E passed 16 Dec (`e468501`); Stage 3 built
16 Dec (`934642c`, `61e8fca`, `ffc2506`; reviewed up to `ffc2506`), on
`main` 17 Dec (`0b5da3f`), E2E passed 17 Dec (`79f4ee9`). Three stages (Basheer, 15 Dec,
Plan & Chore 2). All three stages go to UAT on 20 Dec (was 19 Dec; Basheer,
2026-12-17). Backup: Target Plan Fixes alone.
**Traceability rows:** 6.5 Product Category Targets (delivered as brand-wise
target splitting) — extends it; no new row.
**Design / discussion:** Progress-Archive 2026-12, 15 Dec (Plan & Chore 2).
**E2E:** all three stages' steps are in
`docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`, where Pass/Fail is
recorded.

## Decisions

Scope and timing

- D1. A brand's quarter figure is divided among the team the way the SBU total is today: one figure per brand for each person, their total is those figures added up. Who sets targets doesn't change (BR-PL-12) — Basheer, 2026-12-15
- D2. Three stages, built and tested one by one, each with its own E2E section: 1 Targets by brand, 2 Plans by brand, 3 Results by brand — Basheer, 2026-12-15
- D3. Build on Dev now. Whatever is ready by 18 Dec goes to UAT on 19 Dec and is used for the Target and Plan meetings; otherwise Target Plan Fixes is the backup (replaces "not in the first quarter" of earlier on 15 Dec) — Basheer, 2026-12-15
- D4. "Ready" means: built, code-reviewed, and every E2E step of that stage passed on Dev by the evening of 18 Dec. A stage that isn't ready stays off `main`, so it can't hold back the ones that are — Basheer, 2026-12-15
- D5. The UAT move on 19 Dec is a full move: it also takes Activity Types, Hand Over Work, Marketing User access and the Date Format Sweep, an exception to "UAT moves wait for adoption" (Deployment-Topology) — Basheer, 2026-12-15. Moved to Sunday 20 Dec — Basheer, 2026-12-17
- D6. The Jan–Mar 2027 targets and plans stay on Dev for this plan's E2E, so section J of the Target Plan Fixes E2E (its clean-up) isn't needed (Basheer, 2026-12-16). All three stages use them: Stage 1 the targets, Stage 2 the targets and Nishad's approved plan (its step P4 still removes three others), Stage 3 the targets and the new plans. One clean-up after the last stage that will make 19 Dec, then videos 14 and 14b — Basheer, 2026-12-15

Stage 1

- D7. Brands only flow down. Team Targets shows one box for each brand the person setting the target has to divide: for Haroon, every brand of the SBU with a target that quarter on Brand Target Tracking; for a manager, the brands in the target they were given; and so on down. No "Add brand": a new brand starts on Brand Target Tracking. The total is worked out, not typed. A brand a person already has still shows its box if it was later taken away above, so it can be lowered — Basheer, 2026-12-16 (last sentence: detail added by Plan & Chore 2)
- D8. The "passed on" line stays for the total, and one line is added for each brand whose figures don't match. Shown, never blocked — Basheer, 2026-12-16
- D9. A person's brand breakdown is seen by the people who see their target today: the person, those above them, Admin and General Manager. Brand Target Tracking stays Admin and General Manager only — Basheer, 2026-12-16
- D10. My Targets shows the brand breakdown under the total — Basheer, 2026-12-16
- D26. A manager whose own target isn't split by brand can't set targets for their team in that quarter. Team Targets says "Your target isn't split by brand yet. Ask your manager to set it first." ("isn't set yet" when there is no target at all). When the SBU has no brand targets, Haroon and Admin see "No brand has a target for the quarter yet. Set the brand targets on Brand Target Tracking first." **Remove** still works. Replaces today, where a target can be set with nothing above it — Basheer, 2026-12-16
- D27. A brand added to a manager's target later shows on their My Targets and, on Team Targets, as "isn't passed on yet" with an empty box for each person. Nobody below gets it until the manager passes some on. The same for Haroon when a new brand gets a target on Brand Target Tracking. Plans (Stage 2): one not started opens with the brand filled in; a draft keeps its figures and gets a ₹0 row for the brand, with its target and the below-target warning; a sent or approved plan stays as it is, and the row appears on **Revise** (extends D16) — Basheer, 2026-12-16
- D28. Bell when a person's target is set or changed, in Stage 1: "Haroon Sidheeq set your target for Jan–Mar 2027" or "changed your target for…", no amount; the click opens My Targets on that quarter. A removed target gets one too: "Haroon Sidheeq removed your target", no amount and no quarter (the target is deleted, so the bell has nothing to read it from, and nothing new is stored on the bell), the click opens My Targets on the current quarter (Basheer, 2026-12-16, replaces the first version, "no bell when removed"). No bell when nothing changed. Takes over the Backlog entry "Bell notification when a target is set" — Basheer, 2026-12-16
- D31. **Remove** on Team Targets asks first: "Remove Arun's target for Jan–Mar 2027?" with **Remove** and **Cancel**. Today it deletes at once with no question (`TeamTargetsPanel.tsx:63`) — Basheer, 2026-12-16
- D11. Targets set before this ships keep their total everywhere and show "Not split by brand" until the manager next changes them, in every SBU. No special rule for an SBU with one brand: Imaging works like Critical Care, as it will have more brands (replaces the 15 Dec rule that filled in a single brand automatically) — Basheer, 2026-12-16

Stage 2

- D12. A manager's plan form has two brand splits, headed "Own Plan" and "My Team". "My Team" starts filled in from the brand targets given to the reps and is changeable (extends Target Plan Fixes D15, replaces its D4 "one split for the whole plan") — Basheer, 2026-12-15
- D13. The "Own Plan" split starts filled in too: a rep's brand targets; for a manager, their brand targets less what they passed on. Changeable, and must add up to the customers' total before sending — Basheer, 2026-12-15
- D14. Each brand shows its target beside the planned figure; below target gives a warning and never blocks sending — Basheer, 2026-12-15
- D15. Reps' plans never change the manager's plan by themselves; Team Plans shows the difference — Basheer, 2026-12-15
- D16. If a brand target changes after a plan is started, the plan keeps its figures and shows the new target beside them — Basheer, 2026-12-15
- D17. Team Plans: below today's total line, one line for each brand where the reps' plans differ from the manager's "My Team" figure for that brand — Basheer, 2026-12-15
- D23. The "My Team" total is worked out from its brand figures, not typed separately — Basheer, 2026-12-16
- D18. Customers and brands stay two separate splits; a customer row doesn't name a brand. Brand per customer isn't kept in the Backlog either — Basheer, 2026-12-16
- D29. When the brand figures are above the customers' total (a new plan opens with brands filled in and no customers), the form says "Add customers for ₹45 L more, or reduce the brand amounts", in the split's heading and when sending. Replaces "Over by ₹45.00L — reduce brand amounts" — Basheer, 2026-12-16
- D30. A manager who passed on more of a brand than they were given starts that "Own Plan" brand at ₹0, with "passed on ₹5 L more than your target" in place of "left for you". Shown, never blocked — Basheer, 2026-12-16
- D24. The General Manager sets targets by brand exactly as an Area Manager does (Stage 1), but has no "My Team" on his plan, and nor does Admin: his managers' plans already count in the totals, so a figure of his for them would count twice. His "Own Plan" starts at the SBU's brand targets less what he passed on; with the whole target passed on he has nothing to plan (Target Plan Fixes D2 and D16 unchanged). Brand Target Tracking gives him the comparison by brand — Basheer, 2026-12-16
- D25. The top of the plan form shows what is left to plan: a manager "Your target ₹60 L · passed on ₹45 L · left for you ₹15 L", the General Manager the same with "SBU target", a person with no team only "Your target ₹45 L". Each "Own Plan" brand row shows its "left for you" too. "Own Plan" above or below what is left is said in neutral words and never blocks. Part of Stage 2, not of Target Plan Fixes; a hard cap on the General Manager's plan stays in the Backlog — Basheer, 2026-12-16 (from Build & Test's suggestion)
- D32. When a manager passed on more than their whole target, the plan form's top line reads "Your target ₹60 L · passed on ₹65 L · ₹5 L more than your target", in place of "left for you". The General Manager's says "SBU target" instead, as in D25. Shown, never blocked; the same wording as D30 gives for one brand — Basheer, 2026-12-16
- D36. An Admin's plan form has no top line: Admin has no target to compare with — Basheer, 2026-12-16
- D37. Where reps' targets aren't split by brand (set before Stage 1), "My Team" can't be filled in, so a warning under "My Team total" reads "₹X for your team is not split by brand yet — add it here by brand." Saving is not blocked, so a draft saved without adding it drops an older plan's "My team" amount — Basheer, 2026-12-16
- D38. **Revise** on a plan that has a "My team" amount but no "My Team" brand figures (sent before Stage 2): "My Team" opens with the brand targets given to the reps, and "Own Plan" with the saved brand figure less that, never below ₹0. The manager adjusts until they add up, then submits (first noted as D35; renumbered, `main` already used that) — Basheer, 2026-12-16
- D39. Every plan form has an **Own Plan** box holding two inner boxes, **Split by Customers** and **Split by Brand**. A manager with a team then gets "Own total" in that box, followed by **My Team** (brand amounts and "My Team total") and **Whole plan** (the whole plan by brand, then "Plan total"). A form without "My Team" (rep, General Manager) has only the Own Plan box, with "Plan total" under the customers. It replaces the order where "My Team" sat between a manager's customers and their own brand amounts. Only the arrangement and headings changed — Basheer, 2026-12-16

Stage 3

- D19. Target vs Actuals, Quarter view, a person's "By brand" table gets a Target column beside Planned and Won. A brand with a target but no plan or Won still gets a row. A target not split shows as one line "Not split by brand", with dashes under Planned and Won — Basheer, 2026-12-16
- D20. Brand Target Tracking's quarter table gets a "Won (paid)" column after Gap: everyone's Won for that brand in that quarter, a shared Opportunity counted once at full value (BR-FIN-09). Gap stays target less team committed — Basheer, 2026-12-16
- D33. The Won column on Brand Target Tracking (D20) shows a dash for quarters before Oct–Dec 2026, when targets start: ₹0 or a part figure could be read as the brand's real sales — Basheer, 2026-12-16
- D34. The General Manager has no target of their own, so on their page in Target vs Actuals the "By brand" table shows the SBU's brand targets from Brand Target Tracking, as in Stage 1, in a column headed "SBU target" ("Target" on everyone else's). Planned and Won there stay their own. Matches the Target box above it, "Same as SBU target" — Basheer, 2026-12-16. Only Admin and the General Manager see the "SBU target" column, because only they can read brand targets; for anyone else it is left out (Basheer, 2026-12-16, agreed while building)
- D35. Team Targets, while a person's boxes are open: a line under each box, updating as typed: "SBU target ₹75.0L · ₹30.0L left to pass on" ("Your target" for a manager; "₹5.0L more than the target" when over). Left takes off the others' saved figures. Shown, never blocked (D8). Added during Stage 1's E2E — Basheer, 2026-12-16
- D40. Target vs Actuals: the General Manager's Target shows the SBU's target amount, with "Same as SBU target" in small text under it, in the list of people, on their own page and in the Year view ("Target so far"). A dash with the same text where no SBU target is set. Won % is unchanged. It replaces the words alone (4 Nov) — Basheer, 2026-12-17, during Stage 3's E2E

Other

- D21. No customer targets from above: the rep decides which customers deliver each brand's figure — Basheer, 2026-12-16
- D22. The Backlog's "Brand-split on/off switch per SBU" is dropped once Stage 2 ships, because the split arrives filled in — Basheer, 2026-12-16

## Figures and sources

- 2 active brands in Imaging, SonoScape and Sony (one thermal printer, from the November catalogue sync); only SonoScape has a brand target, ₹280 L for Oct–Dec 2026 — Dev read-only check, 2026-12-16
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
(their own customers) and "My Team"; Haroon's has only "Own Plan" (D24). A
line at the top shows the target, what was passed on and what is left to
plan (D25). On Team Plans the manager sees, brand by brand,
where the reps' plans differ from their "My Team" figures.

**After Stage 3, Results by brand.** Target vs Actuals shows Target, Planned
and Won for each brand. Brand Target Tracking shows each brand's Won beside
its target.

**If only some stages make it to UAT.** Stage 1 works alone: people see
their brand targets and type the plan's split themselves, as today. Stages 1
and 2 work without Stage 3. Stages 2 and 3 both need Stage 1, except the Won
column, which needs nothing.

**Targets already set.** Their totals stay and count everywhere, and show
"Not split by brand" in both SBUs. Nobody has to go back and split Oct–Dec.
To change a rep's Oct–Dec target, though, the manager's own has to be split
first (D26).

### On a phone

- Team Targets: each person stays a card. While editing, the brand boxes sit one under the other, then the total, Save and Cancel. Otherwise the card shows the total with the brands in small text below.
- "Passed on" lines: the total line, then the brand lines stacked under it.
- My Targets: the brand list wraps under the total. Annual view: the same under each quarter.
- Plan form, "My Team": one row per brand (name, amount), then the worked-out total. "Split by Brand", inside the "Own Plan" box (D39): one row per brand, with the target in grey under the name.
- Plan form, top line (D25, D32): wraps at the "·" marks; "left for you" in grey under the brand's name in "Split by Brand".
- Plan form, manager only: three boxes, "Own Plan", "My Team", "Whole plan" (D39); "Whole plan" lists one line per brand (planned, target), then the plan total.
- Team Plans: brand lines stacked under the reps' total line in the manager's card.
- Target vs Actuals "By brand": each brand is a card with Target, Planned, Won.
- Brand Target Tracking: the quarter card gets a Won line.

## 2. Build order

**Before Stage 1 starts**

1. Target Plan Fixes finishes its E2E, and its remaining code is committed and pushed. Both change the same files, and it is the backup, so it must be complete on its own first.
2. Its Dev data stays (D6): the three targets without a brand split are the "older target" cases Stage 1 needs.

**Working rule for each stage:** build on a branch, automated tests, code
review, then merge to `main`, then E2E on Dev. The next stage may be built in
the Build session's own copy of the code once the earlier stage is on `main`,
while that stage's E2E runs; it merges, and its migration is applied to Dev,
only after that E2E has passed and Basheer says go (Basheer, 2026-12-16;
replaces "Basheer's go before the next stage starts"). If a stage's E2E fails
and can't be fixed by 18 Dec, its commits are taken back off `main` before the
UAT move, and a later stage that needs it waits too.

**Target days:** Stage 1 on 16 Dec, Stage 2 on 17 Dec, Stage 3 on 18 Dec.
These follow from the 18 Dec date; they are not estimates.

### Stage 1 — Targets by brand

**Stage 1: Approved — Basheer, 2026-12-16.** It doesn't depend on D18–D23.

**Built:** steps 1–6 of 7 on `main`, 16 Dec 2026: `3c15371` (table), `b3eafc3` (server), `47f2e49` (Team Targets), `1350092` (My Targets), `cb3775c` (bell), `fa27125` (fixes from the high code review); `d064fd4`, `4ec59aa` (during the E2E). Step 7: migration 0073 applied to Dev 16 Dec, `alembic current` = 0073 (Build & Test's handover note).

Build:

1. New table for a target's brand figures, with the same access as the target itself (migration 0073). Existing targets are not touched (D11). Nothing in the code depends on an SBU's name or on how many brands it has.
2. Server: saving a target takes brand figures and works out the total, both saved together or not at all. Reading Team Targets also returns each person's brands, the viewer's own brands, and the brand figures to compare with.
3. Team Targets (D7, D8, D26, D27, D31), Quarter and Annual views.
4. My Targets (D10), Quarter and Annual views. Haroon's card lists the SBU's brands.
5. Bell when a target is set, changed or removed (D28).

Stops working on Dev meanwhile: nothing once merged. A phone still running
the old screen can't save a target until it is refreshed; the message says so.

**E2E, Stage 1:** P1, P2 and steps 1–19 in
`docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`.

### Stage 2 — Plans by brand

**Stage 2: Approved — Basheer, 2026-12-16.** Built by the Build session once Stage 1 is on `main`, during Stage 1's E2E; merged after that E2E passes, on Basheer's go. Build & Test runs its E2E.

Build:

1. The saved brand split keeps the whole plan's figure per brand and gets a second figure: how much of it is "My Team" (migration 0074). Everything that reads the split today keeps working unchanged.
2. Server: on sending, the "My Team" brand figures must add up to "My Team", and the rest to the customers' total. A draft may be incomplete, as today.
3. Plan form (D12–D14, D16, D18, D23–D25, D27, D29, D30, D32), and the plan details the approver sees.
4. Team Plans brand lines (D17).

Stops working on Dev meanwhile: nothing once merged. Plans sent earlier show
no brand lines on Team Plans until revised.

**E2E, Stage 2:** P3–P5 and steps 20–32 in
`docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`.

**Built:** steps 1–6 of 7 on the Build branch (`worktree-build`), 16 Dec 2026: `8b51713` (migration 0074 and model), `33968df` (server), `b3ab0b3` (plan form, rep and General Manager), `bf92693` (manager's two splits), `c9663c9` (approver's view, Team Plans lines), `9f3952c` (fixes from the high code review); `5ed8abd` brought in `main`. Step 7: these documents. Merged to `main` (`eca86b4`) and migration 0074 applied to Dev, 16 Dec (`alembic current` = 0074).

### Stage 3 — Results by brand

**Stage 3: Approved — Basheer, 2026-12-16.** Decided on separately from Stage 2 (Basheer, 2026-12-16): when it goes ahead, the Build session builds it after Stage 2's last commit. No commit, review fixes included, mixes the two stages, so Stage 2 can merge without Stage 3 (D4).

Build:

1. "Won (paid)" column on Brand Target Tracking (D20, D33). No migration. It needs neither earlier stage, so it can be built while Stage 1 or 2 is being tested.
2. Target column in "By brand" (D19), headed "SBU target" for the General Manager (D34). No migration. Needs Stage 1.

Stops working on Dev meanwhile: nothing.

**E2E, Stage 3:** P6, P7 and steps 33–40 in
`docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md`.

**Built:** `934642c` ("Won (paid)"), `61e8fca` (Target column), `ffc2506` (review fix), 16 Dec 2026, on the Build branch; merged to `main` (`0b5da3f`) 17 Dec. No migration. E2E change (D40): `79f4ee9`, 17 Dec.

### UAT move, 20 Dec

1. 19 Dec evening: all three stages are ready; Basheer says go, with or without the My Work redesign.
2. UAT backup, the fresh-install check, then the move (`docs/Deployment-Topology.md`), each with its own approval.
3. Haroon checks on UAT that Jan–Mar 2027 brand figures are set on Brand Target Tracking. Without them there are no brands to divide. Not checked yet: needs Basheer's yes to read UAT.
4. User Manual sections for the changed screens, the last step of every UAT move.
5. After the last stage, one Dev clean-up (D6): what section J of the Target Plan Fixes test plan lists, plus the new brand figures and target bells. Dry run shown to Basheer first; applied only on his yes. Then videos 14 and 14b.

## 3. What could be affected

Code search 15 Dec. Each is checked before and after in the stage named.

(a) Screens that ask for a person's target directly:
- Team Targets, Quarter and Annual — Stage 1 steps 1–6, 10, 15–18
- My Targets, Quarter and Annual — Stage 1 steps 7, 9, 12, 14, 15, 18
- Plan form ("My Team" starting figure, "left for you" line) — Stage 2 steps 20, 22–24, 26, 29–31
- Target & Coverage Planning, the tab list (who gets Team Targets) — Stage 1 steps 12, 13

(b) Screens that show the target's total from another request, and must not change:
- Team Plans' Target column and "Nothing to plan" — Stage 1 step 8
- Target vs Actuals, Quarter and Year — Stage 1 step 8

(c) Screens that reuse or refresh the same data:
- Brand Target Tracking refreshes Team Targets after a save; it must refresh the brand boxes too — Stage 1 step 2
- Brand Target Tracking's Team committed and Gap, and Target vs Actuals' Planned per brand, read the plan's brand split that Stage 2 extends — Stage 2 step 28, Stage 3 steps 34, 35
- Plan details for the approver — Stage 2 step 27

## 4. Not in this plan (with reasons)

- Customer targets set from above (D21): the rep knows their customers best.
- Brand per customer row (D18): heavier.
- Product-category targets: Phase 2, as in the Brand-Level plan.
- Brands in Target vs Actuals' Year view: it has no brand table today.
- Old and new figures in the target bell (D28): the bell stores no amounts; My Targets shows them.
- Three levels of managers: the roll-up stays one level deep (BR-PL-13).

## 5. Business rules and records to update

Each with the stage that ships it:
- Stage 1: BR-PL-12 (one figure per brand, total worked out; brands only flow down, D7; nothing to divide yet, D26; bell, D28; older targets). Backlog: remove the target bell entry. Brand-Level plan decision 3 ("no top-down cascade") and Annual plan D33 ("not per brand") marked replaced.
- Stage 2: BR-PL-07 ("My Team" split) and BR-PL-13 (brand lines). Target Plan Fixes D4 marked replaced. Backlog: drop the on/off switch (D22).
- Stage 3: the Target vs Actuals lines in BR-PL-12.
- UAT move: the adoption exception (D5) in Deployment-Topology.
- Team Training plan: which stages the meetings use.

## 6. Technical addendum

Read from the working tree, 2026-12-15 (backend paths under `backend/app/domains/planning/`).

**Stage 1**
- Migration 0073: `person_quarter_target_brand` (`target_id` FK ON DELETE CASCADE, `brand_id`, `amount_lakhs` NUMERIC(15,2) ≥ 0, unique target + brand), modelled on `TargetPlanBrandSplit` (`models.py:63`). RLS by EXISTS on the parent: read as `person_quarter_target`, write as its insert/update/delete policies. `updated_at` and audit triggers, the audit one passing the parent as `target_plan_brand_split` does. No backfill (D11).
- `target_amount_lakhs` stays and equals the brand sum, so every reader of the total is untouched: `service.py:658`, `:1179`, `:1415`; `repository.py:478`, `:830`. Set in `PersonTargetService.set_target` (`service.py:1032`), same transaction; no brand rows = not split.
- `PersonQuarterTargetSet` takes `brand_amounts`. Brand figures are always required: a total-only save is never accepted, for any SBU (Basheer, 2026-12-16; replaces the 15 Dec "total-only for an SBU with no active brand" line, which clashed with D26). Brands must be active and of the person's SBU, and (D7) among those above the person: their manager's own target brands, or the SBU's `BrandVendorTarget` brands for the people at the top; a brand the person already has is also accepted. Checked on the server whoever saves; no brands above = refused with the D26 message. Duplicates refused; ₹0 rows not stored, and a ₹0 for a brand not passed down is ignored, not refused (`fa27125`).
- `TeamTargetsResponse` gains `own_brands`, `compare_to_brands` and `brands` per report. For Admin/GM `compare_to_brands` reads `BrandVendorTarget`, active brands only, matching `active_sbu_targets`.
- The audit history reader has no entry for `person_quarter_target` (`audit/repository.py`); the trigger still records changes. Not extended here.
- Frontend: `TeamTargetsPanel.tsx`, `MyTargetsCard.tsx`, `types/targetPlanning.ts`, regenerated `api.ts`. Query key unchanged (`planning / team-targets`).
- D28: `notify_target_set` in `notification/service.py`, types `PERSON_TARGET_SET` / `PERSON_TARGET_CHANGED`, `entity_type` `person_quarter_target`, called from `set_target` only when a brand figure changed, and a third type `PERSON_TARGET_REMOVED` called from `remove_target` before the delete. `_enriched_select` gets one more outer join, filling the existing plan period and SBU fields. The recipient can already read their own target row (`person_quarter_target_read`). No migration, and no new column on `notification` (Basheer chose this over a stored quarter, 16 Dec). A bell whose target was removed, a removal bell included, has no quarter: the text leaves it out and the click opens My Targets on the current quarter. Same as a plan bell whose plan was deleted (one on Dev, from the 15 Dec E2E clean-up script). Frontend: `notificationDescribe.ts`, `NotificationBell.tsx:88`, a third `kind` for `TargetPlanningScreen.tsx` `initialFocus` (`:532`).

**Stage 2**
- Migration 0074: `target_plan_brand_split.team_split_amount_lakhs` NUMERIC(15,2) NULL, check 0 ≤ team ≤ split. `split_amount_lakhs` stays the whole plan's figure, so `get_brand_rollups` and Target vs Actuals are untouched. NULL = sent before Stage 2.
- `_apply_brand_splits` (`service.py:296`): on submit also sum(team) = `team_amount_lakhs`.
- `TargetPlanDialog.tsx`: prefill only for a new plan and until typed, as `typedTeamAmount` does today (`:93`).
- D24, D25: the pop-up's Team Targets request is switched off for Admin and General Manager today (`NO_TEAM_AMOUNT_ROLES`); the "left for you" line needs it on for the General Manager, and "My Team" stays hidden by role (`utils/teamAmountBox.ts`, since `c055236`). Server refusal stays (`_check_team_amount`, `service.py:191`). Left = `compare_to_lakhs` − `reports_total_lakhs`, per brand `compare_to_brands` − the reports' brands; no new endpoint. The starting figure is never below 0 (D30). A negative total difference switches the top line's last part to the D32 wording.
- D29: the `splitGap < 0` texts in `TargetPlanDialog.tsx`, split heading and submit error.
- `get_roster` (`service.py:1407`): `reps_brand_totals` beside `reps_total`, counting the same waiting or approved plans; lines in `TargetPlanningScreen.tsx` `repsCheckText` (`:154`). `TargetPlanDetails.tsx:95` for the two splits.

**Stage 3**
- `BrandRollupResponse` gains `won_lakhs`: one grouped query by brand over Won items by `closed_at`, not through the credit join, so a shared Opportunity counts once. Same Admin/GM check as today. Items without a product have no brand and are left out, as in `won_by_person_brand` (`repository.py:679`).
- `won_lakhs` is null before `FIRST_SAVED_PERIOD` (`service.py:754`), shown as a dash (D33). Buyback lines have no brand, so the brands' Won can add up to more than the SBU's Won.
- D34: for the `is_general_manager` row, the brand targets come from `BrandVendorTarget` (active brands of the SBU), the source of Stage 1's `compare_to_brands`; the heading changes on the same flag. `PlannedWonTable` is shared with "By customer", so its Target column is optional.
- `TargetVsActualBrand` gains `target_lakhs`; a brand with only a target still gets a row (`_person_response`). `TargetVsActualsPerson.tsx`, `BrandTargetTrackingScreen.tsx:197`.

**Tests per stage:** access for each role (including a peer manager), total = brand sum, rollback when one brand row fails, older targets, the submit rules, and unchanged totals on Team Plans and Target vs Actuals. Stage 3 also: a shared Won Opportunity counts once at full value (Dev has none to check by eye).

**UAT route (D5):** the target-only alternative is a `hotfix/` branch from `uat`; migrations 0072–0074 would have to be re-pointed past 0070 and 0071 and reconciled afterwards.
