# Target Plan Fixes (manager commits one figure) — Implementation Plan

**Status:** Approved, 2026-12-12 (Basheer). Built by the Build session.
**Built:** `af2af2b` (steps 1–3), `5e24b0c` (step 4), `e5c4fef` (step 5), `c031968` (review fixes), `473bc89` (Team Targets wording), `b40767c` (14 Dec review fixes), on `main` and Dev since 15 Dec (`cdf2537`); migration 0072 applied to Dev; `f3d9e27` (15 Dec review fixes), `6a571b4` (D15) and `98450de` (D16 plus the E2E's wording fixes) and `c055236` (16 Dec, the Plan pop-up no longer offers "My team" to the General Manager, found at G8) on `main`. Manual E2E: complete 16 Dec, G8 the last step; J, the Dev clean-up, isn't needed (Basheer, 16 Dec): the data stays for the Brand Targets per Person E2E and is cleaned up once after it (that plan's D6). **On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`).
**Reviewed up to:** `c055236` (`/code-review` medium, 16 Dec; one gap fixed before the commit) — `e5c4fef` on 12 Dec; `c031968`, `473bc89` and `b40767c` by Build & Test on 15 Dec, after the merge (fixes in `f3d9e27`); the D15 and D16 code and the warning by `/code-review` medium on 15 Dec (one finding was a question, answered from the code and Basheer; the rest left, see Backlog "Cap the General Manager's plan…").
**Traceability rows:** none new; changes how Target Planning, Brand Target Tracking and Target vs Actuals count plans.
**Design / discussion:** `docs/Target-Plan-Training-Implementation-Plan.md` (Decisions, and "The four fixes"); Progress-Archive 6–7 Nov and 11 Dec.

## What each person learns (the test for every fix)

These three cards are what Sessions 2a and 2b teach. A fix that can't be explained inside one of them is cut (Basheer, 2026-12-12).
- **Rep:** nothing changes. Plan your hospitals and send the plan to your manager.
- **Area Manager:** your plan has one new box, "My team": your promise for your team's total. Your own hospitals are planned as today, and your whole figure is split by brand once, as today. A line tells you whether your reps' plans add up to your "My team" figure.
- **Haroon:** approve one figure per manager. Team Plans shows each manager's target, their figure, and whether their reps add up to it. Your own plan lists your own hospitals, as today.

## Decisions

Already decided (copied from the training plan, not reopened here):
- A manager commits one figure for their whole target: own hospitals, if they sell, plus one "My team" figure with a brand split. Reps plan as today and the manager approves them. Haroon approves each manager's figure, and Team committed counts those figures (Option 2, lighter form) — Basheer and Haroon, 2026-11-06, confirmed 2026-11-07
- No lock between a manager's figure and the reps' plans; a mismatch is shown, not blocked — Basheer, 2026-11-06, confirmed 2026-11-07
- A plan may be above or below target; the approver decides. The app says so in neutral words, not as a warning — Haroon via Basheer and Basheer, 2026-11-07
- A mismatch between reps' plans and the manager's figure shows at once to the manager, to Haroon inside that team, and on Haroon's list of managers (e.g. "Fazal: reps ₹10 L below"); no bell — Basheer, 2026-11-06 and 2026-11-07
- Moving amounts between reps with the team total unchanged needs no approval from Haroon; a change to the manager's total or brand split needs a note and his approval — Basheer and Haroon, 2026-11-07
- Target vs Actuals judges a manager mainly on the team's Won against their target, with their own Won shown separately — Basheer, 2026-11-07
- Haroon's own plan counts in Team committed beside his managers' figures; Latheef Bhai approves it — Basheer, 2026-11-07
- Team Plans gets a Target column, and each row says when a plan is above or below target — Basheer, 2026-11-07

To decide now:
- D1. Fix 1 wording, Team Targets: when a manager passes on less than their own target, the line reads "You've passed on ₹140 L of your ₹160 L target. The other ₹20 L is your own share." When more: "You've passed on ₹170 L, ₹10 L more than your ₹160 L target." For Haroon dividing the SBU target, the same wording with "the SBU target" — Basheer, 2026-12-11. Changed, Basheer, 2026-12-13: the rest "isn't passed on yet: include it in your target plan." for every manager, General Manager included; for Admin, who doesn't sell, it ends at "isn't passed on yet."
- D2. The "My team" figure is one amount on the manager's plan, beside the hospital list. The plan's total is the hospitals plus "My team". It is offered only to someone who has people reporting to them in that SBU, and never to Admin or General Manager (their managers' figures already count separately) — Basheer, 2026-12-12
- D3. Dropped: every plan still needs at least one hospital (BR-PL-07 unchanged), because every Area Manager also sells today — Basheer, 2026-12-12
- D4. One brand split for the manager's whole figure (own hospitals plus "My team"), as today's form; the reps check compares totals only. Two splits (own and "My team" apart) were turned down: a heavier form and brand logic for a brand-by-brand check — one split, Basheer, 2026-12-12 (replaces his earlier "two splits" the same day). Replaced 15 Dec: a manager's plan has two brand splits (`docs/Brand-Targets-Per-Person-Implementation-Plan.md` D12)
- D5. What counts in Team committed, the plan totals on Team Plans and Target vs Actuals: the plans of the people at the top of the SBU (those who report to the GM or Admin, or to no one) plus the GM's own plan. A rep's plan under a manager stays visible but doesn't count — Basheer, 2026-12-11
- D6. If a manager has no plan that counts (not started, draft, or rejected before any approval), their reps' plans still don't count; Team Plans shows it in the manager's own row, beside their name, as "Figure: not sent yet" (no name repeated; anywhere the name isn't beside it, "Fazal's figure: not sent yet" — Basheer, 2026-12-12), with a line under it listing the reps' plans and their status (e.g. "Reps: Fahad ₹100 L approved · Gopika pv ₹40 L waiting for approval"; made-up figures; "waiting for approval" replaced "waiting for <manager>" — Basheer, 2026-12-15, during the E2E), and the SBU total carries a note "1 manager hasn't sent a figure yet". In the manager's row, "reports to …" comes first under the name, then the "Figure:" and "Reps:" lines, with those two words in bold (Basheer, 2026-12-15, during the E2E). Counting the reps as a stand-in was turned down: more rules, and totals would jump without a visible reason — Basheer, 2026-12-12
- D7. Dropped: one counting rule for every quarter, no cut-over date. The plans on Dev and UAT today are trials; no real plan has been made yet, so there is nothing old to protect — Basheer, 2026-12-12 (replaces his earlier "from Jan–Mar 2027" the same day)
- D8. Target vs Actuals, a manager's own row: Plan is their committed figure; Won is the team's Won (their reps' plus their own); their own Won shows beside it as "own ₹X L". The % is team Won ÷ plan, as today's "of plan" — Basheer, 2026-12-11
- D9. The reps check (fix 3): on the manager's Team Plans card, one line "Your reps' plans add up to ₹100 L, ₹40 L below your team figure of ₹140 L" — total only, no per-brand lines (follows D4). Counts reps' plans waiting for approval or approved. Haroon sees the same line when he opens that manager in Team Plans, and the total line on the manager's row — Basheer, 2026-12-12
- D10. Fix 4: a rejected plan counts ₹0 on every screen (Brand Target Tracking, Team Plans totals, Target vs Actuals) until it is sent again. If an earlier version was approved, the row shows it as text only, e.g. "Rejected — last approved ₹160 L" (made-up figure). Target vs Actuals changes to match (today it counts the last approved total). No old brand split is kept — Basheer, 2026-12-12 (lighter option; replaces his earlier "keep the approved split" the same day)
- D11. Dropped: no My Work change. It was a sentence for a manager whose plan has no hospitals, which can't happen once D3 is dropped — Basheer, 2026-12-12 (replaces his 2026-12-11 wording)
- D12. Not built now: a brand-split on/off switch per SBU. After videos 14 and 14b are recorded on the fixed app, Basheer decides whether planning feels too complicated to start with; only then is the switch planned. Idea and its open details in Backlog "Brand-split on/off switch per SBU" — Basheer, 2026-12-12. Replaced 16 Dec: the switch won't be built (`docs/Brand-Targets-Per-Person-Implementation-Plan.md` D22)
- D13. A rep who has since been deactivated: their Won stays in their manager's row (D8), as it already does in the SBU total — Basheer, 2026-12-13 (code review)
- D14. A deactivated manager whose reps have no new manager yet: counting stays as it is. The manager's sent plan still counts; their reps' plans don't, sent plan or not (D6), until they get a new manager — Basheer, 2026-12-13 (code review)
- D15. On a new plan, the "My team" box starts at the total of the targets the manager has given their reps for that quarter and SBU (empty if none are given yet). The manager can change it, and a saved plan keeps its own figure — Basheer, 2026-12-15 (during the E2E; a box locked to that total, and removing the box, were turned down: less flexible). Built 15 Dec, shown working at E2 step 2.
- D16. The General Manager is expected to plan only the part of the SBU target he has not passed on (SBU target − his managers' targets). When that is ₹0, he is left out of "N of M haven't submitted" (the line reads "all 3 submitted") and his row on Team Plans says "Nothing to plan — full target passed on" in place of "Not started"; a plan he already has shows as normal. When part is left, he counts as "haven't submitted" until he plans it. Area Managers keep planning as today, because every Area Manager sells (D3) — Basheer, 2026-12-15 (during the E2, G1; recommendation accepted). Built 15 Dec, shown working at G1. **Changed 15 Dec (Basheer, at G2): he cannot start a plan either.** When he has passed on the whole target, My Plans (Quarter and Annual view) shows "Nothing to plan — full target passed on" with no Plan button, and the server refuses a new plan from him for that quarter. A plan he already has shows as normal. **Draft or rejected plan he already has (Basheer, 15 Dec, after the code review):** not blocked; its pop-up shows an amber warning that sending it takes the total above the SBU target, and he decides; the approver can reject it afterwards. A hard refusal was turned down. Capping his plan at the part not passed on is not built (Backlog "Cap the General Manager's plan at the part of the target not passed on"). Built in `98450de`; the warning seen on screen at G8 (16 Dec), after the pop-up fix `c055236`.
- D17. **Dropped 15 Dec (Basheer).** A brand-by-brand check line on Team Plans (reps' brand totals against the manager's brand figure) was proposed and not built. The manager's brand split covers his whole figure (own selling plus "My team"), so the two numbers don't measure the same thing and every wording needed a caveat. Basheer's idea instead: give "My team" its own brand split, so the reps' brand totals compare with it exactly. That reverses D4 and is the first step of his bigger plan (brand targets passed down, reps' brand splits adding up the hierarchy), planned as its own feature after this E2E.

## Figures and sources

- Arun Adarsh ₹160 L target, Vivek ₹100 L, ₹60 L passed on short; EDAN and Maquet splits — made-up, from the 6 Nov dry run (training plan steps 5–16)
- Fazal ₹160 L, own ₹20 L, "My team" ₹140 L; Fahad ₹100 L, Gopika pv ₹40 L — made-up, Session 1 example (training plan, decision on Option 2)
- ₹170 L, ₹10 L, "own ₹X L" in the wording — made-up
- Jan–Mar 2027 = 2026-Q4; Oct–Dec 2026 = 2026-Q3 — `scripts/quarter.py`, 11 Dec
- Arun ₹55 L (own hospitals ₹15 L + "My team" ₹40 L), EDAN ₹40 L and Maquet ₹15 L; Vivek EDAN ₹30 L and Maquet ₹15 L, ₹45 L; Haroon ₹100 L passed on (60 + 40) — the E2E test plan's figures (Basheer's run, 15 Dec); the ₹15 L own-hospital part is my arithmetic from them
- Today's behaviour — code read 11 Dec, references in section 6
- Plans on Dev and UAT today are trials, none real — Basheer, 2026-12-12 (D7)

## 1. In plain terms

Today every plan counts the same way. When a rep's plan and their manager's plan are both in, the totals add them together, and the manager's plan only lists the manager's own hospitals. In November Basheer and Haroon decided it should work differently. A manager commits one figure for the whole team. Haroon approves that figure. The totals count the manager's figure, not the reps' plans underneath it. The four fixes make the app work that way.

**Fix 1. Target & Coverage Planning, Team Targets.** When Arun passes on ₹100 L of his ₹160 L target to Vivek, the app warns him he is ₹60 L "short". Arun sells too, so the ₹60 L is his own share. The line will say so without a warning (D1).

**Fix 2. Target & Coverage Planning, My Plans (manager's plan).** A manager's plan form gets a "My team" amount beside the hospital list. The manager lists their own hospitals, as today, fills in "My team", and splits the whole figure by brand once, as today. The plan goes to Haroon as today (D2, D4).

**Fix 3. What counts, and the reps check.** Haroon's Brand Target Tracking ("Team committed"), the Team Plans total and Target vs Actuals count each manager's figure and leave out the reps under them. The reps' plans are still shown. A manager's figure is measured against the team's sales. The manager sees whether the reps' plans add up to the "My team" figure (total only); Haroon sees the same for each manager. Team Plans gets a Target column, and each row says when a plan is above or below its target (D5–D9).

**Fix 4. Brand Target Tracking, a rejected plan.** Today a rejected plan still counts in Team committed, with the figures that were rejected. After the fix, a rejected plan counts ₹0 on every screen until it is sent again; an earlier approved figure shows as text only. Target vs Actuals, which today counts the last approved total, changes to match (D10).

**Where it lands.** Built and tested on Dev. Sessions 2a and 2b run on Dev with the fixes. The fixes reach UAT in the second UAT move (Deployment-Topology). UAT is not touched by this plan.

### On a phone

- Team Targets: the new line wraps under the list, as the warning does today.
- Plan form: the "My team" amount is its own block above the hospital blocks: label, then amount. The brand split stays where it is today.
- Team Plans: each plan is a card; Target and "₹10 L above target" are two more lines in the card. The reps check line sits above the cards.
- Target vs Actuals: "own ₹X L" is one more line in the person's card.

## 2. Build order

Each step ends with tests passing and a checkpoint commit offered.
1. **Fix 1** (wording only, Team Targets). Nothing else changes on Dev.
2. **Database:** the "My team" amount on a plan. Migration applied to Dev, schema file regenerated. Existing plans have no "My team" amount, so nothing on Dev changes yet.
3. **Fix 4** (rejected plan counting) — stands alone: a rejected plan counts ₹0 everywhere.
4. **Fix 2** (plan form, saving, approval view). Until step 5 lands, a manager's "My team" figure is counted *on top of* the reps' plans on Dev, so totals read high.
5. **Fix 3** (what counts, Target vs Actuals, Team Plans Target column, reps check). Ends the double counting from step 4.
6. E2E on Dev (test plan written before the build, `cabio-e2e-testing`).
7. Videos 14 and 14b recorded on the fixed app; Basheer decides whether planning feels too complicated to start with (D12). Then Sessions 2a and 2b.

## 3. What could be affected

Found by code search, 11 Dec:
- (a) Screens that read plan totals or splits: Target & Coverage Planning (My Plans, Needs Your Approval, Team Plans and its year totals, plan details), Brand Target Tracking, Target vs Actuals (Quarter and Year).
- (b) Links that open those screens: the bell's plan notifications open Needs Your Approval or Team Plans.
- (c) Other readers: My Work "My customers this quarter" (approved plans' hospitals; a "My team" amount has no hospital, so unchanged; D11 dropped); Audit Log (new fields must be listed); Target vs Actuals zone table (a "My team" amount has no hospital, so it falls under "No zone", as old plans without hospitals do today).

## 4. Not in this plan (with reasons)

- Bell notification when a target is set — its own Backlog entry ("Bell notification when a target is set").
- Plan form showing last quarter's result or open Opportunities, planned-vs-actual visits — seen while scripting videos 14–16; not part of the November decisions. Backlog if Basheer wants them.
- Any lock between the manager's figure and the reps' plans — decided against (no lock).
- Brand targets passed down the hierarchy, a brand split for the "My team" amount, and reps' brand splits adding up into the manager's — Basheer's bigger plan, separate from this one (15 Dec; D17 dropped). Nothing in this plan checks a rep's brand mix against the manager's.
- A cap on the General Manager's plan at the part of the target not passed on (D16) — Backlog.

## 5. Business rules and records to update

- BR-PL-07: a manager's plan may carry a "My team" amount, still beside at least one hospital (D2, D3); one brand split covers the whole plan, "My team" included (D4).
- BR-PL-12: Team Targets wording (D1); Target vs Actuals manager row (D8).
- New rule after BR-PL-12: "A manager's figure is what counts" (D5, D6, D9), for every quarter (D7).
- BR-PL-05 / BR-PL-08: a rejected plan counts ₹0 on every screen; its last approved figure is shown as text only (D10).
- Same new rule (BR-PL-13), for D16: a General Manager who has passed on the whole SBU target cannot start a plan for that quarter; a draft or rejected plan he has gets a warning, not a block. Written 15 Dec.
- Training plan: "The four fixes" points here.

## 6. Technical addendum

- Fix 1: `sales-os-app/src/components/TeamTargetsPanel.tsx:74-92` (`warning`).
- Fix 2: `target_plan` gets `team_amount_lakhs NUMERIC(15,2) NULL`; `target_plan_brand_split` unchanged (D4: one split, adds up to the whole total); schemas `accounts` `min_length=1` (`backend/app/domains/planning/schemas.py:114,130`) unchanged (D3 dropped); `target_amount_lakhs` = sum of hospitals + team amount; `TargetPlanDialog.tsx`, `TargetPlanDetails.tsx`.
- Fix 3: counting rule in one place, used by `_build_roster` (`service.py:563-588`), `summary_totals` (`repository.py:802-852`) and `get_brand_rollups` (`repository.py:194-212`); top-of-SBU people from `sbu_top_people` (`repository.py:457`); no period gate (D7 dropped); manager row in `get_target_vs_actual` (`service.py:982-1180`), and the Year view; Team Plans columns `TargetPlanningScreen.tsx:847`, Target from `person_targets`; reps check: sum of direct reports' submitted/approved plan totals vs the manager's `team_amount_lakhs`.
- Fix 4: `get_brand_rollups` counts `status != 'DRAFT'`, so REJECTED counts its rejected splits (`repository.py:208`). Change it to `SUBMITTED_PLAN_STATUSES` (`repository.py:35`). Remove the REJECTED fallback to `previous_approved_total_lakhs` from `summary_totals` (`repository.py:821`), `_build_roster` (`service.py:579-582`, `approved_fallback`) and Target vs Actuals (`service.py:1018-1019`); keep the field only to show "last approved" as text. No new table. (Re-read 12 Dec.)
- D16 (My Plans): `TargetPlanService._check_something_to_plan` (create only) reuses `_build_roster`; screen `nothingToPlanIn(roster)` in `TargetPlanningScreen.tsx`; Team Targets saves also reload `["target-plans", "roster"]` (`TeamTargetsPanel.tsx`). The roster flag `nothing_to_plan` is also set for the General Manager's draft or rejected plan (`_NOT_SENT_STATUSES`), so the amber warning in `TargetPlanDialog.tsx` can read it; `expected` still counts such a draft as "not submitted".
- Audit: add `team_amount_lakhs` to `backend/app/domains/audit/repository.py` table specs.
- Tests: planning service and repository tests for each rule; frontend type check and lint.
