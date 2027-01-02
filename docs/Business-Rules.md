# Cabio Sales OS - Business Rules Catalog (Phase 1)

**Version:** 2.0  
**Date:** June 20, 2026  
**Status:** Architecture Consistency Review Implemented  
**Previous Version:** 1.0 (Foundation Day 1 Draft — June 18, 2026)

---

# 1. Introduction
This document defines the core business logic, validation rules, and state-transition constraints for the Cabio Sales OS. These rules must be enforced by the FastAPI backend and reflected in the React frontend UI to ensure data integrity and process discipline.

**Keeping the matrix in step:** whenever a rule here is added, changed or
removed, update `docs/Business-Rule-Implementation-Matrix.md` (where in the
code each rule is enforced) in the same commit — never "later". A `commit-msg`
hook (`.githooks/commit-msg`) refuses a commit that changes this file without
the matrix; for an edit that changes no rule (e.g. a typo), add
`no matrix change` to the commit message.

---

# 2. Planning Domain Rules

### BR-PL-01: Quota Hierarchy
*   **Rule:** Target Plans must be defined at the User + SBU + Quarter level.
*   **Constraint:** A user cannot have two overlapping target plans for the same SBU in the same quarter.
*   **Planning Period Format:** Planning periods must use the `YYYY-Qn` format (e.g., `2026-Q1`). The fiscal year follows the Indian Fiscal Year (April–March): Q1 = April–June, Q2 = July–September, Q3 = October–December, Q4 = January–March.
*   **Pillar Alignment:** Target Planning.
*   **Reference:** ADR-019 (Planning Calendar Model).

### BR-PL-02: Coverage Plan Strategy (Replaces Beat Planning)
> **Replaced by Hospital-wise planning (2026-09)** — the coverage-plan tables were removed; hospitals, visit frequency and amounts now live on the target plan. See `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.

*   **Rule:** Coverage Plans focus on **Strategic Objectives** and **Target Revenue**, not visit frequency.
*   **Constraint:** The `planned_visit_count` field is strictly forbidden. 
*   **Constraint:** A Coverage Plan must map to at least one Account.
*   **Constraint:** Each account in a Coverage Plan must have a defined `strategic_objective` (text) and `target_revenue_lakhs` (numeric).

### BR-PL-03: Coverage Plan Traceability
> **Replaced by Hospital-wise planning (2026-09)** — coverage is now part of the target plan itself, so there is no separate plan to link. See `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.

* **Rule:** Every Coverage Plan must be associated with an approved Target Plan.
* **Constraint:** Coverage Plans cannot be created unless a Target Plan exists for the same User, SBU, and Planning Period.
* **Purpose:** Maintains the Target → Coverage → Opportunity → Revenue planning hierarchy.
* **Reference:** ADR-013 (Planning Hierarchy), ADR-019 (Planning Calendar Model).

### BR-PL-04: Opportunity Origination Classification
* **Rule:** Every Opportunity must be classified by Lead Source using the LeadSource master entity.
* **Constraint:** Coverage-originated Opportunities must have `lead_source_id` set to the `COVERAGE_PLAN` Lead Source value. A direct FK from Opportunity to Coverage Plan Entry is not implemented in Phase 1.
* **Purpose:** Maintains traceability between Coverage Planning and Pipeline Generation through the Lead Source classification model.
* **Reference:** ADR-020 (LeadSource Master Entity).

### BR-PL-05: A Revised Plan Should Not Fall Below Its Approved Target
* **Rule:** Once a target plan is approved, that total is the goal. When the
  salesperson revises the plan (for example, adding hospitals to a plan first
  made in the brand-wise screen), their hospital amounts are expected to reach
  it by planning **more hospitals**, not by lowering the target. Going above it
  is fine.
* **Enforcement (warn, manager decides):** while the revised hospital total is
  below the last approved total, the plan dialog shows how far short it is.
  Submitting is still allowed. The approver sees the last approved total next
  to the new one, and rejects the revision if the drop isn't justified. A
  genuine reduction (e.g. a hospital closed) is possible only with the
  manager's approval.
* **Not enforced by software:** inflating one hospital's amount to make the sum
  fit — the approver checks this in the expanded hospital rows.
* **A rejected revision** counts ₹0 until it is sent again (BR-PL-08).
* **Origin:** Basheer, 2026-09-29 (option A "warn" chosen over B "block
  Submit"). Build: `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`,
  step 3d.

### BR-PL-06: A Hospital Planned at ₹0 Gets a Warning by Its Rating
* **Rule:** A hospital may be on a plan at ₹0 (visits only), but a rated
  hospital at ₹0 is flagged so the salesperson looks again.
* **Enforcement (warn only):** by the hospital's Business Potential —
  **High** → red warning; **Medium** or **Low** → yellow warning; **Not
  rated** → no warning. None of them block Save draft or Submit. The plan's
  total must still be above ₹0 on Submit.
* **Origin:** Basheer, 2026-09-29 (before this, only High at ₹0 warned, in
  yellow). Build: `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.

### BR-PL-07: A Target Is Built From Hospitals
* **Rule:** a quarterly target plan lists the hospitals the salesperson will
  cover. Each hospital has a visit frequency (fixed list: Weekly, Bi-weekly,
  Monthly, Quarterly, As needed), an expected amount (₹0 or more) and
  an optional objective. The plan's target is the **sum of the hospital
  amounts**, plus the "My team" amount on a manager's plan — the total is
  never typed in separately. The brand split (Brand-Level Target Planning) is
  made on top of that total.
* **"My team" amount (managers):** one amount for what the manager promises
  their team will bring, typed beside the hospital list. It is offered only
  to someone with people reporting to them in that SBU, never to Admin or
  General Manager. The plan still needs at least one hospital. *(Target Plan
  Fixes D2–D3, Basheer, 2026-12-12.)* Where the SBU has no active brands, it
  is typed as one amount, and on a new plan starts at the total of the
  targets the manager has given their reps for that quarter *(D15, Basheer,
  2026-12-15)*.
* **Brands (Brand Targets per Person D12–D14, D16, D23, D24, D38, Basheer,
  2026-12-15/16):** where the SBU has active brands, a manager's plan has two
  brand splits. **Own Plan** covers the hospital amounts; **My Team** is
  filled brand by brand, and the "My team" amount is worked out from it, not
  typed. Everyone else has one split.
  * A new plan opens with the brands filled in from the targets, all
    changeable: a rep's own brand targets; for a manager, **Own Plan** from
    their targets less what they passed on, and **My Team** from the targets
    given to their reps; for the General Manager, the SBU's brand targets
    less what was passed on, with no **My Team**. Admin gets nothing filled
    in.
  * Each brand shows its target beside the planned figure. Below target is
    warned about, never blocked. If a target changes later, the plan keeps
    its figures and shows the new target.
  * On **Submit**, the **My Team** brand figures must add up to "My team",
    and the rest of the brands to the hospital total.
  * A plan sent before this change, when revised, opens **My Team** from the
    reps' targets and **Own Plan** with the saved brand figure less that,
    never below ₹0.
* **Constraints:** at least one hospital; each hospital at most once per
  plan; only hospitals in the salesperson's own area (their zones), except
  Admin, General Manager and SBU Manager, who may plan any hospital. A plan
  is only for the salesperson's own SBU; Admin and General Manager may
  plan in any SBU (Basheer, 2026-09-30). Amounts have at most 2 decimals.
* **Drafts:** a plan may be saved as a draft and finished later. A draft is
  visible only to its owner and never reaches the approver. On **Submit**
  the total must be above ₹0 and the brand split must add up to it exactly;
  a draft may be unfinished on both.
* **Origin:** signed requirement 6.1 (Basic Beat Planning) and the
  2026-09-24 demo; Design C chosen 2026-09-25, choices 2026-09-27/28
  (Basheer). Replaces BR-PL-02/03. Build:
  `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.

### BR-PL-08: A Revised Plan Needs a Reason and a Fresh Approval
* **Rule:** once a plan has been submitted, it can't go back to draft, and
  every revision needs a short note saying why it changed. Any revision —
  hospitals, amounts or brand split, even with the same total — sends the
  plan back to the approver for a fresh decision. The approver sees the
  latest note (and, under BR-PL-05, the last approved total).
* **A rejected plan counts ₹0** on every screen until it is sent again. If an
  earlier version was approved, its total shows as text only ("Rejected — last
  approved ₹160 L", made-up figure); it isn't counted and no old brand split
  is kept. *(Target Plan Fixes D10, Basheer, 2026-12-12. On `main`
  and Dev since 15 Dec 2026.)*
* **A rejected plan counts as not submitted** (the "N of M haven't
  submitted" line), including a rejected revision, until it is sent again.
  *(Basheer, 2026-12-14)*
* **The approver decides only on the latest version, and only while it's
  waiting for approval.** If the salesperson saved a change after the
  approver opened the plan, or someone already decided it, Approve/Reject
  is refused and the screen reloads it. The message is "The rep changed
  this plan while you were reviewing it. Please check the latest version
  below and review again." or, if already decided, "This plan is no longer
  waiting for approval — it has already been decided. Please check the
  latest version below." (wording Basheer, 2026-10-01). No "being edited"
  lock.
* **Origin:** Hospital-wise planning decisions, 2026-09-27; "any change
  resets approval" confirmed 2026-09-23; latest-version check from the
  `/code-review` fix list, Basheer 2026-09-30. Build: same plan.

### BR-PL-09: Same-SBU Hospital Overlap Warning
* **Rule:** when a salesperson plans a hospital that a colleague in the same
  SBU has also planned for the same quarter (in a submitted plan, not a
  draft), the plan dialog names the colleague. **Warning only** — both may
  keep the hospital. Colleagues in a different SBU don't trigger it. The
  check only covers hospitals the salesperson may plan (BR-PL-07's own
  area), so it can't reveal who covers hospitals elsewhere.
* **Origin:** Hospital-wise planning decisions, 2026-09-27; own-area limit
  Basheer 2026-09-30. Build: same plan.

### BR-PL-10: A Brand's Yearly Target Is Stretched and Spread by Season
* **Rule:** only Admin and General Manager see or set brand targets. Each
  brand has a month its year starts in — January, April, July or October
  only, so each brand quarter is exactly one Cabio quarter. The GM enters
  the brand's own yearly figure (₹ Lakhs, 0 or more) when the brand sends
  it, and a stretch percentage; the stretched target is the brand's figure
  plus the stretch. It is spread over the brand's four quarters by the
  SBU's **seasonal pattern** for the calendar year the brand's year starts
  in (four shares tied to the months Jan–Mar, Apr–Jun, Jul–Sep, Oct–Dec,
  adding up to 100 %), or by the brand's own pattern if the GM gives it one.
* **Saved quarters:** the four quarters are saved as the brand's quarterly
  targets. Only quarters from Oct–Dec 2026 on are saved, and a later change
  (figure, stretch or pattern) re-saves only the quarter in progress and
  later ones — quarters already ended keep their targets. Changing an SBU's
  pattern re-saves every brand that follows it; a brand with its own
  pattern is left alone.
* **Constraints:** the year-start month can't change once the brand has a
  yearly figure. A yearly figure can't be saved while neither the brand nor
  its SBU has a seasonal pattern for that year. A brand made inactive still
  counts in its SBU's target for any quarter it has a saved figure.
* **Origin:** Annual Target Planning D23–D25, D40–D43, D46, D46a, D50, D51,
  D59, D60, D63 (Basheer, 2026-10-17 to 2026-10-21). Build:
  `docs/Annual-Target-Planning-Implementation-Plan.md`.

### BR-PL-11: The SBU's Quarterly Target Is Its Brands' Total
* **Rule:** an SBU's target for a quarter is the total of its brands'
  quarterly targets (BR-PL-10), for every quarter. It can't be typed in.
  Target vs Actuals measures the SBU and Company rows against it.
* **Who sees it:** Admin, General Manager and that SBU's SBU Manager only.
  Area Managers and reps don't see it (they see their own target,
  BR-PL-12).
* **Origin:** Annual Target Planning D26, D34, D47, D53, D55 (Basheer,
  2026-10-17 to 2026-10-20). Replaces the GM's typed SBU target (Plan vs
  Actuals Tracking, 2026-10). Build: same plan.

### BR-PL-12: Each Person's Quarterly Target Is Set by Their Manager
* **Rule:** each person in an SBU may have one target per quarter, set by
  the person they report to (the same reporting line plan approvals use),
  or by Admin or General Manager. No one sets their own. A target is
  separate from the person's plan: the plan is how they mean to reach it.
* **Who sees it:** the person, anyone above them in the reporting line,
  Admin and General Manager.
* **Team targets (shown, never blocked):** a manager divides their own
  quarterly target among the people who report to them, one figure per person;
  while the figures don't add up to the manager's target, a neutral line, not
  a warning, says so: "You've passed on ₹140 L of your ₹160 L target. The
  other ₹20 L isn't passed on yet: include it in your target plan." (or that
  they've passed on more than it; made-up figures). Saving is still allowed,
  and the app doesn't check that their plan includes the rest. Admin and
  General Manager divide the SBU target (BR-PL-11) among the people at the top
  of the SBU (today the Area Managers), against the SBU target. The General
  Manager sells too, so gets the same line as other managers; Admin doesn't,
  so Admin's line ends at "isn't passed on yet." *(Target Plan Fixes D1,
  Basheer, 2026-12-11 and 13; on `main` and Dev since 15 Dec.)*
* **Target vs Actuals:** an Area Manager's "Your team" row is measured
  against the Area Manager's own target; each rep's target shows beside
  their plan. In a manager's own row, Plan is their committed figure
  (BR-PL-13), Won is the whole team's (reps' and own) with their own beside it
  as "own ₹X L", and the % is team Won ÷ plan.
* **Target vs Actuals, "By brand" (Quarter view):** a person's table shows
  Target, Planned and Won for each brand, and a brand with only a target still
  gets a row. A target with no brand split shows as one line, "Not split by
  brand". On the General Manager's page the column is "SBU target" (the SBU's
  brand targets), and only Admin and the General Manager see it, because only
  they can read brand targets. *(Brand Targets per Person D19, D34; Basheer,
  2026-12-16. On `main` since 17 Dec 2026 (`0b5da3f`).)*
* **Target vs Actuals, Year view:** it shows only Target so far, Won
  (paid) so far, PO received so far and Won % of target, for the Company, SBU or "Your team"
  row and each person, counted from the first quarter whose targets count
  (Annual Target Planning D66, D81). A year that hasn't started shows one
  line saying when it does. A person's Won % is their Won ÷ their target
  so far. In the Quarter view a person's % is their Won ÷ their plan
  (labelled "of plan"); the Company, SBU and team rows use Won ÷ target
  Likely finish is not shown anywhere on Target vs Actuals.
  (Target vs Actuals Redesign D2, D3, D6; Basheer, 2026-10-29. Simpler
  table D2–D7, D10; Basheer, 2026-10-31. On UAT since
  10 Nov 2026.)
* **Origin:** Annual Target Planning D30, D33, D35, D45, D49, D57, D61, D62
  (Basheer, 2026-10-19 to 2026-10-21). Build: same plan.

### BR-PL-13: A Manager's Figure Is What Counts
* **Rule:** a manager commits one figure for the whole team: own hospitals
  plus "My team" (BR-PL-07). Team committed on Brand Target Tracking and the
  plan totals on Team Plans and Target vs Actuals count only the plans of
  people who report to the General Manager or Admin, or to no one, plus the
  General Manager's own. A rep's plan under a manager stays visible but isn't
  added. The same for every quarter.
