# Plan Visibility: a Manager's Own Reports — Implementation Plan

**Status:** Draft, parked 2026-12-26 (Basheer); nothing built. Why, and when to pick it up: `docs/Backlog.md` "Team Plans and Target vs Actuals: a manager sees only their own reports".
**Plan review:** architect-reviewer, 2026-12-26: 4 findings, all checked against the code and rules and corrected here (D4 number, D5 widened, D6 added, second User Manual passage).
**Traceability rows:** 3.1 Target Management (6.4), 3.2 Salesperson/Manager/GM Dashboard (5.3/5.4/5.5). Both stay Done; this corrects who sees what.
**Design / discussion:** Progress-Archive 2026-12, 25 and 26 Dec (Plan & Chore 1).

## Decisions

- D1. On Team Plans and Target vs Actuals, an Area Manager sees only their own plan and the people who report to them. No exceptions — Basheer, 2026-12-26
- D2. Build and test on Dev now. It does not go to UAT before Haroon approves; an exception he names is added before the UAT move — Basheer, 2026-12-26
- D3. The database applies the same limit, so nobody can read a plan the screens hide. Sales Staff can then read only their own plan there too — proposed
- D4. My Work: when a manager looks at someone in their area who doesn't report to them, "My customers this quarter" says "You can see customer plans only for people who report to you." instead of "No approved customer plan for this quarter." The box shows a dash and the list title no number, never 0. The rest of My Work stays as it is — proposed
- D5. Who reports to whom is read as it stands today, for past quarters too. When a person gets a new manager, all their plans and Won, past quarters included, show under the new manager and no longer under the old one. The old manager's own target and plan stay as they were, so a finished quarter's Won % can fall for the old manager and rise for the new one — proposed
- D6. Someone moved to the other SBU who still reports to the Area Manager: their earlier plans and Won in the manager's SBU stay in the manager's view, as BR-PL-13 already says. Today they are left out — proposed

## Figures and sources

- Fazal and Shruthi are both Area Managers in Imaging, both report to Haroon, share only Kodagu, and can each read the other's one plan (2026-Q2, Approved) — read-only UAT look-up, 2026-12-25
- Dev: 17 people, 14 active. No active person in Imaging or Critical Care has a blank manager — read-only Dev query, 2026-12-26
- Dev: 10 "can see today, can't after" pairs, all in Imaging and all through Mangalore: 4 for Area Managers (Demo Manager loses Fahad and Fazal; Fazal loses Demo Manager and Demo Rep), 6 for Sales Staff (Demo Rep and Fahad). Only Fahad has sent plans (2) — same query
- Fazal and Shruthi share no area on Dev — same query
- Latest migration is 0074 — `backend/alembic/versions/`, 2026-12-26

## 1. In plain terms

**What happens today**
- **Target & Coverage Planning, Team Plans tab,** and **Insights Dashboard, Target vs Actuals tab,** show an Area Manager everyone in the SBU whose area overlaps theirs, plus the people who report to them.
- A fellow Area Manager's plan and Won are also added into the viewer's own team total, so the total is too high. This comes from reading the code; it has not been checked on screen.
- The screens show Sales Staff only their own plan, but the database would let them read plans of colleagues in the same area.

**What will change**
- An Area Manager sees their own plan and the people who report to them, and the totals follow (D1).
- The database enforces the same limit (D3).
- **My Work, My customers this quarter:** a manager can still pick anyone in their area. For someone who doesn't report to them, the customer plan can no longer be read, and today's wording would wrongly say that person has no plan. A new line says why it is not shown (D4).

**What stays the same**
- The General Manager, Admin and SBU Managers see what they see now.
- The plan pop-up still names a colleague who has planned the same customer. It uses a separate check.
- Approvals, Team Targets, Brand Target Tracking, Pipeline, Opportunities, activities and the other reports don't change. The other reports still go by area, so an Area Manager's Won there can differ from Target vs Actuals.

**Main risk:** a person whose manager is blank or wrong in the User Directory disappears from their Area Manager's view. Dev has none. UAT is checked before the move (step 4).

### On a phone

No layout changes. Team Plans and Target vs Actuals show fewer people. The D4 line on My Work replaces the existing line in the same place and wraps at phone width.

## 2. Build order

1. **Server and database together, on Dev.** The new rule for the two screens, the migration for the three read policies, and the tests. Basheer runs the migration himself. Regenerate `Physical-Schema.sql`; full backend tests; checkpoint commit. Until step 2, My Work on Dev shows the old, wrong line for someone who doesn't report to the viewer. Nothing else stops working.
2. **My Work line (D4).** Server flag, screen, tests; checkpoint commit.
3. **Code review, then the manual E2E on Dev,** with Demo Manager, Fazal, Fahad and Demo Rep, who overlap in Mangalore.
4. **UAT, only after Haroon approves (D2).** First a read-only check on UAT, with Basheer's yes, of who reports to whom, who would drop out of view, and whether anyone reports to a manager in another SBU; Basheer corrects any manager in the User Directory. Then the normal UAT move.

**Order with other work:** Training Videos also adds migrations, and UAT takes them in order. Whichever is built second takes the next number. If Training Videos is ready for UAT before Haroon replies, Basheer decides whether to wait or to take this change out first.

## 3. What could be affected

