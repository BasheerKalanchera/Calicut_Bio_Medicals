# My Work Redesign and Visit Compliance — Implementation Plan

**Status:** Approved 2026-12-17 (Basheer). Haroon agrees to the change (via
Basheer, 2026-12-17). Built 17 Dec (`02b2566`, `50242ba`,
`0e1e258`); reviewed up to `0e1e258`; on `main` since 17 Dec (`640ab2e`).
E2E passed 18 Dec, 41 of 41 (`a2d1dd6`; results in
`docs/My-Work-Redesign-Manual-E2E-Test-Plan.md`).
**On UAT 2026-12-20** (`676c2b0`, `docs/UAT-Promotion-2026-12-20-Plan.md`).
**Traceability rows:** 11.1 Weekly Follow-up Report
**Design / discussion:** Backlog (closed 17 Dec) "My Work as the rep's daily cockpit" and
"Visit compliance on My Customers"; changes decisions in
`docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md` (its D3, D30–D32,
D34, D38).

## Decisions

- D1. My Work has the tabs My Customers, My Opportunities and My Next Actions after Summary (D7). The last two each have a drop-down to choose the list — Basheer, 2026-12-10
- D2. My Opportunities choices: All, High Priority, 70%+, Closing date passed, Not visited in 30 days. Opens on All — Basheer, 2026-12-17
- D3. My Next Actions choices: All, Overdue, Due this week, Due later. Opens on All — Basheer, 2026-12-17
- D4. High Priority and 70%+ are two separate choices. High Priority also includes every Opportunity at 70% or more; this replaces the "70 %+ only" tick box — Basheer, 2026-12-17
- D5. Managers keep the existing "Showing" choice (Me, or one team member). No new team view, for visit compliance either — Basheer, 2026-12-17
- D6. Visit compliance goes into the My Customers tab, in this same build — Basheer, 2026-12-17
- D7. The Summary tab stays, first, and My Work still opens on it; it may be removed later if required — Basheer, 2026-12-17
- D8. The High Priority rule (BR-OP-15), its badge and the Pipeline order stay exactly as they are. My Work's High Priority list holds the same Opportunities as today's "High priority or 70 %+" list — Basheer, 2026-12-17
- D9. "All" in My Opportunities lists Active and On Hold ones, with an "On Hold" mark. The other four choices stay Active only, as now — Basheer, 2026-12-17
- D10. A customer is "behind plan" when more days have passed since the rep's last visit than the planned frequency allows: Weekly 7, Bi-weekly 14, Monthly 31, Quarterly 92. "As needed" is never behind. With no visit yet, days count from the first day of the quarter — Basheer, 2026-12-17
- D11. "Visit" for D10 means what the "Last visit" column already counts: visits, calls, meetings and emails — Basheer, 2026-12-17
- D12. A customer on two approved plans in one quarter uses the more frequent of the two — Basheer, 2026-12-17
- D13. Built before the training meetings, so the team is taught the new screen — Basheer, 2026-12-17
- D14. The Summary keeps its six boxes. The customers box also shows how many are behind plan, and "High priority or 70 %+" becomes "High Priority" (same Opportunities). A box opens its tab at that choice — Basheer, 2026-12-17
- D15. Each drop-down choice shows its count, e.g. "Overdue (4)" — Basheer, 2026-12-17
- D16. The full UAT move is on Sunday 20 Dec instead of Saturday 19 Dec. This redesign goes with it only if its code review and every E2E step have passed on Dev by the end of Friday 18 Dec (was the evening of Saturday 19 Dec; Basheer, 2026-12-18); otherwise its commits are taken back off `main` and the move goes without it (same rule as Brand Targets per Person) — Basheer, 2026-12-17
- D17. "All" in My Opportunities is sorted by highest chance first, then highest value, with the On Hold ones at the end — Basheer, 2026-12-17
- D18. The ₹ total on "All" includes the On Hold Opportunities — Basheer, 2026-12-17
- D19. The Summary customers box counts a next action due today as overdue, as the Overdue box does — Basheer, 2026-12-17

## Figures and sources

- 70%, 30 days, week ending Sunday, "Overdue" including today, six Summary boxes — today's My Work code, read 2026-12-17
- Five visit frequencies — `docs/Physical-Schema.sql`, `target_plan_account`
- 7, 14, 31, 92 days — D10; 31 and 92 are the longest month and the longest quarter
- "Overdue (4)" and the customer examples in section 1 — made-up examples
- 19 and 20 Dec — UAT move to be done by 20 Dec: Basheer, 2026-12-16; split in D16