* **"Won (paid)" on Brand Target Tracking:** everyone's Won for that brand in
  that quarter, reps included; a shared Opportunity counts once, at full value
  (BR-FIN-09). Quarters before Oct–Dec 2026 show a dash. Gap stays target less
  team committed. *(Brand Targets per Person D20, D33; Basheer, 2026-12-16.
  On `main` since 17 Dec 2026 (`0b5da3f`).)*
* **Manager with no figure** (no plan, a draft, or rejected): their reps'
  plans still don't count. Team Plans shows "Figure: not sent yet" in the
  manager's row with the reps' plans and their status listed under it, and
  the SBU total notes "1 manager hasn't sent a figure yet".
* **Reps check (shown, never blocked):** one total-only line on Team Plans,
  "Your reps' plans add up to ₹100 L, ₹40 L below your team figure of ₹140 L"
  (made-up figures), counting reps' plans waiting for approval or approved.
  The manager's approver sees it too. Below it, one line for each brand where
  the reps' plans differ from the manager's **My Team** figure for that
  brand, also never blocking; a plan sent before "My Team" was split by brand
  shows none. *(Brand Targets per Person D17, Basheer, 2026-12-15.)*
* **People who have left or moved:** the Won of a rep since deactivated, or
  moved to another SBU while still reporting to the manager, stays in the
  manager's row. A deactivated manager's sent plan still counts, and their
  reps' plans don't until they get a new manager.