(a) Screens that request plans directly:
- Target & Coverage Planning: My Plans (own plans only), Needs Your Approval (goes by reporting line already), Team Plans in the Quarterly and Annual views.
- Insights Dashboard, Target vs Actuals: Quarter view, Year view, a person's own page.
- My Work: "My customers this quarter", on the Summary tab and in the list.
- The plan pop-up: same-customer warning; for the General Manager, the "nothing left to plan" check.
- Brand Target Tracking: Admin and General Manager only, who still read everything.

(b) Links that open those screens:
- Plan notifications in the bell, which open the plan's quarter. They go to the plan's owner or approver. If the person has since changed manager, the old approver can no longer read the plan: a click marks the notification read and opens nothing (D5).

(c) Other uses of the same data:
- Saving, approving or rejecting a plan, or changing a team target, refreshes Team Plans and Target vs Actuals. The save rules in the database already go by reporting line and don't change.
- The Audit Log reads plan names; only Admin and General Manager can open it, and they still read every plan.

Checks before and after: as Demo Manager and Fazal (Area Managers), Fahad and Demo Rep (Sales Staff), Basheer K (SBU Manager) and Haroon (General Manager), note who is listed and the totals on Team Plans (Quarterly and Annual) and Target vs Actuals (Quarter and Year). Also check approval of Fahad's plan by Fazal, the same-customer warning, and My Work for Demo Manager looking at Fahad.

## 4. Not in this plan (with reasons)

- **Opportunities, activities and other reports.** They go by area on purpose, and nobody has asked to change them.
- **The person list on My Work.** It also covers Opportunities and next actions, which stay area-based.
- **A manager's reports' own reports.** Totals go one level deep today (BR-PL-13, Backlog "Target figures with three levels").
- **A setting for exceptions.** Only if Haroon names someone (D2).

## 5. Business rules and records to update

- `docs/Business-Rules.md`: BR-PL-13, a "Who sees plans" line (D1, D3, D5, D6); BR-PL-12's Target vs Actuals bullet links to it.
- `docs/Business-Rule-Implementation-Matrix.md`: BR-PL-13 row.
- `docs/ADR.md`: a note where the area-based visibility rule is recorded, that plans no longer follow it.
- `docs/Target-Planning-Implementation-Plan.md`, "Role hierarchy": one line pointing here.
- `docs/UAT-User-Manual.md`, "See the team's plans" and the "SBU Target & Plans" line in the screen reference: "every plan in your scope" becomes the new rule, at the UAT move.
- `docs/Backlog.md`: check the entry "Area Manager misses a member's share outside the team" still reads correctly.

## 6. Technical addendum

- **Server:** `TargetVsActualRepository._apply_owner_scope` (`backend/app/domains/planning/repository.py:649`). For Area Manager: `or_(UserProfile.id == me, UserProfile.manager_id == me)`, with no check on the person's own SBU (D6): each query already filters by the SBU of the plan or Opportunity, and the roster query by the member's. Other roles unchanged. Check each caller for that filter while building. `TEAM_SCOPE_BUILDERS` (`organization/repository.py:38`) is not touched: Opportunities, activities, reports and the user picker share it. The roster, plan list, won, expected, undated and PO queries all pass through this one function. Correct the `list_plans` docstring, which describes the zone rule.
- **Migration (next free number after 0074):** recreate `target_plan_read`, `target_plan_account_read` and `target_plan_brand_split_read` without the `user_zone`/`zone_closure` branch. Kept: Admin/General Manager; SBU Manager by SBU; `sbu_id = cabio_app_sbu_id() AND user_id IN (SELECT id FROM user_profile WHERE manager_id = cabio_app_uid())`; self. Keep the SBU check wrapped around the reports clause (0045 and 0054 fixed a leak from exactly that). Downgrade restores the 0054/0055 text. Write, update and delete policies unchanged.
- **Why both must ship together:** `GET /planning/targets/team` (Annual view, `list_by_sbu_and_period`) has no owner filter and relies only on RLS. The Annual view lists only people on the quarterly roster, so the extra plans would not show on screen, but a direct request would still return them.
- **Not affected:** `cabio_app_plan_overlap()` is `SECURITY DEFINER`; `list_pending_approval_for_approver`, `has_direct_reports` and `direct_reports` use `manager_id`; `get_brand_rollups` is Admin/GM only.
- **My Work (D4):** `ReportingRepository.weekly_followup_planned_customers` joins `target_plan`, so RLS empties it for an Area Manager viewing someone else's report. Add `plan_hidden: bool` to `WeeklyFollowupResponse`: true when the viewer is an Area Manager, the person is not the viewer, and the person's `manager_id` is not the viewer. `MyWorkScreen.tsx` uses it in the Summary tile (a dash, not 0) and in the list (no count in the title). Regenerate `types/api.ts`.
- **Tests:** service and repository tests for each role's scope; `plan_hidden` true and false; screen test for both wordings and no 0 when hidden; a report moved to another SBU keeps earlier plans and Won in the manager's view (D6); a changed manager (D5). A database test on the pattern of `backend/tests/db/test_manager_note_visibility.py` (one transaction, always rolled back, Dev only): two Area Managers sharing an area, a report outside the manager's area, a Sales Staff colleague in the same area, a report in another SBU, SBU Manager, General Manager; for all three tables.