## 1. In plain terms

**Summary.** Stays as the opening tab, with the same boxes. The customers box
also says how many customers are behind plan.

**My Customers.** Same list as today: the customers on the person's approved
plan for this quarter. Two additions: the planned visit frequency, and a
"Behind plan" mark when the last visit is older than that frequency allows.
Customers behind plan come first.
Example: a customer planned Weekly and last visited 10 days ago is behind
plan; one planned Monthly and last visited 10 days ago is not.

**My Opportunities.** One list with a drop-down. "All" is new: today a rep
cannot see all their Opportunities here. The "Not visited" choice keeps its
box for changing the number of days.

**My Next Actions.** One list with a drop-down. "All" and "Due later" are new:
today nothing due after Sunday shows here. Overdue ones come first.

Log Activity and Done work as they do now. A manager looking at a team member
still sees that person's lists view-only.

### On a phone

The four tabs stay in one row that slides sideways, as today. The drop-down
sits under them at full width, in place of today's small buttons, and stays
put while the list scrolls. Each customer, Opportunity or next action is a
block, as today; the customer block gains a "Planned visits" line and the
"Behind plan" mark.

## 2. Build order

Built by the Build session in its own copy of the code, merged once; Build &
Test then runs the E2E on Dev (Basheer, 2026-12-17). Nothing changes on Dev
until the merge.

1. Server: add the new lists and the planned frequency beside the existing
   ones, with tests.
2. Screen: tab names, drop-downs, the "Behind plan" mark and the Summary
   changes.
3. Code review and fixes, then merge and E2E on Dev.

The E2E test plan, written by Plan & Chore on 17 Dec ahead of the build:
`docs/My-Work-Redesign-Manual-E2E-Test-Plan.md`.

## 3. What could be affected

- (a) Direct: the My Work screen is the only screen that requests this data.
- (b) Links in: Insights' Overdue tab opens My Work on one person's "Overdue"
  next actions or "Closing date passed" Opportunities. Both must still open
  the right tab and choice, with "Back to Insights".
- (c) Reuse: Done and Log Activity open the shared forms and refresh these
  lists.

## 4. Not in this plan (with reasons)

- Team view of visit compliance: D5.
- Customers not on the approved plan: they have no planned frequency to
  compare with.
- Any change to the High Priority badge or rule: D8.
- Reminders or notifications for customers behind plan: not asked for.

## 5. Business rules and records to update

- Business Rules: new rule for "behind plan" (D10–D12); BR-OP-20
  "Where shown". Wording shown to Basheer before it goes in.
- Weekly Follow-up plan: mark the decisions this replaces.
- Brand Targets per Person plan and Deployment-Topology: the UAT move date (D16).
- UI Inventory, Traceability 11.1, User Manual, in-app help.
- Explainer videos that show My Work: 1, 2 and 3 (Explainer Videos plan D6, D20).
- Backlog: both entries closed 17 Dec, at the merge.

Done 17 Dec: Weekly Follow-up plan, UI Inventory. UAT date: moved on `main`
by Plan & Chore. Backlog
entries closed. Business Rules wording
waits for Basheer. User Manual and in-app help have no My Work section today.
Videos: not started.

## 6. Technical addendum

- Screen: `sales-os-app/src/screens/MyWorkScreen.tsx`; `OppListId`,
  `NextListId`, `SubTabs`, and `MyWorkRequest` in `src/types/reporting.ts`.
  Links come from `InsightsDashboardScreen.tsx:362, 369`. The screen has no
  test file; add one for the default choices and the two links in.
- Server: `ReportingService.weekly_followup`
  (`backend/app/domains/reporting/service.py:432`).
  - `weekly_followup_opportunities` already fetches every Active Opportunity
    the person owns, so "All" needs only returning; D9 adds ON_HOLD and a
    status field, and the other lists must then filter on ACTIVE.
  - `weekly_followup_next_actions` stops at the end of the week (`due_by`);
    drop that limit and split off "due later".
  - `weekly_followup_planned_customers` adds
    `target_plan_account.visit_frequency`; the service's fold by customer
    must keep the more frequent one (D12).
- No database change or migration.
- Tests: `backend/tests/domains/reporting/` (repository, router, service).