* **General Manager with nothing left to plan:** the General Manager is
  expected to plan only the part of the SBU target he has not passed on (the
  SBU target less his managers' targets). When that is ₹0, he is left out of
  "N of M haven't submitted", My Plans (Quarter and Annual view) and his row
  on Team Plans say "Nothing to plan — full target passed on" with no Plan
  button, and the server refuses a new plan from him for that quarter. A plan
  he already has shows as normal. If it is a draft or a rejected plan, its
  pop-up warns "You have passed the whole target on. Submitting this plan
  takes the total above the SBU target; the approver can reject it." and he
  decides whether to send it; he is not blocked. Area Managers keep planning
  as before, because every Area Manager sells. Capping his plan at the part
  not passed on is not built (`docs/Backlog.md` "Cap the General Manager's
  plan at the part of the target not passed on").
* **Limit:** the roll-up is one level deep (`docs/Backlog.md` "Target figures
  with three levels").
* **Origin:** Basheer and Haroon, 2026-11-06/07; Target Plan Fixes D5–D7, D9,
  D13, D14, D16 (Basheer, 2026-12-11 to 15). Build:
  `docs/Target-Plan-Fixes-Implementation-Plan.md`. On `main` and Dev since
  15 Dec; D16 built in `98450de`.

---

# 3. Opportunity Management & Stage Gates

### BR-OP-00: Opportunity Creation Flexibility
* **Rule:** Opportunities may be created at any valid pipeline stage.
* **Constraint:** When an Opportunity is created at an advanced stage, all mandatory data required for that stage and preceding stages must be present.
* **Example:** An Opportunity created directly in Negotiation must already satisfy Lead, Qualified, and Demo stage requirements.

### BR-OP-01: Stage Transition Exit Criteria

Opportunities must satisfy specific "Gate" requirements before progressing to the next stage.

| Transition | Mandatory Requirements |
| :--- | :--- |
| **Lead → Qualified** | 1. Product identified.<br>2. Budget Range defined.<br>3. Lead Source defined using values from the LeadSource master entity (see Appendix A). |
| **Qualified → Demo** | 1. Demo Date defined (single date or date range) — not required when `lead_source` = REPEAT_ORDER (BR-OP-13). |
| **Demo → Clinical Evaluation** | 1. Demo Outcome recorded.<br>2. Clinical contact identified (doctor or biomedical engineer).<br>3. Clinical evaluation start date defined. |
| **Clinical Evaluation → Negotiation** | 1. Clinical Evaluation Outcome recorded.<br>2. Expected Closure Date defined — not required when `lead_source` = REPEAT_ORDER (BR-OP-13). |
| **Negotiation → Order** | 1. Order Value confirmed.<br>2. Product Details defined.<br>3. Shared Ownership Validation completed (if applicable).<br>4. Handover Information completed. |
| **Order → Delivery & Installation** | 1. Purchase Order Number entered.<br>2. PO Date entered — the date the PO was received; never later than today (IST), checked on every save that sends it (2026-10-06). Once the Opportunity is at Delivery or later, or Won, a PO Date it has can be corrected but not removed; older records that never had one save as before (2026-10-06).<br>3. Delivery Date scheduled.<br>4. Installation Site confirmed. |
| **Delivery & Installation → Payment Pending** | No extra requirement — moving here states delivery and installation are done. Won is reachable only from this stage (BR-OP-17). |

### BR-OP-02: "On-Hold" Status Discipline (ADR-005)
* **Rule:** Moving an opportunity to the "On-Hold" status is a guarded transition.
* **Mandatory Fields:** `hold_reason_id` (Master Data) and `reactivation_date` (Date).
* **Validation:** `reactivation_date` must be in the future.
* **Next action (agreed 2026-10-12; built in the next-action rules feature, 2026-10-16, due date filled in from 2026-10-17):** putting an Opportunity On Hold also needs a next action, its due date filled in with the `reactivation_date`; the rep may move it earlier, not later (Basheer, `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md` question 8; see BR-ACT-05).
* **Logic:** When `current_date >= reactivation_date`, the system must flag the opportunity as "Reactivation Overdue" in all insights views.
* **Audit Requirement:** Changes to `hold_reason_id` or `reactivation_date` must be recorded in audit history.

### BR-OP-03: Lost Status Validation
* **Rule:** Moving an Opportunity to the Lost status is a guarded transition.
* **Mandatory Fields:** `loss_reason_id` (Master Data).
* **Conditional Fields:** `competitor_name` (Free Text) is required **only** when the selected loss reason represents a competitor win. `competitor_product_name` (Free Text — the competitor's product the customer chose) is optional, and belongs to the same loss reason.
* **Other loss reasons:** saving with any other reason clears both `competitor_name` and `competitor_product_name` (Basheer, 2026-11-26; replaces "optional for all other loss reasons").
* **Optional Fields:** `loss_notes`
* **Validation:** Lost opportunities must retain historical stage, value, and contributor information for reporting purposes.
* **Reference:** ACR — CBR-04.

### BR-OP-04: Opportunity Project Association
* **Rule:** Opportunities may exist with or without a Project.
* **Constraint:** `project_id` is optional (nullable) on the Opportunity entity.
* **Rationale:** Not all Opportunities arise from a formal project or tender. Direct account requirements, referrals, and opportunistic deals may not be associated with a Project.
* **Reference:** ADR-014 (Account → Project → Opportunity Relationship Model).

### BR-OP-05: Status Transition Rules
* **Rule:** Status is independent of Stage. An Opportunity can transition to Lost or On-Hold from any stage; Won only from Payment Pending (BR-OP-17, 2026-10-03).
* **Won Requirements:** `PO Number`, `PO Date` and `Product Details` must be confirmed. PO Date is checked here too because older Opportunities reached Payment Pending before the Delivery gate asked for it (Basheer, 2026-10-06); those older records aren't otherwise forced to add one — Target vs Actuals lists how many past Order have no PO Date instead. **Since 2026-10-03, Won is reachable only from the Payment Pending stage, with full payment confirmed — see BR-OP-17.** Lost and On Hold remain reachable from any stage.
* **Lost Requirements:** See BR-OP-03.
* **On-Hold Requirements:** See BR-OP-02.

### BR-OP-06: Stuck in Stage (Stalled) — switched off
* **Status:** switched off (Basheer, 2026-10-11) so reps who are still getting used to entering data aren't flooded with warnings. Before it is switched on it needs a record of when each stage move happened, the checks against getting round it, and a scheduled job that sets and clears Stalled — listed in `docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md` section 4. Reworded 2026-10-14 (Basheer) from "no activity for longer than the stage's threshold"; "nobody has visited" is now BR-OP-20.
* **Rule:** An Active Opportunity automatically becomes "Stalled" when it stays in one stage longer than that stage's limit. The clock starts when the Opportunity *first* entered that stage. Limits are set per stage, and are configurable per SBU (Admin/GM editable) rather than one global number — confirmed by Haroon, 2026-09-14, seeded identically for Imaging and Critical Care today (either SBU's thresholds can be changed independently later without a code change):

  | Stage | Threshold |
  | :--- | :--- |
  | Lead | 14 days (2 weeks) |
  | Qualified | 7 days (1 week) |
  | Demo | 7 days (1 week) |
  | Negotiation | 5 days |
  | Order | 2 days |
  | Delivery & Installation | 30 days (1 month) |
  | Payment Pending (BR-OP-17, added 2026-10-03) | Not yet decided — suggested 30 or 45 days; Haroon to choose (Backlog) |

  Clinical Evaluation has no threshold yet — that stage's own gate is still deferred (see the note in `backend/app/domains/opportunity/validators.py`).
* **Exit Rule:** The Stalled status reverts to Active when the Opportunity moves to a stage it has not been in before, or it is marked Won or Lost. Logging an activity does not clear it.
* **Notifications:** The salesperson and their immediate manager (`user_profile.manager_id`, one hop up the reporting line — same pattern as BR-OP-14's gate-override approver) receive notifications when an opportunity becomes Stalled.
* **Forecasting:** Stalled opportunities are excluded from committed pipeline forecasts.
* **Implementation Note:** This rule is expected to be executed by a scheduled background process (OpportunityMonitoringJob / OpportunityLifecycleJob) rather than a user-initiated API operation — no scheduler exists in the codebase yet; this is the first one needed.

### BR-OP-07: Forecasting & Pipeline Inclusion
* **Won:** Included as closed-won revenue.
* **Active:** Included in active pipeline and forecast calculations based on weighted probability.
* **On-Hold:** Excluded from committed pipeline/forecasts.
* **Stalled:** Excluded from committed pipeline/forecasts.
* **Lost:** Excluded entirely.
* **Active deal with no products entered yet:** still counts in the Pipeline Report and Insights Dashboard — 1 deal, ₹0 value — in the headline deal count and the Stage/Rep/SBU/Zone breakdowns. The Product and Brand breakdowns show such deals in their own "No products yet" row, which drills to them. *(Basheer, 2026-09-27)*
* **Zone breakdowns roll up the zone tree:** in the Pipeline Report, Sales Report and Insights Dashboard, a zone's count and value include every zone beneath it; the Zone view is shown as the full tree from the top (Kerala, Karnataka) down. Deals at hospitals tagged directly to a zone that also has sub-zones with deals appear in a "`<zone>` (not in a sub-zone)" row, so each level adds up to its parent. *(Basheer, 2026-09-27)*

### BR-OP-08: Win Probability Rules
* Opportunity.win_probability defaults to OpportunityStage.default_win_probability when an Opportunity is created.
* Salespeople may manually override win_probability.
* Valid range is 0–100.
* Once manually overridden, subsequent Stage changes must NOT automatically overwrite the user-defined probability.
* The manually overridden value remains in effect until the user explicitly changes it again.
* Stage default probabilities remain available as guidance values and approved reporting reference data.
* **Decided 2026-10-09 (Basheer):** the rule stands; the code is fixed to match. A value equal to the outgoing stage's default counts as "not overridden" and follows the new stage's default; any other value is kept. A high value is held in check by BR-OP-19. Plan: `docs/Win-Probability-Rule-and-One-Create-Form-Implementation-Plan.md`.

### BR-OP-09: Terminal Status Governance
* WON and LOST are terminal Opportunity statuses.
* Opportunities in WON or LOST status cannot be reopened.
* Opportunities in WON or LOST status cannot participate in normal Stage or Status transitions.
* Historical WON and LOST records remain immutable for:
  * Forecasting
  * Pipeline analytics
  * Conversion reporting
  * Pipeline leakage analysis
* If a previously LOST opportunity becomes active again, a new Opportunity must be created.
* Any administrative modification of a WON or LOST Opportunity must be captured in audit history.
* **Products on a WON or LOST Opportunity** can be changed only by the General Manager or Admin, and each change needs a short reason (who asked for it, and why), typed in the "Why this change?" pop-up and kept as a Note on the Opportunity's Activity tab that also lists the changes. The Note is never refused because of the changer's own open next action and neither closes nor creates one; a Save that changes nothing needs no reason. Products on open Opportunities need no reason (Basheer, 2026-11-25). Every other role is refused (Basheer, 2026-11-24, option C; `docs/Margin-Report-Implementation-Plan.md` D13, D13a–D13e). Enforced on Dev (Margin Report build, E2E done 2026-11-27); not yet on UAT.

### BR-OP-10: Default Opportunity Status
* All newly created Opportunities must default to ACTIVE status.
* Exceptions are permitted only for approved data migration or administrative import processes.
* User-facing Opportunity creation workflows must not allow direct creation of Opportunities in WON, LOST, STALLED, or ON_HOLD status.

### BR-OP-11: Opportunity Item Product SBU Eligibility (2026-08-01)
* **Rule:** A Product may only be added as an Opportunity Item if its own `sbu_id` matches the Opportunity's `sbu_id`. Enforced at the API layer (`OpportunityService._validate_item_sbus`, checked on `create_opportunity`, `add_item`, and `replace_items`) — any submission referencing a product outside the Opportunity's SBU is rejected with a `BusinessRuleViolation`.
* **No grandfathering:** Unlike BR-FIN-06's split-participant check, this validates every item on every save (not just newly-added ones) — there is no legacy cross-SBU item data this needs to tolerate.
* **Reference:** Companion to "Product Catalog Rules" below — catalog *visibility* is company-wide, but adding a product to an Opportunity remains SBU-scoped.

### BR-OP-12: Opportunity Creation SBU Override — Admin/General Manager Only (2026-08-04)
* **Rule:** Every Opportunity is created in the caller's own `sbu_id` by default — **except Admin and General Manager, who have no meaningful "own" SBU** (their `user_profile.sbu_id` is a placeholder required only by a `NOT NULL` column, not a real assignment) **and must always explicitly specify `sbu_id` on `OpportunityCreate`**, even if the value they choose happens to match their profile's placeholder. Every other role has no way to override this — the field is ignored (forced to their own `sbu_id`) even if present in the request.
* **Constraint:** Enforced at the API layer (`OpportunityService.create_opportunity`) — a non-Admin/GM caller attempting an override is rejected with an `AuthorizationError`; an Admin/GM caller who omits `sbu_id` is rejected with a `BusinessRuleViolation` (never silently defaulted to their placeholder); an override/choice referencing a nonexistent SBU is rejected with a `NotFoundError`.
* **Why:** Closes a gap between the RLS design and the application layer — `opportunity_tier_visibility` (ADR-009) already grants Admin/General Manager unrestricted read *and write* access across both SBUs at the database level, but the API never gave them a way to target a different SBU on create; every caller was silently forced into their own `sbu_id` regardless of role. Surfaced 2026-08-04 when a General Manager (whose own profile is scoped to one SBU) was unable to create an Opportunity in the other SBU during UAT.
* **Interaction with BR-OP-11:** the overridden `sbu_id` — not the caller's own — is what Opportunity Items are validated against.
* **Immutable after creation:** `sbu_id` is not on `OpportunityUpdate` — there is no way, for any role, to change an Opportunity's SBU once created. Confirmed with Basheer (2026-08-04): no business requirement for this, not an oversight.
* **Reference:** Same "same-SBU-or-reject" pattern family as BR-ORG-01, BR-FIN-06, BR-OP-11 — this is the Admin/GM override case, not a new pattern.

### BR-OP-13: REPEAT_ORDER Fast-Track (2026-08-05)
* **Rule:** An Opportunity where the customer is buying the exact same equipment they already have from Cabio — price pre-negotiated off a prior Purchase Order, no fresh demo or negotiation — is tagged with the `REPEAT_ORDER` `LeadSource` value. This is distinct from the existing `Existing Customer` value, which only describes how the lead reached Cabio (an existing relationship), not whether this specific deal is a repeat order.
* **Effect:** When `lead_source` = `REPEAT_ORDER`, the Qualified → Demo (Demo Date) and Clinical Evaluation → Negotiation (Expected Closure Date) gates in BR-OP-01 are not enforced — those pipeline stages genuinely don't occur for this deal type.
* **Unaffected:** The Negotiation → Order gate (Order Value, Product Details) and the Order → Delivery gate (PO Number) are enforced exactly as for any other Opportunity — a REPEAT_ORDER Opportunity still requires confirmed price and product details, sourced from the prior order rather than a fresh negotiation. BR-OP-17 (Won only from Payment Pending, after full payment) also applies unchanged.
* **Scope:** A single flag — no sub-classification of repeat order types. Any role may set it; there is no manager-approval or override path for this exception (considered and deliberately not built — the volume this rule addresses, ~40% of the pipeline, was judged too high for a per-deal approval workflow).
* **Enforcement:** `validate_stage_transition` (`app/domains/opportunity/validators.py`) — gated on the selected lead source's `name` equalling `REPEAT_ORDER`, looked up via `OpportunityRepository.get_lead_source`.
* **Reference:** ADR-015 (Opportunity Creation at Any Sales Stage); `docs/Discussion-FastTrack-Opportunity-Creation.md` for the full options analysis and decision record.

### BR-OP-14: Manager-Attested Gate Override (2026-08-25)
* **Rule:** A rep may skip the Qualified → Demo (Demo Date) and Clinical Evaluation → Negotiation (Expected Closure Date) gates in BR-OP-01 for a deal-specific reason (e.g. the customer declines a demo), distinct from BR-OP-13's REPEAT_ORDER exception (which is lead-source-driven, not a judgment call). Setting `gate_override_approver_id` requires naming either the opportunity owner's own immediate manager — validated against `user_profile.manager_id` — who must hold the Area Manager role, or (as an escalation path for when that manager is unavailable, e.g. on leave) any user holding the General Manager role, with no reporting-line check for that path. Plus a `gate_override_reason_id` (master data) and optional `gate_override_note`.
* **Effect:** Identical to BR-OP-13's — Negotiation → Order and Order → Delivery gates are unaffected; Order Value, Product Details, and PO Number remain mandatory. BR-OP-17 (payment confirmation before Won) is not waived either.
* **Approver:** The rep sets the override themselves (an attestation, not a blocking approval workflow) but must name a real approving manager at the same time, creating an auditable record without a wait-for-approval step.
* **Approver awareness notification (2026-08-27):** the named approver receives a non-urgent, in-app notification (`GATE_OVERRIDE_NAMED`) the moment `gate_override_approver_id` is newly set — bell-icon only, never the interrupting urgent dialog. This is awareness, not an approval gate: the deal is already fast-tracked when the notification fires, nothing waits on the manager acting on it.
* **Audit:** `gate_override_set_at`/`gate_override_set_by` capture who actually set it and when, distinct from `gate_override_approver_id` (who approved it). Re-stamped (and the notification re-fires) only when `gate_override_approver_id` actually changes value on an update — an edit that resends the same already-set approver (the frontend always includes the field once the checkbox is checked) must leave both untouched.
* **Overuse safeguard:** None at launch — monitor via reporting (`gate_override_approver_id`/`gate_override_reason_id` are independently queryable), revisit only if usage patterns suggest misuse.
* **Enforcement:** `validate_stage_transition` (`app/domains/opportunity/validators.py`).
* **Reference:** `docs/Discussion-FastTrack-Gate-Override-2026-08.md`, `docs/Manager-Attested-Gate-Override-Implementation-Plan.md`.

### BR-OP-15: High Priority Deal Flag (2026-09-14)
* **Rule:** An Opportunity is treated as High Priority in one of two ways:
  1. **Automatic:** any Opportunity past the Demo stage — Clinical Evaluation, Negotiation, Order, Delivery & Installation, or Payment Pending (`opportunity_stage.display_order > 30`) — is automatically High Priority. Computed at query time from the current stage; no stored field, nothing to keep in sync.
  2. **Manual:** an Opportunity still in Lead, Qualified, or Demo stage (`display_order` 10/20/30) does not qualify automatically, but can be marked High Priority by hand via a flag a person sets explicitly.
* **Rationale:** Confirmed by Haroon, 2026-09-14, replacing an earlier proposed value/closure-date threshold rule (₹30L Imaging / ₹15L Critical Care, within 14 days of Expected Closure Date) that was never approved — see `docs/Backlog.md`'s "Auto-computed High Priority deal flag" entry for that superseded derivation. A deal advancing past Demo already represents real, demonstrated commitment regardless of its size or exact closing date, which is a simpler and more defensible signal than a tunable Lakhs/day threshold.
* **Downstream use:** feeds the Insights Dashboard's missing "High-Priority Deals" tile, the Kanban board's priority sort (alongside its existing probability ordering), and the Weekly Follow-up Report (My Work, built 28 Oct).
* **Enforcement:** `opportunity.high_priority_manual` (migration `0042`) holds the manual half; `PipelineOpportunity.is_high_priority` (`backend/app/domains/opportunity/schemas.py`) computes the effective flag as `stage.display_order > 30 OR high_priority_manual`, served on both `GET /opportunities/pipeline` and `GET /opportunities/{id}`. The badge and checkbox UI (`b000a09`) and the Kanban/List priority sort (`90a752a`) shipped 2026-09-15.

### BR-OP-16: Closing Date Passed (2026-09-29)
* **Rule:** An Active opportunity whose Expected Closure Date is before today (India time) is flagged "Closing date passed".
* **Effect:** Flag only — it never blocks saving, stage moves or closing. The owner either closes the Opportunity (Won/Lost) or enters a realistic new date; managers use the flag to raise it with the owner.
* **Where shown:** the Overdue tab of the Insights Dashboard (managers only), which shows beside each person's overdue next actions how many of their Active Opportunities are past their closing date and their ₹ value, each count opening My Work at that person's list (Target vs Actuals Redesign D5, D11 — it replaced the red mark and late list that Target vs Actuals showed until then); and the "Closing date passed" section of My Work, which lists it only for the Opportunity's owner, since only the owner can change the date or close it (Basheer, 2026-10-21; `docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md` D16).
* **Forecast effect:** in Target vs Actuals, a flagged Opportunity counts in the current quarter's Expected (which feeds Likely finish, worked out by the server but not shown), not in the past quarter its date points to.
* **Rationale:** Basheer, 2026-09-29, after comparing Salesforce, Dynamics and Zoho: none blocks on a past closing date; common practice is to flag it and have the manager follow up. Salesforce's default of quietly dropping such Opportunities from forward-looking reports is what this avoids.
* **Enforcement:** built — the Overdue tab and My Work, owner only; see `docs/Business-Rule-Implementation-Matrix.md`. The Target vs Actuals late list it first had (`docs/Plan-vs-Actuals-Tracking-Implementation-Plan.md`) was removed in the Target vs Actuals Redesign.

### BR-OP-17: Payment Confirmation Before Won (2026-10-03)
* **Rule:** "Won cannot be set if full payment is not collected." An Opportunity can be marked Won only (a) once it has already been **saved** at the last stage, **Payment Pending** (name confirmed by Haroon and Latheef Bhai — Basheer, 2026-10-16; `opportunity_stage.display_order` 80, after Delivery & Installation) — reaching Payment Pending and marking Won are always two separate saves (Basheer, 2026-10-03) — and (b) with "full payment received" confirmed in the save that marks it Won. Full payment only — a partial or advance payment does not qualify.
* **Effect:** every Opportunity passes through Order and Delivery & Installation before Won, so delivery and installation are tracked in the app. Moving from Delivery & Installation to Payment Pending needs nothing extra — the move itself states that delivery and installation are done. **An Opportunity can't be created directly as Won** (Basheer, 2026-10-03) — a past sale is entered as Active and moved through the stages. Once Won, its stage can't be changed (BR-OP-09). Lost and On Hold are unaffected and remain allowed from any stage.
* **No exceptions:** REPEAT_ORDER (BR-OP-13) and Manager-Attested Gate Override (BR-OP-14) Opportunities follow this rule too.
* **Who confirms:** anyone who can edit the Opportunity (the rep, or a manager above them). Self-attested in the app — no Tally or Finance connection (Finance stays the system of record, PRD Appendix B.5). `full_payment_confirmed_at` / `full_payment_confirmed_by` are stamped automatically; an optional `full_payment_note` (e.g. "Final payment by cheque no. 1234") goes with it, like `loss_notes` and `gate_override_note`. The note is stored only with the move to Won, never on its own.
* **Reports:** Won revenue is dated by `closed_at`, which is now the payment-confirmation date, not the PO date. Payment Pending Opportunities count in the open pipeline and weighted forecast (default win probability 98%).
* **Existing data:** Opportunities already Won before go-live are untouched (forwards-only).
* **Why Won means "collected", not "PO received":** at Cabio the sales rep owns payment collection through their relationship with the hospital, even though Finance may make follow-up calls (Basheer, 2026-10-03). Keeping the Opportunity open in the rep's pipeline until payment matches that accountability. (Salesforce and Dynamics usually set Won at PO/contract; Zoho's common paid-invoice setup sets it at payment, as here.)
* **Rationale:** Basheer, 2026-09-11 (rule wording, no exceptions) and 2026-10-03 (Won only from the last stage — a payment tick alone would still allow Won at Lead, the MMC "Edan F6" case); agreed by Haroon and Latheef Bhai, 2026-10-03.
* **Enforcement:** `validate_status_transition` (`app/domains/opportunity/validators.py`; checks the stage before and after the save, fails closed if the stages or tick aren't passed); `OpportunityService.create_opportunity` refuses Won; `update_opportunity` stamps who/when and refuses stage changes on Won/Lost. Migrations `0057`, `0058`. Screens: `docs/Payment-Confirmation-Gate-Implementation-Plan.md` step 3.

### BR-OP-18: Open Opportunities Stay With an Owner in Their SBU (2026-10-04)
* **Rule:** A user's SBU (or a role change that sets one) cannot be saved while they still own open Opportunities in a different SBU. Each such Opportunity must first be reassigned to an active person in its own SBU.
* **Effect:** The save is refused with a message naming each blocking Opportunity and its SBU (e.g. "Basheer K still owns 1 open Opportunity in Critical Care: 'Test +lead screen'. Reassign it to someone in Critical Care first."). The admin reassigns on the Opportunity screen, then saves the user again. Won and Lost Opportunities never block and are never moved — past credit stays with whoever closed them. A change *to* Admin or General Manager never blocks, since those roles may own Opportunities in any SBU (BR-OP-12).
* **Also:** an existing Opportunity's owner can only be changed to someone in the Opportunity's SBU (Admin/GM may override), matching BR-OP-12 at creation. The screen's owner picker already prevents this; the server check is a safety net.
* **Not covered:** deactivating a user (no SBU change; often urgent) keeps today's open-Opportunity count warning and is not blocked.
* **Rationale:** Basheer, 2026-10-04. On 3 Sep 2026 Basheer K was changed from Admin to SBU Manager (Imaging) while still owning an open Critical Care Opportunity he created as Admin on 18 Aug; it stayed stranded in Critical Care until reassigned by hand on 4 Oct. Blocking, not just warning, chosen so the case cannot recur.
* **Enforcement:** not built yet — see `docs/Backlog.md` "Block an SBU change while the user owns open Opportunities in another SBU".

### BR-OP-19: A High Chance Needs an Expected Closure Date (2026-10-09)
* **Rule:** An Active Opportunity at Lead, Qualified, Demo or Clinical Evaluation stage cannot be saved with a win probability of 50 % or more unless it has an Expected Closure Date. From Negotiation on, BR-OP-01 already requires the date.
* **Effect:** The save is refused with the message "Win Probability is 50% or more but there's no expected closure date - add one." (wording Basheer, 2026-10-13; the same on the create form and the Opportunity page). Applies on create and on every later save of the Opportunity itself, so existing Opportunities already over the limit are held to it the next time anyone saves them (a stage change counts as a save). Adding a product, document, stakeholder or split is not refused. Until an Opportunity over the limit is fixed, its page shows a notice asking for the date; the notice never blocks anything (Basheer, 2026-10-09). Marking an Opportunity Lost, On Hold or Won is never refused by this rule, and the notice shows only while it is Active; an On Hold Opportunity made Active again is held to it on that save (Basheer, 2026-10-10).
* **Rationale:** Cabio leadership via Basheer, 2026-10-09. On UAT 24 open Leads had a chance above 50 % and 8 more exactly 50 % (Expected Closure Dates report, 9 Oct), inflating the weighted forecast with no date to plan cash flow against. Leadership chases the existing ones with that report until this ships.
* **Enforcement:** built on Dev 2026-10-15 — see `docs/Business-Rule-Implementation-Matrix.md` and `docs/Win-Probability-Rule-and-One-Create-Form-Implementation-Plan.md`. On UAT 2026-10-25.

### BR-OP-20: Not Visited (agreed 2026-10-14, built 2026-10-28 on the Build branch)
* **Rule:** An Active Opportunity appears on the "Not visited" list when nobody has logged a visit, call, meeting or email on it for N days or more (Basheer, 2026-10-25; was "more than N"). The person viewing types N; the screen opens at 30 each time (Basheer, 2026-10-11). On Hold, Stalled, Won and Lost Opportunities are not listed (Basheer, 2026-10-14).
* **What counts:** the activity types whose row in the activity type table says "Counts as a visit" (`docs/Activity-Type-Table-Implementation-Plan.md`) — today visits, calls, meetings and emails only. Notes, Manager Notes, Relationship Support and Sales Development activities (BR-ACT-09) don't reset the count (Basheer, 2026-10-12), so a Note written for a stage change (BR-OP-22) doesn't hide an Opportunity nobody has visited.
* **No activity yet:** days are counted from the date the Opportunity was created.
* **Effect:** a list only. Nothing on the Opportunity changes — status, forecast and notifications stay as they are.
* **Exit:** logging a visit, call, meeting or email on it takes it off the list.
* **Who sees what:** a rep sees their own. On My Work a manager sees their own or picks one person from their team, never the whole team at once (Basheer, 2026-10-28); the Stagnant Opportunities report shows a manager their whole team (same scoping as the other reports).
* **Where shown:** Weekly Follow-up ("My Work") and the Stagnant Opportunities report, which use this same measure (Basheer, 2026-10-14). On the Stagnant Opportunities report the viewer types the number of days, starting at 30 (Basheer, 2026-10-28, plan D25).
* **Not the same as BR-OP-06:** that rule is about time spent in one stage; this one is about nobody visiting.
* **Enforcement:** built (`42bd5f8` data and Stagnant Opportunities report, `8d4bdac` My Work screen), merged to `main` 28 Oct; manual E2E passed on Dev 28–31 Oct (51 of 51). The types that count are read from the activity type table since 2 Dec (`counts_as_contact`). See `docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md` (D6, D6a, D6c, D23, D25).

### BR-OP-21: A New Opportunity Starts With an Activity (agreed 2026-10-12, built 2026-10-16)
* **Rule:** An Opportunity cannot be saved without its first activity (the conversation that made it an Opportunity), entered in the same step. A call, visit or similar also sets a next action, as BR-ACT-04 already requires, so the Opportunity starts with both. Applies to every way an Opportunity is created, including converting a marketing lead.
* **Rationale:** Haroon, 2026-10-12, answering question 5 of `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md`. On UAT 33 active Opportunities had never had any activity (data-quality check, 11 Oct), e.g. Om Hiremath's 17 Bangalore Opportunities entered 1–11 Sep.
* **Enforcement:** built on Dev, manual E2E passed 2026-10-18; on UAT 2026-10-25 — see `docs/Next-Action-Rules-Implementation-Plan.md` and `docs/Business-Rule-Implementation-Matrix.md`.

### BR-OP-22: A Stage or Status Change Carries a Note (agreed 2026-10-12, built 2026-10-16)
* **Rule:** Every stage or status change on an Opportunity needs a note saying why.
  - **The person changing it has an open next action of their own on the Opportunity:** they close it in the same step, and what they write as "what happened" is the note. Closing it needs a new next action (BR-ACT-05), unless the change is to Won or Lost. Example: Fahad moves SonoScape E1 Exp to Payment Pending, closes "PO follow up" with "PO received", and sets "Chase payment".
  - **No open next action of their own:** they log a Note activity, which asks for a next action as today (BR-ACT-04) (the next action is optional when the change is to Won or Lost — Basheer, 2026-10-16).
  - **A manager changing it:** a manager with no open next action of their own on it logs a Note; the owner's open next action stays open — a manager doesn't close the rep's follow-up for them. A manager with one of their own closes it, like anyone else (Basheer, 2026-10-16).
* **Also:** owners can close their own next actions from the Opportunity page's Next Actions tab (read-only before this rule); other people's stay read-only there.
* **Not yet:** stage and status can still be changed from the Opportunity page as today. Allowing changes *only* by closing a next action is a later tightening — see `docs/Backlog.md` "Stage changes only by closing a next action".
* **Rationale:** Haroon, 2026-10-12 (note on every change); Basheer, 2026-10-12 (the closed next action is the note; manager case).
* **Enforcement:** built on Dev, manual E2E passed 2026-10-18; on UAT 2026-10-25 — see `docs/Next-Action-Rules-Implementation-Plan.md` and `docs/Business-Rule-Implementation-Matrix.md`.

### BR-OP-23: Warning Before a Second Open Opportunity (agreed 2026-12-13/14, not built)
* **Rule:** as soon as the New Opportunity form knows the customer, the app checks whether that customer already has an Active or On Hold Opportunity in the same SBU, whatever its products. If so, the rest of the form stays locked: the rep sees each open one (name, owner, stage, status) and either goes to the existing one or presses "Create anyway", which unlocks the form; Create then saves as normal. Won and Lost don't count. A branch and its main hospital are checked separately. For Admin and General Manager, the SBU they picked on the form is used (BR-OP-12); it starts empty, so their check runs once both customer and SBU are chosen (Basheer, 2026-12-20).
* **A colleague's Opportunity:** shown with name, owner, stage and status and "Owned by <name> — speak to them first"; never its value or notes.
* **Shown early, once:** the warning appears before the rep fills in the form — as soon as the form opens where the customer is already known, and the moment the customer is picked with "+ Lead" (again if the customer, or for Admin and General Manager the SBU, is changed). There is no second check when Create is pressed (Basheer, 2026-12-14).
* **What stays open while locked:** the customer box, wherever it can be changed today, so a wrong pick can be corrected; for Admin and General Manager also the SBU box. Changing either runs the check again, and an earlier "Create anyway" no longer counts (Basheer, 2026-12-20).
* **Always a fresh check:** the app asks the server every time and never reuses an earlier answer (Basheer, 2026-12-20).
* **Check slow or failed:** Create can't be pressed until the check answers. If it fails, the form says "Couldn't check for existing Opportunities" with a Retry button; if it still fails after Retry, the Opportunity can be created, with the message still showing (Basheer, 2026-12-20).
* **From closing a next action or converting a marketing lead:** "Cancel — I'll use the existing one" replaces "Open it" and closes the form without saving, so the visit or lead being worked on isn't lost.
* **Every way in:** all five ways of opening the New Opportunity form get the warning, because they all use the one form.
* **Logged, nobody notified:** every warning and every "Create anyway" is written to the server's log, as for the similar-hospital warning (BR-ACC-03). Managers review their reps' customers, Opportunities and activities weekly as a working practice; no report in the app.
* **Rationale:** Fahad's two SonoScape S11PLUS Opportunities at Hitha Multi-speciality Hospital (31 Aug and 7 Dec), found 13 Dec; the 7 Dec one closed Lost as a duplicate. Basheer, 2026-12-13 and 14.
* **Enforcement:** not built — see `docs/Duplicate-Opportunity-Warning-Implementation-Plan.md`.

---

# 3a. Product Catalog Rules

### BR-CAT-01: Catalog Visibility Is Company-Wide (2026-08-01)
* **Rule:** All authenticated users may view every Product in the catalog, regardless of their own SBU. The Product Catalog screen's SBU filter buttons (Imaging / Critical Care) are available to everyone, not just Admin/General Manager.
* **Rationale:** Product records are reference data only (name, OEM, model number, category, description) — no pricing or customer-sensitive data — so there is no confidentiality reason to hide one SBU's catalog from another. Reps benefit from seeing the full company product line (cross-sell awareness, referring a lead to the other SBU) even though they can't transact against it directly — see BR-OP-11. **Qualified 2026-09-14:** this "no pricing" premise no longer holds once cost is added — see BR-CAT-04, a field-level exception layered on top of this row-level rule, not a reversal of it. **Qualified again 2026-11-18:** the product also carries price fields (full price and three lowest prices); each role sees only its own levels — see BR-CAT-04. The row-level rule is unchanged: every role still sees every product.
* **Enforcement:** `product_read_all` RLS policy (migration `0014_product_rls_open_read`) — `SELECT` is unrestricted; `INSERT`/`UPDATE`/`DELETE` remain SBU-scoped to Admin/General Manager or the product's own SBU, unchanged from the original Phase 2E policy.

### BR-CAT-02: Product Classification (2026-08-07)
* **Rule:** Every Product carries a `product_type` of `NEW_EQUIPMENT`, `REFURBISHED`, or `ACCESSORY` (default `NEW_EQUIPMENT`), independent of `category_name` (modality — CT, MRI, Ventilation, etc., unchanged).
* **Rationale:** Supports outright sale of refurbished equipment (e.g. hospitals preferring a refurbished Thoracic/heart-lung machine over new) and accessory sales as distinct catalog categories from new equipment — see `docs/Product-Lifecycle-TradeIns-Accessories-Technical-Design.md`. (Buyback line items are governed separately — see BR-CAT-03.)
* **Enforcement:** `ck_product_product_type` CHECK constraint (migration `0016`).

### BR-CAT-03: Buyback Line Items Are Free-Text (2026-08-10)
* **Rule:** A Buyback line item on an Opportunity carries a free-text `description` of the customer's traded-in machine and no catalog `product_id`. PRODUCT/ACCESSORY line items are unaffected — they still require a catalog `product_id` and carry no `description`.
* **Rationale:** Nobody knows the exact make/model/condition of a customer's used machine before the deal happens, so requiring it to be pre-catalogued as a `REFURBISHED` Product (the prior rule) didn't fit how trade-ins actually occur — see `docs/Discussion-Buyback-Freetext-2026-08.md`.
* **Enforcement:** `OpportunityItemCreate` schema `model_validator` (description required when `line_type = BUYBACK`, `product_id` required otherwise) plus the relaxed `ck_opportunity_item_product_id_or_buyback` CHECK constraint (migration `0017`) — DB-level enforcement only requires `product_id IS NOT NULL OR line_type = 'BUYBACK'`, not `description IS NOT NULL`, since that's a new-write-only rule.
* **Out of scope:** a separate post-close trade-in intake tracking workflow (refurbish / parts / discard) is still under discussion, not yet planned or built. The one settled fact so far: an intake queue row would be created only when the deal reaches Won, not when the Buyback line is added.

### BR-CAT-04: Product Cost and Prices — Who Sees What (2026-09-14, extended 2026-11-18)
* **Rule:** Product cost is a catalog field (Haroon, 2026-09-14) — what a product costs Cabio, distinct from any customer-facing quoted price. Only Admin/General Manager may ever see it; every other role (Sales Staff, Area Manager, SBU Manager) must not receive it in any API response. The same restriction extends to Margin wherever it's derived from cost (Basheer, 2026-09-14), not just the raw cost figure. Margin is shown only in the Margin Report, which is Admin/GM-only too; the Product Performance report shows no margin (Basheer, 2026-11-24; `docs/Margin-Report-Implementation-Plan.md` D11). The Product Catalog itself shows cost only, never a margin (plan D9, Basheer 2026-11-18).
* **Price levels (Basheer, 2026-11-16 and 2026-11-18):** each product carries a full price and three lowest prices — the rep's lowest, the Area Manager's lowest and the CEO's lowest. Who sees which: General Manager and Admin see all four prices and the cost; a Sales Staff (and any role not named here) sees the full price and the rep's lowest; an Area Manager and, for now, an SBU Manager see the full price and the Area Manager's lowest; a Marketing User sees none. The Product Catalog list carries prices (full price and cost) for General Manager and Admin only; one product's page and the Opportunity line show the person's own levels. Only General Manager and Admin edit prices and cost.
* **Rationale:** Cost and the lowest prices are commercially sensitive, unlike the rest of the catalog — the opposite premise from BR-CAT-01's open-to-everyone default. A rep must not learn a manager's lowest price.
* **Enforcement:** Field-level, not row-level. Postgres RLS on `product` only governs row visibility (BR-CAT-01's `product_read_all` stays unrestricted for everything else), so price and cost fields are trimmed per role in the serialized response at the application layer (`backend/app/domains/product/schemas.py`, one role table) — same "never a frontend-only hide" posture as every other access restriction in this app. Tests cover every role (`tests/domains/product/test_product_prices.py`). Product details nested inside Opportunity and customer data carry no price or cost.
* **Not now (Basheer, 2026-12-02):** selling to a set margin, with incentives tied to it, comes in Phase 2 with the incentive and Quotation modules (Backlog "Selling to a set margin"). Haroon's price sheet is loaded by a one-off script (plan step 4: loaded on Dev 23 Nov, on UAT 29 Nov).

### BR-CAT-05: Below-the-Lowest Price Warning (2026-11-18)
* **Rule:** On an Opportunity line (adding or editing a product, including the New Opportunity pop-up), a price below the person's lowest is flagged with a warning, and the line can still be saved. The price compared is the unit price minus the line's discount spread over its quantity. A person is warned against the lowest they see: a rep against the rep's lowest, an Area Manager (and SBU Manager) against the Area Manager's lowest, General Manager and Admin against the smallest lowest price (the CEO's). There is no block and no approval step (plan D5; Basheer, 2026-11-16 and 2026-11-18).
* **Rationale:** The warning comes first; a block or an approval step can follow if reps ignore it.
* **Enforcement:** Show-only, frontend (`ProductPriceNote.tsx`, `utils/productPrices.ts`). Nothing is checked on save, so it is not a server rule.

### BR-CAT-06: Price Order on a Product (2026-11-18)
* **Rule:** A product's prices must run in this order: Full price ≥ Rep's lowest ≥ Area Manager's lowest ≥ CEO's lowest ≥ Cost. Equal is allowed. The three lowest prices are all-or-none (all entered or all blank) and need the Full price whenever they are entered; the Full price may stand alone. Cost is optional and, when entered, is compared with the nearest entered price above it. A save (Add or Edit) that breaks the order is refused with a plain message naming the two prices. An Edit that sends one price is checked against the prices already saved (plan D15; Basheer, 2026-11-18).
* **Rationale:** A catalog price below cost, or a manager's lowest above the rep's, is a data-entry slip that would feed wrong warnings on every Opportunity.
* **Enforcement:** Server (`_check_price_order` in `backend/app/domains/product/service.py`, create and update); the Add/Edit Product pop-up repeats the same check in `checkPrices` (`ProductCatalogScreen.tsx`) so the message shows at once. Opportunity lines stay warning-only (BR-CAT-05).

### BR-CAT-07: Deactivating a Product (2026-11-23)
* **Rule:** Only the General Manager and Admin can deactivate or reactivate a product (the same people who add and edit products). A deactivated product stops appearing where someone adds a new Opportunity line, a marketing lead or a Quick Lead, and in the Product Catalog for everyone except General Manager and Admin, who see it with "Show inactive" (dimmed, labelled "Inactive", with a Reactivate button). Existing Opportunity lines, marketing leads, installed equipment and documents keep the product unchanged, and an existing line on it can still be edited and saved. Deactivating is never blocked: the pop-up first shows how many open Opportunities (any status that is not Won or Lost — Active, On Hold, and Stalled if it is switched on) and how many marketing leads waiting for a decision (status New) still use the product; the Opportunity count opens the Pipeline list showing them. Reactivating is refused, with a plain message, when another active product already exists for the same Model (plan D1–D6, D9; Basheer, 2026-11-23).
* **Rationale:** A product Cabio no longer sells should stop being picked, without rewriting history or forcing every affected Opportunity to be fixed first.
* **Enforcement:** Server: roles and the same-Model check in `ProductService.deactivate_product` / `reactivate_product`; `include_inactive` on the product list is honoured for General Manager and Admin only (`_may_see_inactive`); the counts come from `ProductService.get_usage`; one active product per Model is also held by the index `uq_product_model_id_active`. Hiding is by the list's default active-only filter, so it is **hiding only**: the server does not refuse a new line or lead that names an inactive product if one is sent directly (Basheer, 2026-11-23, plan D9). Screen: `ProductCatalogScreen.tsx`.

### BR-CAT-08: Ultrasound Machine-and-Probe Sets (2026-11-26)
* **Rule:** An ultrasound machine sold with a given probe set is entered as its own Model, one set per Model, with its own prices and cost; the Model name says which set it is (made-up example: "P20 Gynae") and the probes in the set are written in the product's description. A probe sold as an extra is its own product of type Accessory (BR-CAT-02). Only the sets Cabio actually sells are loaded — Cabio is reviewing its invoices to find them (Basheer, 2026-11-26; leadership's option 2 from the 24 Nov demo).
* **Rationale:** The vendor quotes each set as one price that Cabio can't split into machine and probes, so a priced set fits how Cabio buys and sells; separate machine and probe lines would need a price and cost per probe that Cabio doesn't have (Progress-Archive-2026-11, 25 Nov midday).
* **Enforcement:** None needed — the catalog already takes it: one active product per Model (`uq_product_model_id_active`), and the four EDAN CX12 entries on UAT are set up this way (UAT read-only check, 18 Nov). No build.
* **Side effect to know:** an Opportunity whose only lines are Accessory products (e.g. just extra probes) is not counted as customer contact by the No-activity customers report (`docs/Physical-Schema.sql`, last-contact function, `product_type <> 'ACCESSORY'`).
* **Not now (Basheer, 2026-12-02):** a set keeps one total cost and lists its probes in the description; a proper parts list per set (machine and each probe, with its share of the cost) waits for the Phase 2 Quotation module (Backlog "Machine-and-probe sets in Phase 2"). **Confirmed 2026-12-08 (Basheer):** fixed sets stay for Phase 1, not machine plus separate probe lines, because a rep must see the lowest price for the whole set when adding it to an Opportunity, and lowest prices are kept per product. The purchase-cost split is now approved (Cabio leadership team, 7 Dec; Musheer confirmed it is allowed in Tally), so each set's cost is the machine's share plus the shares of the probes in that set.

---

# 4a. Project & Tender Rules

### BR-PROJ-01: Project Lifecycle
* **Rule:** Every Project must have a lifecycle status.
* **Suggested Statuses:** `DRAFT`, `ACTIVE`, `BID_SUBMITTED`, `AWARDED`, `LOST`, `CLOSED`
* **Validation:** Status changes must be recorded in audit history.
* **Validation:** Projects marked as `AWARDED`, `LOST`, or `CLOSED` are considered completed projects.
* **Validation:** Projects cannot move to BID_SUBMITTED unless bid_submission_date is populated.

# 4b. Financial & Revenue Split Rules

### BR-FIN-01: Contributor Split Validation (ADR-003, scope narrowed by ADR-037)
*   **Rule:** Every Opportunity must have at least one assigned owner/contributor.
*   **Constraint:** The sum of `split_percentage` across all contributors for a single Opportunity **MUST EQUAL EXACTLY 100.00%**.
*   **Scope (superseded 2026-07-30, ADR-037):** ~~Splits can cross SBUs (e.g., Imaging 60%, Critical Care 40%)~~ — no longer applies. A single Opportunity carrying products/credit across multiple SBUs is now handled via `Project`-linked, per-SBU Opportunities instead (ADR-004), not via a cross-SBU split on one Opportunity. New split participants must belong to the same SBU as the Opportunity — see BR-FIN-06. Pre-existing cross-SBU splits from before this change remain valid and visible (not retroactively removed), just not addable-to going forward.

### BR-FIN-02: Value Representation
*   **Rule:** All financial fields (Opportunity Value, Quota, Target Revenue) are captured in **INR Lakhs**.
*   **Precision:** Numeric(15, 2).

### BR-FIN-03: Opportunity Value Calculation
* **Rule:** Opportunity financial value operates in dual-mode based on whether Opportunity Items have been entered.
* **Mode 1 — Indicative Value (no items present):** When no Opportunity Items exist, the `indicative_value` field (manually entered by the sales executive) serves as the working pipeline estimate.
* **Mode 2 — Calculated Value (items present):** When one or more Opportunity Items exist, the system-calculated value becomes authoritative.
  * `Extended Value = Quantity × Unit Price – Discount`
  * Every Opportunity Item carries a `line_type` of `PRODUCT` or `BUYBACK` (default `PRODUCT`; see BR-CAT-02). BUYBACK lines carry a free-text `description` instead of a catalog `product_id` (BR-CAT-03) — this does not change the formula below.
  * `Opportunity Value = Sum(Extended Value, line_type=PRODUCT) − Sum(Extended Value, line_type=BUYBACK)` **(amended 2026-08-07)** — a Buyback credit line nets against the gross product total rather than adding to it.
* **Constraint:** When Opportunity Items exist, the calculated value cannot be manually overridden. `indicative_value` is retained in the record but is not used for pipeline or forecast calculations.
* **Validation:** When items exist, Opportunity Value must equal the total value of all active Opportunity Items, netted per the formula above.
* **Implementation note:** this calculation is performed client-side (`OpportunityDetailScreen.tsx`'s Products tab) — there is no backend-computed or stored `Opportunity Value` field or query. (The `vw_opportunities_with_value` database view sums Extended Values but is not consumed anywhere in the backend or frontend and was not updated for the `line_type` split — an orphaned artifact, not part of this rule's enforcement.)
* **Reference:** ADR-026 (Opportunity Value Model — Dual-Mode Valuation).

### BR-FIN-04: Split Governance
* **Rule:** Contributor splits may be modified only while an Opportunity remains open. **Enforced through BR-FIN-08 (decided 2026-09-23, built 2026-09-24), which refines it:** Won — General Manager only; Lost — locked; Active/On Hold — BR-FIN-08's owner/hierarchy/GM/Admin rule.
* **Constraint:** Split changes must preserve the 100% allocation rule.
* **Audit Requirement:** All split changes must be captured in audit history.

### BR-FIN-05: Default Opportunity Split Assignment
* **Rule:** When no contributor split is explicitly entered during Opportunity creation, the system automatically creates a 100% split assigned to the opportunity creator.
* **Constraint:** The auto-created default split must comply with BR-FIN-01 (100% rule).
* **Logic:** The default split may be modified after creation, subject to BR-FIN-04 (Split Governance).
* **Reference:** ADR-003 (Multi-SBU Contributor Splits).

### BR-FIN-06: Split Participant Eligibility (ADR-037)
* **Rule:** A user may only be *newly added* as a split participant on an Opportunity if their own `sbu_id` matches the Opportunity's `sbu_id`. Enforced at the API layer (`OpportunityService.replace_splits`) — any submission introducing a participant outside the Opportunity's SBU is rejected with a `BusinessRuleViolation`.
* **Grandfathering:** `replace_splits` re-submits the full split list on every save (it is a full replace, not an append). Participants already persisted on the Opportunity before a given save are exempt from this check — only participants new to that specific save are validated against the SBU rule. This prevents a legacy cross-SBU split (see BR-FIN-01) from permanently blocking all future edits to that Opportunity's splits.
* **Picker matches the rule exactly (fixed 2026-08-07).** The "add participant" picker suggests any active user in the caller's own SBU, any zone — previously also restricted to the caller's own zone (an interim, UI-level restriction narrower than what the server actually accepted), fixed to match this rule exactly. `GET /users?scope=sbu`.
* **Admin/GM self-carve-out (2026-09-14).** Admin/General Manager have no real SBU membership — same placeholder-`sbu_id` situation as BR-OP-12 — so they structurally fail this rule for every candidate, including themselves. Surfaced live: Haroon (General Manager) added a Sales Staff member to a deal's split at 20%, then couldn't find his own name to take the remaining 80%. **Narrowly fixed, not by giving Admin/GM a real SBU** (rejected — see BR-CAT-01/BR-OP-12's own "no fake SBU" history): an Admin/GM caller may now add *only themselves* — not a blanket exemption for any Admin/GM landing in the submitted list, and a normal role adding themselves cross-SBU is still rejected exactly as before. Enforced in both places: the picker (`organization/repository.py`'s `scope="sbu"` branch) and the save-time check (`replace_splits`, now taking `role_name` to know whether the caller qualifies).
* **New participant awareness notification (2026-09-14).** Whoever's genuinely new to the split (the same set BR-FIN-06 itself validates, not a re-save of an existing participant's percentage) gets a non-urgent, in-app notification (`SPLIT_ADDED`) — except when someone adds themselves, which needs no notification. Same posture as BR-OP-14's `GATE_OVERRIDE_NAMED`: awareness only, the split already exists by the time it fires, nothing waits on the recipient.
* **Reference:** ADR-037 (Split Participant SBU Restriction — Supersedes ADR-003's Cross-SBU Scope).

### BR-FIN-07: Referral Credit (2026-08-18)
* **Rule:** When an Opportunity's `lead_source_id` resolves to `Referral`, the Opportunity may optionally carry either `referred_by_user_id` (any active Cabio user, any SBU/zone — same eligibility as BR-ACT-06's Next Action assignee) or `referred_by_note` (free text, for a referral from a non-Cabio person such as a customer contact) — never both. Does not apply to the separate `OEM Referral` lead source, which names a partner company rather than a person.
* **Purely a credit record.** No split-percentage impact, no RLS visibility grant, no SBU/zone revenue rollup effect (ADR-013's rollups deliberately do not read this field). Both fields are optional even when Lead Source is Referral — recording the referrer is opt-in, not mandatory. **Reconfirmed 2026-08-18** during manual E2E verification, when the question was raised of whether it should instead be required — Basheer's explicit call to keep it optional, not revisited since.
* **Tied to Lead Source, not independently persistent.** If an Opportunity's `lead_source_id` is edited away from `Referral` to any other value, both `referred_by_user_id` and `referred_by_note` are cleared (set to `null`) as part of that same save — the credit record doesn't outlive the Lead Source value it depends on. Enforced client-side (all 3 edit forms explicitly send `null` for both fields whenever the effective Lead Source isn't Referral, rather than omitting them and relying on PATCH semantics to leave the old value untouched).
* **Enforcement:** schema-level `model_validator` (mutual exclusivity) on both `OpportunityCreate`/`OpportunityUpdate` for a clean `422`, backed by a DB `CHECK` constraint (`ck_opportunity_referral_not_both`) as the last-resort guard.
* **Reference:** `docs/Referral-Credit-And-Relationship-Support-Implementation-Plan.md`, ADR-013 (revenue rollups this does not feed), BR-ACT-06 (shared eligibility rule for the colleague picker).

### BR-FIN-08: Split Editing Authority (2026-09-23)
* **Rule (Active / On Hold Opportunities):** the contributor split may be changed only by its **owner**, anyone **above the owner in the hierarchy**, or **Admin/General Manager**. Split participants and Next Action assignees (BR-ACT-06) may *see* the split but not change it — participants receive the credit, so they don't set it; an assignee's access exists only to complete a follow-up task.
* **"Above the owner" = the existing management reach** used for Opportunity visibility (`opportunity_tier_visibility`), minus its two visitor routes (split participant, Next Action assignee): SBU Manager — Opportunities in their own SBU; Area Manager — Opportunities in their own SBU whose account is in their zone tree, or whose owner reports directly to them. Someone matching more than one route gets the most permissive.
* **Closed Opportunities (settles BR-FIN-04):** **Won** — only the **General Manager** may change the split (not Admin, not the owner or their managers); anyone needing a correction asks the GM outside the app. Chosen over a request-and-approve workflow; the Audit Log already records every split change. **Lost** — locked for everyone (no revenue, so the split affects no figures).
* **Enforcement:** server-side, in the single split-write path (`OpportunityService.replace_splits`) — a refused change returns `403` and saves nothing. The screen hides the split editor for anyone not allowed, using the same server-side check, so the two cannot disagree. No RLS change (lighter build, Basheer's call): the `split` RLS policy still follows Opportunity visibility.
* **Not affected:** Opportunity/split visibility; the automatic 100% split created with a new Opportunity (BR-FIN-05); new-participant SBU eligibility (BR-FIN-06), which still applies on top of this rule.
* **Origin:** Brand-Level Target Planning manual E2E, 2026-09-23 — a cross-SBU Next Action assignee could open, and partly edit, another SBU's deal split. **Decided by Basheer, 2026-09-23; built 2026-09-24 (`584d218`, `6280964`)** — `docs/Split-Editing-Permission-Implementation-Plan.md`. Closed-deal handling decided the same day (above).

### BR-FIN-09: Credit on Shared Opportunities (2026-10-07)
* **Rule:** figures about **one person** credit each split participant by their split %; figures about a **group** (zone, SBU, company, brand, product, stage) count each Opportunity once, at full value. E.g. Fazal owns a ₹10 L Opportunity and Fahad holds 40 %: Fazal's row shows ₹6 L, Fahad's ₹4 L, the zone total ₹10 L.
* **Applies to:** PO received, Won and Expected (Expected is weighted by win probability, then by share).
* **Hospital and brand lines:** a share sits on the participant's own planned hospital line if they planned that hospital, otherwise on their "Unplanned" line; brand lines follow the same share.
* **Closing date passed (BR-OP-16):** a late shared Opportunity is listed for its owner only (Insights Dashboard Overdue tab and My Work), since only the owner can update the date; other participants don't see it there. (Until the Target vs Actuals Redesign, D5, Target vs Actuals listed it on every participant's row.)
* **Team views (Area Manager):** the team's totals are its members' shares added up, so an Opportunity shared with someone outside the team counts only in part; the screen says so ("Totals show only your team members' shares of shared Opportunities"). SBU and company rows count it in full. (Basheer, 2026-10-07.)
* **No split rows:** the owner gets 100 %. (Splits are always within the Opportunity's own SBU — BR-FIN-06.)
* **Where:** Target vs Actuals first (`docs/Plan-vs-Actuals-Tracking-Implementation-Plan.md`, step 6b); the per-person views of the Sales Report, Pipeline Report and Product Performance, and their click-through lists, follow with their own plan. Both go to UAT together.
* **Why:** Finance will use per-person figures for incentives (`docs/Discussion-Salesperson-Performance-Report-2026-10.md`, section 7), so every screen must agree on what each person won. Carries out ADR-003's original "Value × Split %" intent for per-person figures.
* **Origin:** answer passed on by Basheer, 2026-10-07. Closes the Backlog question "Reports never implement split-weighted attribution".

---

# 5. Account & Stakeholder Rules

### BR-ACC-01: Stakeholder Sentiment (ADR-007)
*   **Rule:** NPS and Sentiment are attributes of the **Stakeholder**, not the Account.
*   **Change decided, not built (Haroon via Basheer, 2026-11-07):** the NPS Score is removed from Customer 360 → Stakeholders; Sentiment (Promoter / Neutral / Detractor, signed requirement 5.2) stays. What happens to the scores already saved is still open — see `docs/Backlog.md` "NPS field range enforcement".
*   **Logic:** Changing a Stakeholder's sentiment does not automatically change the Account's status, but it contributes to the aggregated "Account Health" calculation.

### BR-ACC-02: Payer Behavior
*   **Rule:** `payer_behavior` is an Account-level attribute used for risk-weighting forecasts.
*   **Enums:** `GOOD`, `AVERAGE`, `PROBLEMATIC`, `UNKNOWN`.

### BR-ACC-03: Near-Duplicate Hospital Warning (2026-08-30) — Option B decided 2026-09-07
* **Status:** built to validate the hypothesis in `docs/Duplicate-Hospital-Decision-Brief-2026-08-29.md`'s Option B, after two real incidents (see that brief's log) each cost a rep a real, already-logged deal. **Haroon decided Option B on 2026-09-07** — approved for rollout as-is (soft-block warning, not an Admin-only create restriction).
* **Rule:** creating a new Account checks for existing Accounts with a similar name *anywhere in the same operational zone branch* (e.g. all of "North Kerala," not just whichever district/taluk zone was picked — an exact `zone_id` match would miss a hospital filed at a parent zone against the same hospital re-filed at a child zone). If a similar Account exists, the create is soft-blocked with the matching candidate(s) returned; the caller may resubmit with `force_create=true` to proceed anyway.
* **Zone-branch boundary is `zone_level="ZONE"`, not "no parent at all."** Found 2026-08-30, same day as the rule was first tuned: once Kerala/Karnataka were added as `zone_level="STATE"` parents above North Kerala/South Kerala/Bangalore/etc., walking to the topmost ancestor merged all of Kerala (or Karnataka) into one pool — e.g. a Kozhikode (North Kerala) hospital getting compared against an Ernakulam (South Kerala) one. Fixed by stopping at the nearest `zone_level="ZONE"` ancestor instead.
* **Short-query gap, found and fixed same day (2026-08-30):** a bare "Aster" failed to warn against any of several real Aster-branded hospitals in the same zone, because the scorer divided by the *longer* name's word count. Fixed by making the score asymmetric (`score_query_containment`): it now measures how much of the *typed* name is covered by an existing name, not a symmetric similarity — a short query counts as a full match once every word in it is found, regardless of how many extra words the candidate has. Re-validated against every known true/false-positive pair before shipping (all held, including "Medical Trust Hospital" vs "Trust well Hospital," which still correctly scores 0 since "Trust" is itself a stopword).
* **Similarity scoring:** generic hospital-industry words ("Hospital," "Medical College," "Diagnostics," etc.) are stripped before comparing, then the remaining significant words are fuzzy-matched one-to-one (`account/duplicate_matching.py`). Raw name similarity was tried first and rejected — on real directory data, a false-positive pair (two unrelated real hospitals sharing generic wording) scored *higher* than a true duplicate pair, so no single raw-similarity threshold could separate the two.
* **Known trade-off:** two real, differently-named branches of the same hospital *brand* in different towns can still cross the threshold (e.g. two "EMS Cooperative Hospital" branches, only the town name differing) — accepted because the UX is a one-tap-dismiss warning, not a hard block, and erring toward catching more real duplicates costs an occasional easy false alarm rather than a missed one.
* **Enforcement:** `AccountRepository.find_similar_by_name` / `AccountService.create_account` (`force_create` on `AccountCreate`, `PossibleDuplicateError` → `409 POSSIBLE_DUPLICATE`); UI confirmation in the shared "New Customer" pop-up (`AddCustomerModal.tsx`), opened from Account Management's **+ Add** and from **+ Add Hospital** in the New Opportunity form (since 2026-09-02) — the only two ways to create an Account (corrected 2026-10-26, Basheer). Threshold is `ACCOUNT_DUPLICATE_SIMILARITY_THRESHOLD` (config, default `0.5`), tunable without a redeploy since real-world tuning was expected from the outset. Every warning and every override is logged (`account_possible_duplicate_warned` / `account_duplicate_override_confirmed`) to support that tuning.
* **Frontend plumbing bug, found and fixed same day (2026-08-30):** the rich multi-candidate warning UI never actually rendered — `lib/api.ts`'s global axios response interceptor flattens *every* API error into a plain `ApiError {message, status}` before it reaches calling code, silently dropping `error.response.data` (and with it, `error_code`/`candidates`). The frontend's duplicate-check was reading a field on an object that no longer existed, so it always fell through to displaying the backend's raw single-candidate message text as a plain error string. Fixed by extending `ApiError` itself to carry `errorCode`/`candidates` through, since that's the object every caller actually receives.
* **Reference:** `docs/Duplicate-Hospital-Decision-Brief-2026-08-29.md`.

### BR-ACC-04: Hospital Business Potential Rating
* **Rule:** every hospital carries a Business Potential rating — **High**,
  **Medium**, **Low** or **Not rated** (the default). Everyone sees the
  rating. Only **Admin and General Manager** may set it, with optional
  notes saying why; only they see those notes and who set the rating.
* **Used by:** target planning (BR-PL-06's ₹0 warnings).
* **Origin:** signed requirement 5.1 (Tier 1 / Tier 2), renamed "Business
  Potential" at the 2026-09-24 demo; who sets it decided 2026-09-27
  (Basheer). Build: `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.

### BR-ACC-05: A New Hospital Starts With a Next Action (agreed 2026-10-12, withdrawn 2026-10-16, not built)
* **Withdrawn** (Basheer, 2026-10-16): adding a hospital does not ask for
  a first activity. Haroon was not keen on making it mandatory, and the
  "+ Add Hospital" shortcut inside the New Opportunity form left a gap no
  screen could close without more steps for reps. Every Opportunity still
  starts with its first activity (BR-OP-21); unused hospitals stay in the
  data-quality report. Reasons in
  `docs/Next-Action-Rules-Implementation-Plan.md` D21; Backlog "A new
  hospital starts with a next action — revisit if unused hospitals grow".
  The text below is the rule as agreed, kept for the record.
* **Rule:** whoever adds a hospital also logs its first activity, carrying
  the first next action (what, by when, who). Usually a Note ("Added for
  coverage; first visit planned"); a Visit, Call or similar if there has
  already been contact. A hospital added from inside the new-Opportunity
  form needs no entry of its own: the Opportunity's first activity and
  next action cover it (BR-OP-21); if that Opportunity is then
  cancelled, the app asks for the hospital's Note and next action before
  the form closes (Basheer, 2026-10-14).
* **Rationale:** Basheer, 2026-10-12, questions 9 and 10 of
  `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md`. On UAT
  36 hospitals had no Opportunity and no activity (data-quality report,
  11 and 13 Oct, section 9).
* **Enforcement:** none — withdrawn before it was built
  (`docs/Next-Action-Rules-Implementation-Plan.md` D21).

### BR-ACC-06: Customer With No Activity (agreed 2026-11-04, built; merged to `main` 5 Nov)
* **Rule:** a customer is on the "Customer with No Activity" report when nobody has logged a visit, call, meeting or email on it, or on one of its Opportunities, for 90 days or more, or ever. The 90 days are fixed, with no box to change them.
* **What counts:** the types the activity type table marks "Counts as a visit" — today visits, calls, meetings and emails only — as in BR-OP-20. The screen's two sentences name them from the table, so a type switched on or off there changes the wording too. An activity dated in the future doesn't count. Activity on an Opportunity whose products are all accessories doesn't count; an Opportunity with no products yet does.
* **Which customers:** every customer, dealers included. Each branch is its own line; a visit to the main hospital doesn't clear its branch.
* **Per SBU:** an Imaging list ignores a Critical Care visit, and the reverse. A visit by someone with no SBU (General Manager, Admin) counts for both. The all-customers view of a General Manager or Admin counts anyone's visit.
* **Who sees what:** customers have no owner, so a rep's list is every customer in their zones, including zones below them. An Area Manager's is the same for their own zones plus their team's. An SBU Manager, General Manager and Admin see all customers. A rep sees a colleague's last activity date, name and Active Opportunity count on a line, never the Opportunity or the notes.
* **Order:** customers that went quiet come first, longest silence at the top; never-contacted customers follow. Two numbers above the list count each group.
* **Effect:** a list only. Nothing on the customer or an Opportunity changes, and nobody gets a notification.
* **Not the same as BR-OP-20:** that rule is about one Active Opportunity nobody has visited; this one is about a whole customer.
* **Enforcement:** built; merged to `main` 5 Nov (`28112eb`), manual E2E passed on Dev 5–7 Nov (39 of 39) — see `docs/Exception-Report-Implementation-Plan.md` (D2–D13, D15); E2E plan `docs/Customer-No-Activity-Report-Manual-E2E-Test-Plan.md`. The types that count are read from the activity type table since 2 Dec (D13 of the Activity Type Table plan).

---

# 5a. Organization & User Management Rules

### BR-ORG-01: Manager Assignment SBU Eligibility (2026-08-01)
* **Rule:** A user's `manager_id` may only point to a user in the *same* SBU. Enforced at the API layer (`UserService.create_user`/`update_user`) — any submission assigning a manager outside the user's own SBU is rejected with a `ValidationError`.
* **Why:** SBU (Imaging vs. Critical Care) is a hard RLS security boundary everywhere else in the app. The Area Manager RLS branch's `manager_id` condition (folded in from the retired Sales Manager tier, migration `0021` — see ADR-009's amendment) grants visibility over "opportunities owned by people whose `manager_id` = me" *alongside* the same branch's own `sbu_id = cabio_app_sbu_id()` check — that outer SBU check is only a real boundary if `manager_id` itself is always assigned within the same SBU to begin with. Without this check, an Admin/GM could (by mistake or otherwise) assign a Sales Staff person's manager to an Area Manager in the *other* SBU, letting that manager see opportunities across the boundary.
* **PATCH semantics:** if an update changes `sbu_id` and `manager_id` in the same call, the check compares the manager's SBU against the *new* `sbu_id`, not the user's current one.
* **Reference:** Companion to BR-FIN-06 (Split Participant SBU Eligibility) and BR-OP-11 (Opportunity Item SBU Eligibility) — same "same-SBU-or-reject" pattern applied to manager assignment.

### BR-ORG-02: Multi-Zone User Assignment (Milestone 1, 2026-08-11)
* **Rule:** A user may be assigned to more than one zone via the `user_zone` join table, not just the single `user_profile.zone_id` scalar. `zone_id` remains a required "primary zone" pointer (used as the default zone for new Accounts they create, and shown in compact identity displays) — it must always be a member of that user's `zone_ids`, enforced at the API layer (`UserService.create_user`/`update_user`) with a `ValidationError` otherwise.
* **Only the Area Manager RLS tier's visibility keys off zone membership.** `opportunity_tier_visibility`'s Area Manager branch now checks set-membership against `user_zone` (a candidate Opportunity is visible if its Account's zone is *any* zone the Area Manager is assigned to, not just one). SBU Manager, Sales Staff, Admin/General Manager are unaffected — none of those tiers' visibility rules reference zone at all.
* **Why:** A single Area Manager can genuinely cover more than one zone (e.g. North Kerala + Mangalore) — the prior scalar `zone_id` FK had no way to represent this, leaving such a person unable to see opportunities in their second zone at all.
* **Enforcement:** `user_zone` table (migration `0018`); `opportunity_tier_visibility` RLS policy (same migration); `TEAM_SCOPE_BUILDERS["Area Manager"]` (`organization/repository.py`) — the same set-membership generalization applied to the User Directory's own team-scoping rule, not just the Opportunity RLS policy.
* **Reference:** `docs/Multi-Zone-Assignment-Technical-Design.md`, `docs/Multi-Zone-Assignment-Milestone-1-Implementation-Plan.md`.

### BR-ORG-03: Roles With No SBU (2026-10-10)
* **Rule:** Admin, General Manager and Marketing User may be saved with no SBU; every other role must have one. A Marketing User picks the SBU on each lead, so an own SBU adds nothing. Removing the SBU from a role that needs one is refused ("SBU is required for this role").
* **Effect:** On the User Directory the SBU box is hidden for these three roles, and saving clears any SBU they had. The same-SBU manager check (BR-ORG-01) is skipped only while the user has no SBU.
* **Rationale:** Basheer, 2026-10-10. The new marketing user on Dev covers leads for both SBUs.
* **Enforcement:** `UserService.create_user`/`update_user` (`_SBU_OPTIONAL_ROLES`, `organization/service.py`); `UserDirectoryScreen.tsx` `isSbuAgnosticRole`.

### BR-ORG-04: Handing Over Work (Basheer, 2026-12-02 — built 2026-12-03; manual E2E passed on Dev 2026-12-05)
* **Rule:** General Manager and Admin (only) can hand a person's open work to another person, from the User Directory, for someone leaving or staying. What moves: open Opportunities, open projects, open marketing leads, the person's open next actions on any open Opportunity or open project (whoever owns it, so a follow-up on a colleague's Opportunity moves too — Basheer, 2026-12-03), and customer-level next actions chosen by group (all / overdue only / not yet due only / none). What stays with the person: past visits and calls, Won and Lost Opportunities and next actions on them, next actions on completed projects, split shares and targets. Moved next actions keep their wording and due dates.
* **Checks:** the receiver must be active; a receiver who has an SBU can take only work in that SBU, checked per Opportunity — including a colleague's Opportunity where the person holds a next action that would move (otherwise the hand-over is refused); and when the giver also has an SBU and it differs from the receiver's, the whole hand-over is refused whatever is ticked (D19, Basheer, 2026-12-04 — found in the E2E, a project and customer-level next actions went to another SBU because they carry no SBU; not covered, accepted: a giver with no SBU moving only such work, and a single project's owner edit); a General Manager or Admin receiver can take work from both SBUs (General Manager to General Manager works); a Marketing User can never receive (BR-ORG-05); all-or-nothing. The "Hand over work" button is hidden for a Marketing User, who owns nothing that moves. If the receiver already has an open next action at the same customer, Opportunity or project, the move still happens and those places are listed afterwards (BR-ACT one-open-next-action guard).
* **Records:** one notification to the receiver for the whole hand-over, which opens a read-only list of what was handed to them; one row per hand-over in the hand-overs table (who, from, to, when, counts, the list), readable by the receiver, the giver, General Manager and Admin, and shown in the Audit Log as one Added line. The Deactivate pop-up counts open next actions, projects and marketing leads as well as direct reports and open Opportunities, and offers the hand-over.
* **Why:** Rudrappa left on 1 Dec with 153 open next actions still in his name, unseen (Progress-Archive 1–2 Dec 2026).
* **Reference:** `docs/Hand-Over-Work-Implementation-Plan.md` D1–D19.

### BR-ORG-05: A Marketing User Is Not Part of the Sales Team (built 2026-12-02, on `main` 2026-12-03; manual E2E passed on Dev 2026-12-03, 25 of 25)
* **Rule:** A Marketing User cannot be chosen as an Opportunity owner, a split partner, the person a next action is for, the colleague who referred an Opportunity, a project owner, or the approver for skipping a checkpoint. A referral from marketing staff is written in as an outside recommendation (the free-text referral note). Only a *changed* value is refused: a Marketing User already saved on a record stays, can be seen and can be saved again unchanged. The User Directory still lists Marketing Users (Admin and General Manager manage their accounts there).
* **Reach:** a Marketing User can use only the Marketing Lead screens and comments, their own sign-in and profile, their bell notifications, the in-app help for their own screens only (Marketing Leads and Training Videos; read only; only Admin and General Manager can change help — `docs/How-Do-I-Page-Implementation-Plan.md`, Basheer, 2026-12-31), and the read-only lists the New Marketing Lead form reads (hospital search, products without prices, lead sources, SBUs, and the people a lead can go to). Every other server address answers "not allowed" (403, "A Marketing User can only use Marketing Leads."). This is a check in the server, not a database access rule. Those lists are allowed by address only, so a Marketing User can read the whole hospital list (name, zone, type, payer behaviour, business potential; no contacts) and the whole user list (with role, zone, manager), not only what the form shows. Accepted (Basheer, 2026-12-03, D9); narrowing is in the Backlog.
* **Rationale:** Basheer, 2026-11-30 (D1–D8 of `docs/Marketing-User-Access-Implementation-Plan.md`). Marketing staff enter leads; they are not sales staff, and the menu alone was the only thing keeping them out of sales data.
* **Enforcement:** the refusals in the opportunity, activity and project services; the shared router check in `backend/app/api/dependencies.py` applied per router group in `backend/app/main.py`; screens use `listRepUsers` (`services/masterData.ts`) for every rep picker. Tests: `backend/tests/test_marketing_user_server_check.py`.

---

# 6. Activity & Interaction Rules

### BR-ACT-01: Activity Account Requirement (ADR-006 — clarified June 20, 2026; exception added BR-ACT-09, 2026-08-27)
* **Rule:** Every Activity must be associated with an Account, **except the types the activity type table marks as not needing a hospital — today the six Sales Development Activity types (BR-ACT-09), which are deliberately unattached.** Activities may optionally be linked to a Project and/or Opportunity to provide additional business context.
* **The list of types lives in a table (approved 2026-10-31, built 2026-11-30 to 2026-12-02):** the activity types, and what each one needs (counts as a visit, needs a next action, needs a hospital, Opportunity rule, Outcome/Learning), are rows of `activity_type_ref`, not lists in the code. BR-ACT-01, 02, 04, 05, 09, 10, 11, BR-OP-20 and BR-ACC-06 read their lists of types from it; see `docs/Activity-Type-Table-Implementation-Plan.md` (D1–D19). A rule that belongs to one type alone stays in the code under that type's fixed `code`, which is never renamed or deleted.
* **A switched-off type takes no new activity (D19, Basheer, 2026-12-02):** the server refuses a new activity of a type that is switched off in the table ("This activity type is no longer available."), on all four routes — Log Activity, a new lead's first activity, a stage or status change note, and closing a next action. Past activities of that type stay and still count.
* **Database Constraints:**
  * `account_id` — nullable; required for every `activity_type` the table marks as needing a hospital (all but the six BR-ACT-09 types), enforced by the trigger `trg_activity_account_required_fn`, constraint name `chk_activity_account_required` (see BR-ACT-03)
  * `project_id` — nullable (optional Project linkage)
  * `opportunity_id` — nullable (optional Opportunity linkage)
* **Classification Logic:**
  * Activities linked to an Opportunity contribute to pipeline velocity and forecast confidence scores.
  * Activities linked to a Project (with no Opportunity) are classified as "Project Engagement" activities.
  * Activities linked only to an Account (with no Project or Opportunity) are classified as "Account Scanning/Profiling" and do not contribute to forecast confidence scores.
  * Sales Development Activities (BR-ACT-09) are none of the above — no Account, no forecast contribution, no pipeline classification.
* **Constraint:** An Activity without an Account reference must be rejected at both the application layer and the database layer, unless the activity type's row in the table says it needs no hospital (the six BR-ACT-09 types today).

### BR-ACT-02: Manager Push (Logging)
*   **Rule:** Managers can log "Manager Notes" on any Opportunity. Managers here are Admin, General Manager, SBU Manager and Area Manager; no other role can choose Manager Note (Basheer, 2026-10-25; built 2026-10-31 — Log Activity hides it from other roles and `activity/service.py` refuses it with a 403). Manager Notes logged earlier by other roles stay (Activities can't be changed). Manager Note is one row of the activity type table (`code` `MANAGER_NOTE`, never renamed or deleted); the manager-only and privacy rules stay in the code under that code, not in the table.
*   **Visibility:** These are highlighted in the activity timeline and cannot be deleted or edited by the Sales Executive owner. A Manager Note is private (decided 2026-11-20, `docs/Manager-Note-Privacy-Implementation-Plan.md`; database rule, migration `0067`): it is seen only by the rep it is about (`user_id`), the manager who wrote it (`created_by`), Admin, the General Manager, the SBU Manager of the rep's SBU, and an Area Manager who is above the rep in the reporting line or who covers the customer's zone and is in the rep's SBU. This holds for notes linked to an Opportunity and for those that are not. The Split / assigned-Reminder carve-out does not apply to Manager Notes. The 5 Sep tier hide still applies: an Area Manager never sees a note about an SBU Manager, General Manager or Admin, and an SBU Manager never sees one about a General Manager or Admin. Comments on the note follow it. All other activity types keep their existing visibility.

### BR-ACT-03: Activity Account Constraint — Database Enforcement (amended BR-ACT-09, 2026-08-27)
* **Rule:** The Activity Account Requirement (BR-ACT-01) must be enforced at the database level in addition to application-layer validation.
* **Constraint:** `account_id` is nullable in the `activity` table physical schema (as of migration `0028`, down from blanket NOT NULL), but a database rule reinstates the same guarantee for every `activity_type` the activity type table marks as needing a hospital — all but the six BR-ACT-09 Sales Development Activity types (`CONFERENCE_EXPO`, `OEM_PRODUCT_TRAINING`, `CERTIFICATION`, `SALES_TRAINING`, `SEMINAR_TRADE_SHOW`, `OTHER_DEVELOPMENT`). Migration `0028` made it a `CHECK` constraint, `chk_activity_account_required`, with those six names written into it; migration `0070` (2 Dec 2026) replaced the CHECK with the trigger `trg_activity_account_required_fn`, which reads `activity_type_ref.needs_account` and raises the same constraint name. This, not the column's own nullability, is the authoritative database-level enforcement mechanism.
* **Nullability Summary:**

  | Column | Nullability | Purpose |
  | :--- | :--- | :--- |
  | `account_id` | NULLABLE, conditionally required via the `trg_activity_account_required_fn` trigger (`chk_activity_account_required`) | Mandatory for every Activity whose type needs a hospital — all but the six BR-ACT-09 types today. |
  | `project_id` | NULLABLE | Optional. Provides Project context when applicable. |
  | `opportunity_id` | NULLABLE | Optional. Provides Opportunity context when applicable. |

* **Purpose:** Ensures every customer-facing Activity record is always directly traceable to a customer Account. Database-level `CHECK` enforcement provides a safety net independent of application validation logic and API layer behaviour, while still permitting the six deliberately-unattached Sales Development Activity types (BR-ACT-09).

### BR-ACT-04: Mandatory Next Action Capture (PRD §4.3; exemption widened BR-ACT-09, 2026-08-27; widened again BR-ACT-10, 2026-08-27)
* **Rule:** Every logged Activity must capture a Next Action (free text),
  a Due Date, and an Owner, EXCEPT for the types whose row in the activity
  type table says "Needs a next action: No" — today `MANAGER_NOTE`, the six
  BR-ACT-09 Sales Development Activity types, and `RELATIONSHIP_SUPPORT`
  (BR-ACT-10). The interaction cannot be saved without these fields for any
  other activity_type.
* **Implementation:** Enforced in `ActivityService` (`_require_fields_for_type`,
  `activity/service.py`), which reads `needs_next_action` from
  `activity_type_ref` (the old schema-layer validator and its
  `NOT_CUSTOMER_FACING_TYPES` list were removed in steps 2–3 of the table build, 30 Nov–1 Dec 2026) and realized as a
  Reminder record auto-created in the
  same transaction as the Activity it belongs to (see ADR-023 — Reminders
  are Activity-linked, not a separate user-initiated entity in this flow).
  No Reminder is created when the exemption applies.
* **Owner default:** If no explicit owner is provided, the Next Action Owner
  defaults to the Activity's `user_id` (the person the interaction is
  logged against).
* **Scope / exemption:** Applies to all activity_type values EXCEPT those
  with "Needs a next action: No" in the table — today MANAGER_NOTE, the six
  BR-ACT-09 types, and RELATIONSHIP_SUPPORT
  (BR-ACT-10). A Manager Note is internal
  manager-to-rep guidance (BR-ACT-02), not a customer interaction — it
  carries no follow-up commitment to an account, so mandatory next-action
  capture does not apply to it. Sales Development Activities (BR-ACT-09)
  are the same shape of exception for the same reason — a conference or
  training entry isn't a customer interaction either. Relationship Support
  (BR-ACT-10) is exempt for a different reason: the logger has no standing
  access to the deal at all, so committing them to a follow-up on it doesn't
  fit — same conclusion, different cause.
* **Purpose:** Ensures every genuine customer interaction produces a
  trackable, assigned follow-up, closing the loop between activity logging
  and the Reminders/Tasks system (§7.2 of `docs/API-Catalog.md`), without
  forcing meaningless due dates onto internal notes or development
  activities.

### BR-ACT-05: Mandatory Closing Activity on Reminder Completion
* **Rule:** A Reminder ("Next Action") cannot be marked complete without
  documenting what was actually done to close it — an Activity Type, a Date,
  and Notes describing what happened are all required. Reopening a Reminder
  (marking it incomplete again) requires none of this.
* **Implementation:** Enforced at the Pydantic schema layer via a conditional
  validator (`ReminderUpdate`'s `activity_type`/`activity_date`/`notes` are
  required whenever `is_completed=True`), with the type checked in
  `ReminderService.patch_reminder` against the activity type table, and realized as a new Activity
  record created atomically with the completion, in `ReminderService.patch_reminder`.
  The new Activity inherits its `account_id`/`opportunity_id`/`project_id`
  from the Reminder's own (creating) Activity — same customer/deal thread —
  and is linked back via `Reminder.closing_activity_id` (distinct from
  `Reminder.activity_id`, which points to the Activity that *created* the
  Reminder, per BR-ACT-04). Only a type that "Needs a next action" can close
  one: `MANAGER_NOTE`, the six BR-ACT-09 Sales
  Development Activity types, and `RELATIONSHIP_SUPPORT` (BR-ACT-10) are not
  valid closing Activity Types (refused by `patch_reminder`, reading
  `needs_next_action` from the table) — none of them represent a customer
  interaction, so none can describe what closed a customer follow-up.
* **Scope:** Mirrors BR-ACT-04 in the opposite direction — that rule requires
  every logged Activity to produce a Next Action; this rule requires every
  completed Next Action to produce a closing Activity. Together they close
  the loop in both directions between Activities and Reminders.
* **Optional follow-up:** `ReminderUpdate` also accepts optional
  `next_action_text`/`next_action_due_date`/`next_action_owner_id`, for when
  closing one task surfaces another (e.g. the customer asks for a quote
  while you're calling to confirm the demo date). Unlike BR-ACT-04's own
  next action, this is genuinely optional — not every closure produces a
  new task, so nothing forces it. When provided, it reuses BR-ACT-04's exact
  mechanism (an Activity may optionally carry a Reminder), attached to the
  *closing* Activity rather than the original one, since it's a fresh
  commitment made now. `next_action_text` and `next_action_due_date` must be
  given together if given at all (validator-enforced); owner defaults to
  whoever closed the reminder, same default BR-ACT-04 uses.
* **Change agreed 2026-10-12, built on Dev 2026-10-15 (manual E2E passed 2026-10-18; on UAT 2026-10-25) — the follow-up becomes required.**
  Closing one's own next action on an Opportunity needs a new next action
  on that Opportunity. The only exception: the Opportunity is marked Won
  or Lost in the same step (a follow-up may still be added, e.g. chasing
  payment). Another next action still being open does not exempt it
  (Basheer, 2026-10-12 — the discussion note's second exception dropped).
  **Closing several at once (agreed 2026-10-19; built on Dev 2026-10-20, on UAT 2026-10-25):** a
  person with more than one open next action of their own on the same
  Opportunity may close any of them together, with one "what happened"
  and one follow-up — so the count can come down to one in a single
  save. Offered in the close form (Next Actions screen, the Opportunity
  page's Next Actions tab) and in Log Activity's close-it-first warning;
  the "Why this change?" pop-up still closes one (next-action rules plan
  D22; Basheer, 2026-10-19, after a UAT check found 12 Active
  Opportunities where one person had 2–5 open, mostly older ones never
  closed).
  Haroon via Basheer, 2026-10-12 (discussion note, question 4 and reading
  (i)). The same applies to a hospital-level next action, unless the
  visit produced a new Opportunity (BR-OP-21 gives it its own) — then
  that Opportunity's first activity is what closes the hospital next
  action, so the visit is recorded once (Basheer, 2026-10-16; next-action
  rules plan D20); and
  putting an Opportunity On Hold needs a next action due by its
  re-activation date (Basheer, 2026-10-12, questions 7 and 8). Until
  built, the optional wording above describes the app.
* **Purpose:** A "done" checkbox with no record of what happened is not
  useful for anyone reviewing the account/opportunity history later. The
  closing Activity is a normal Activity record — it appears in the Activity
  tab like any other logged interaction — and is additionally surfaced
  directly on the completed Reminder itself (Next Actions screen and the
  Opportunity Detail Next Actions tab), since duplicating the display costs
  nothing (same underlying record) but saves navigating away to find it.

### BR-ACT-06: Next Action Assignee Eligibility
* **Rule:** The Next Action Owner (BR-ACT-04) may be assigned to **any active user in the company**, regardless of SBU, zone, or reporting line — no eligibility restriction applies, unlike Split participants (BR-FIN-06) or Opportunity Owner reassignment.
* **Rationale:** A rep may need to hand a specific follow-up to someone entirely outside their own visibility scope (e.g. a cross-SBU specialist). The assignee does not need pre-existing visibility into the Opportunity to be assigned — the permanent RLS carve-out (`cabio_app_assigned_reminder()`, see `Opportunity-Access-Hierarchy-Technical-Design.md` §11 / `0011_rls_activity_document_reminder.py`) grants them visibility into that Opportunity *after* assignment, not before. Restricting the picker would silently break this workflow (confirmed as a live regression 2026-07-30 — see `active_progress.md`, Task 9 write-retest).
* **Implementation:** `GET /users?scope=all` bypasses all tier/SBU/zone filtering (`UserRepository.list_active`); used only by the Next Action assignee picker (`LogActivityModal.tsx`). Contrast with `scope=sbu` (Split picker, BR-FIN-06) and the default `scope=scoped` (Opportunity Owner picker, tier-visibility-restricted).

### BR-ACT-07: Document Visibility Follows Parent Context — No Cross-SBU Carve-Out
* **Rule:** A Document's practical visibility is gated by whichever parent context it's linked to (Account, Project, Opportunity, or Product), each already independently RLS-scoped on its own terms. There is **no** universal cross-SBU visibility carve-out for product-only documents (a Document with `opportunity_id IS NULL`, linked only to a Product).
* **Why this needed stating explicitly:** `document`'s own RLS policy (`0011_rls_activity_document_reminder.py`) technically allows a product-only document through unconditionally — but reaching it requires `GET /products/{product_id}/documents`, which gates on `product_exists(product_id)` first (`DocumentService.list_by_product`). That existence check queries the `product` table, which **is** SBU-restricted (`product_sbu_visibility`, BR/ADR from the `0012_rls_product.py` migration) — so a user outside the product's SBU gets a 404 before the document policy is ever evaluated. There is also no UI path to a product's documents other than Product Catalog → click into the product, and Product Catalog's own list is correctly SBU-filtered.
* **History:** the RLS build (2026-07-27) originally assumed product-only documents should be reachable across SBUs, so reps could answer a customer's question about the *other* SBU's equipment from its collateral. Investigated live 2026-07-30 during the manual write-retest (Basheer asked "how would a Critical Care rep even navigate to an Imaging product's documents, given Product Catalog itself is SBU-restricted?") and confirmed this intent was never actually reachable through any real UI/API path. **Decision: drop the cross-SBU intent, keep Product Catalog's own SBU restriction** — the security boundary Task 7 deliberately added takes precedence, and no code change was made to "fix" the 404.
* **Reference:** `0011_rls_activity_document_reminder.py` (document policy), `0012_rls_product.py` (product policy that this rule ultimately defers to).

### BR-ACT-08: Opportunity Document Upload — File Limits and Signed-URL Download Gating
* **Rule:** Opportunities support real file upload (not just Product Catalog's URL-only collateral links). Uploaded files are restricted to **PNG, JPEG, or PDF**, **4MB maximum**, enforced both client-side (immediate feedback) and server-side (`DocumentService.upload_document`, never trust the client alone). Download access is granted only through a short-lived signed URL (`GET /documents/{document_id}/download-url`, 5-minute expiry) — there is no other way to fetch a real upload's bytes.
* **Rationale:** File type/size limits confirmed by Basheer 2026-08-11 (tightened from an originally-proposed JPEG/PNG/HEIC + 10MB) — small enough to keep well within Supabase Storage's free-tier 1GB-per-project allocation across Dev/UAT, and restrictive enough that a rejected upload (e.g. a HEIC photo straight off an iPhone, a real case given the camera-capture flow) fails clearly rather than silently. The signed-URL indirection is what keeps Storage's own bucket-level access in sync with the `Document` row's RLS visibility (BR-ACT-07) without a second, parallel access policy to maintain — a user who can't see the row gets the same 404 any other RLS-protected read would give, before Storage is ever asked for a URL.
* **Implementation:** `app/core/storage.py` wraps Supabase Storage's REST API (private `documents` bucket, `SUPABASE_SERVICE_ROLE_KEY`) — upload and delete are proxied through the backend, never direct-to-storage from the frontend, consistent with this codebase's "backend brokers every write" pattern. `DocumentService.delete_document` deletes the Storage object before the DB row (storage-delete-fails-safe: the DB row survives and the orphan is visible/retryable). Documents with an external `storage_path` (Product Catalog's URL-only collateral links, `http(s)://...`) are a distinct case — they have no real Storage object, so both the signed-URL endpoint and delete skip the Storage call entirely for these.
* **Reference:** `docs/Opportunity-Document-Upload-Implementation-Plan.md`.

### BR-ACT-09: Sales Development Activities — Unattached Capability-Building Log
* **Rule:** Six additional `activity_type` values exist for logging
  capability-building activity with no hospital/deal attached: `CONFERENCE_EXPO`
  ("Conference/Expo"), `OEM_PRODUCT_TRAINING` ("OEM/Product Training"),
  `CERTIFICATION` ("Certification"), `SALES_TRAINING` ("Sales Training"),
  `SEMINAR_TRADE_SHOW` ("Seminar/Trade Show"), and `OTHER_DEVELOPMENT` ("Other
  Development"). Unlike every other Activity type, these do not require an
  Account (BR-ACT-01 exception) and do not require a Next Action (BR-ACT-04
  exemption); they are also not a valid closing Activity Type for a Reminder
  (BR-ACT-05 exclusion). Since 2 Dec 2026 these are the answers in their six
  rows of the activity type table (Needs a hospital: No; Needs a next action:
  No; Outcome/Learning must be filled in: Yes), not a list in the code.
  `OTHER_DEVELOPMENT`'s extra Description requirement stays in the code under
  its fixed `code`.
* **Required field:** `outcome_notes` — a distinct free-text field from the
  general-purpose `notes`, required for all six types, capturing what the rep
  actually got out of the activity. This is deliberate: it's the one thing
  that keeps a logged entry meaningful rather than a rubber stamp, without
  imposing attendance/roster proof (out of scope, see exclusions below).
* **`OTHER_DEVELOPMENT` additionally requires `notes`.** The other five types
  name themselves — "Certification" already says what happened. The catch-all
  type carries no such information on its own, so its general-purpose
  description field is required too (the other five leave it optional).
* **The optional Account field is generic, not type-scoped — use judgment.**
  All six types can optionally carry an Account, but for most of them (Sales
  Training, Certification, Other Development) there's rarely a real reason
  to — these are about the rep's own capability, not a specific hospital.
  `OEM_PRODUCT_TRAINING`/`CONFERENCE_EXPO`/`SEMINAR_TRADE_SHOW` are more likely
  to have a genuine account link (e.g. a vendor training held on-site at a
  hospital). The system doesn't restrict which types may carry an account —
  it's on the rep to attach one only when it's actually meaningful, not a
  designed "training delivered to a hospital" feature.
* **Database enforcement:** `account_id` nullability + `chk_activity_account_required`
  (BR-ACT-03), migration `0028`. No RLS policy change — `activity_tier_visibility`
  already branches only on `opportunity_id IS NULL`, not `account_id`, so these
  unattached entries fall into the same already-open visibility bucket as any
  other `opportunity_id IS NULL` activity. That's a pre-existing gap, not one
  this rule introduces or closes — tracked separately in `docs/Backlog.md`'s
  "Activity log privacy hole" entry.
* **Reporting:** included in the Insights Dashboard's `RepActivityLevelResponse`
  activity count (decided with Haroon 2026-08-27) and appears automatically in
  the Daily Activity Report (which queries by date/user, not by Account). Not
  shown on any Account/Opportunity page, since they're deliberately unattached.
  A separate annual target/attainment KPI for this data is tracked as its own
  future item (`docs/Backlog.md`'s "Annual Development-Activity KPI" entry),
  not part of this rule.
* **Deliberately excluded:** an hours/duration field (would frame this as a
  productivity tracker, the opposite of the intent), any link to HR
  attendance/leave/payroll, and any automatic link between a logged Conference
  entry and Leads it produces — a Lead's `lead_source` can be tagged
  "Conference" independently, but that's a separate, unlinked mechanism, not
  attribution reporting.
* **Reference:** `docs/Sales-Development-Activities-Implementation-Plan.md`,
  `docs/Discussion-Sales-Development-Activities-2026-08.md`.

### BR-ACT-10: Relationship-Support Activity — Narrow Cross-SBU Logging Carve-Out
* **Rule:** A new `RELATIONSHIP_SUPPORT` `activity_type` lets someone with no
  standing access to an Opportunity — outside its owner/split/tier-visibility
  route entirely, regardless of SBU or zone — log a short note against it
  documenting informal help they gave (an introduction, a call to a contact),
  without any change to the deal's ownership, split, or revenue attribution.
  It is the informal counterpart to Referral Credit (BR-FIN-07): Referral
  Credit is for someone who originated the lead; Relationship Support is for
  someone who helped along the way without originating anything. Requires an
  Account (BR-ACT-01, no exemption) **and** an Opportunity — unlike every
  other activity type, `opportunity_id` is mandatory here, since without it
  this would just be an ordinary Account-level note, which any other
  activity type already covers. `notes` is also required (unlike most
  types, where it's optional) — same reasoning as `OTHER_DEVELOPMENT`'s
  requirement (BR-ACT-09): without a description, the entry is a name
  attached to someone else's deal with no record of what was actually done.
* **Opportunity check from the activity type table (agreed 2026-12-01; built,
  `4f8d17e`; manual E2E passed on Dev 2 Dec):** the server refuses any activity type whose
  table answer is "Opportunity must be chosen" when no Opportunity is given,
  on logging an activity and on closing a next action that has none.
  Relationship Support is the only such type today
  (`docs/Activity-Type-Table-Implementation-Plan.md` D18).
* **Exempt from BR-ACT-04/BR-ACT-05** (its row says "Needs a next action:
  No", same mechanism as `MANAGER_NOTE`/BR-ACT-09): no mandatory Next Action, not a
  valid Reminder-closing activity type — the logger has no standing access
  to the deal, so neither promising nor completing a follow-up on it fits.
* **Database/RLS mechanism (migration `0029`):** two `SECURITY DEFINER`
  functions, narrow and read-only, mirroring the existing
  `cabio_app_has_split()`/`cabio_app_assigned_reminder()` pattern:
  - `cabio_app_opportunity_in_account(opportunity_id, account_id)` — write
    path. `ActivityService.log_activity` accepts an `opportunity_id` if
    *either* the caller's own RLS-scoped `opportunity_exists()` check passes
    (the normal case) *or* this function confirms the Opportunity genuinely
    belongs to the given Account (the cross-SBU case) — an OR, not a
    replacement of the normal check.
  - `cabio_app_account_opportunities(account_id)` — the lookup behind the
    "Related Opportunity" picker (`GET /accounts/{account_id}/opportunities/lookup`,
    `OpportunityLookup` schema — deliberately not `OpportunityNested`, to
    keep this response shape visibly distinct from a fully-authorized
    Opportunity reference). Returns `id`+`name` only, across every SBU/zone,
    for any authenticated caller — **the frontend only calls this when
    Activity Type = Relationship Support is selected, but that gating is a
    UI convention, not a backend enforcement mechanism; the function itself
    carries no such restriction.** Same narrow, name-only widening as
    `GET /users?scope=all` (BR-ACT-06), not a blanket Opportunity visibility
    grant — no value/stage/owner/financials are exposed, and the caller
    still cannot open the Opportunity itself.
  - `activity_tier_visibility` gains `OR user_id = cabio_app_uid()` — without
    it, the cross-SBU logger's own just-written row would be invisible to
    them on read-back, since the policy otherwise still filters through
    `opportunity`'s own tier-visibility.
* **Consistent with ADR-037/BR-FIN-06's "SBU is an RLS security boundary"
  stance** — this is a conscious, scoped exception (one fact — did this
  Opportunity get informal help — visible to exactly the person who logged
  it and whoever can already see the Opportunity), not a reversal of that
  boundary.
* **Reference:** `docs/Referral-Credit-And-Relationship-Support-Implementation-Plan.md`,
  `docs/Discussion-SplitParticipant-SBU-Scope.md` (v6, §3.3).

### BR-ACT-11: An Open Next Action Must Be Closed Before a New Activity (agreed 2026-10-12, built 2026-10-15)
* **Rule:** While a person has an open next action of their own on an
  Opportunity, they cannot log a fresh activity on it; they close that
  next action instead (BR-ACT-05), in the same Log Activity form, on every
  screen. Only next actions assigned to that person count: Haroon's open
  reminder on an Opportunity doesn't stop Fazal logging there.
* **Unchanged:** activities with no Opportunity (hospital-level work); the
  types that never need a next action (the table's "Needs a next action:
  No" rows); a
  stage-change note under BR-OP-22.
* **Rationale:** Haroon, 2026-10-12, chose the strict version (C) in
  `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md`
  section 4b; Basheer, 2026-10-12, own next actions only (question 2).
  Known cost: an unplanned visit while a planned call is still open is
  recorded by closing the call.
* **Enforcement:** built on Dev, manual E2E passed 2026-10-18; on UAT
  2026-10-25 — see `docs/Next-Action-Rules-Implementation-Plan.md` and
  `docs/Business-Rule-Implementation-Matrix.md`.

### BR-ACT-12: Who Sees Which Training Video (agreed 2026-12-25, built 2026-12-26, on UAT since 2026-12-27)
* **Rule:** What a person sees on the Videos tab of the "How do I…?" page
  (called "Training Videos" until 2027-01) depends on their role. Sales Staff
  see the videos for everyone. Area Managers and SBU Managers also see the
  managers' videos. The General Manager and Admin see every video, including
  those for the General Manager only. A Marketing User gets the page but no
  Videos tab and no videos. An inactive login or an unknown role sees
  nothing.
* **Enforcement:** the server limits the list, and Supabase checks the
  role again before sending a video; the app makes no shareable link.
* **Plan:** `docs/Training-Videos-Page-Implementation-Plan.md` (D3, D4, D7,
  D11, D13).

---

# 7. Audit & History Rules

### BR-AUD-01: Business Auditability
* **Rule:** The system must maintain an audit trail for all business-critical entity changes.
* **Examples:** Opportunities, Contributor Splits, Target Plans, Coverage Plans, and Projects.
* **Constraint:** Users must be able to identify who made a change and when the change occurred.
* **Constraint:** Audit history must not be editable through standard application workflows.
* **Implementation (ADR-017):** `audit_log_row_change()` triggers currently cover `account`,
  `user_profile`, `product`, `opportunity` (0030), plus `stakeholder`, `opportunity_item`, and
  `split` (0041, Audit-Trail-Extension-Implementation-Plan.md). `opportunity_item`/`split` edits
  route through `OpportunityRepository.replace_items`/`replace_splits`, which now UPDATE an
  existing row in place when its id (items) or `(opportunity_id, user_id)` (splits) matches — a
  save that predates this fix, or a row a caller genuinely removes from the list, still shows as
  a DELETE, which is correct (a real removal), not a defect. `target_plan`'s and Project's own
  audit coverage remain unbuilt, tracked separately until those features exist.

---

# 8. Unresolved Logic (Needs Discussion)
1.  **Split Approval:** Does a cross-SBU split require approval from both SBU managers?
2.  **Tender Timeline:** If a Project (Tender) bid deadline is missed, does the system automatically mark all linked Opportunities as "Lost"?

---

# 9. Reporting Rules

### BR-REP-01: Sales Loss Report (built 2026-11-26; manual E2E passed on Dev 2026-11-28, 38 of 38)
* **Lists:** every Lost Opportunity, with or without a product line.
* **Who sees what:** as on the other reports — a rep sees their own, an Area Manager their own and their team's, SBU Manager, General Manager and Admin everyone's in their reach.
* **Period:** by closed date: This Month, This Quarter (shown first) or All Time. A Lost Opportunity with no closed date shows only under All Time.
* **Value:** the total of its product lines, leaving out trade-ins; with no product line, its indicative value. With neither, or only trade-in lines, "—". A summary adds only the known values, and shows "—" if there are none.
* **Competitor:** competitor and competing product show only for "Competitor Won". "By Competitor" lists only named competitors and treats differences in capitals and spaces as one name. It shows the most used spelling (on a tie, the one on the newest loss).
* **Filters:** a zone includes the zones under it. The Owner box also lists deactivated owners.
* **Reference:** `docs/Sales-Loss-Report-Implementation-Plan.md` (D1–D21).

---

# Appendix A: Reference Data

## Lead Source Values

Lead Source values are managed in the **LeadSource master entity** (`lead_source` table) and are configurable by an administrator. The following values must be seeded on initial system setup:

| Value | Description |
| :--- | :--- |
| `COVERAGE_PLAN` | Opportunity originated from a strategic Coverage Plan account entry |
| `REFERRAL` | Referred by a doctor, partner, or professional associate |
| `EXISTING_CUSTOMER` | Originated from an existing installed base or account relationship |
| `TENDER` | Government or institutional tender / procurement program |
| `OEM_REFERRAL` | Referred by an Original Equipment Manufacturer (OEM / principal) |
| `WEBSITE` | Inbound enquiry via website or digital channel |
| `COLD_CALL` | Proactive outreach to a new prospect with no prior relationship |
| `WALK_IN` | Walk-in customer or direct in-person contact initiated by the customer |
| `OTHER` | Uncategorised or unlisted source |

> **Note:** `COVERAGE_PLAN` must be used for Coverage Plan-originated Opportunities. A direct FK from Opportunity to Coverage Plan Entry is not implemented in Phase 1 (ADR-020).

> **IndiaMART leads (confirmed by Basheer 2026-09-17):** IndiaMART credits
> Cabio for a buylead only if it's answered within 4 hours, and it asks Cabio
> to log engagement statuses on IndiaMART's own site. Both are **Marketing's
> manual job on IndiaMART's platform**. Sales OS pushes nothing back to
> IndiaMART and has no urgent-notification tier for IndiaMART leads (the
> earlier `URGENT_LEAD_SOURCE_NAMES` logic was retired when Lead Management
> shipped, 2026-09-02). Marketing's visibility into what reps did with a lead
> comes from Lead Follow-up Comments on `marketing_lead`.

## Hold Reason Values

The system shall support the following Hold Reason values:

* CUSTOMER_DELAY
* BUDGET_PENDING
* PROCUREMENT_DELAY
* REGULATORY_APPROVAL_PENDING
* COMPETITOR_EVALUATION
* INTERNAL_RESOURCE_CONSTRAINT
* OTHER

## Loss Reason Values

The system shall support the following Loss Reason values:

* PRICE
* COMPETITOR_WON
* BUDGET_CANCELLED
* REQUIREMENT_CHANGED
* TECHNICAL_MISMATCH
* TIMING_DELAY
* NO_DECISION
* OTHER
