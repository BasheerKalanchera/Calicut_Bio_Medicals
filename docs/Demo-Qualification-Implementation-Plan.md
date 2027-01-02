# Demo Qualification — Implementation Plan

**Status:** Approved 2026-11-30 (Basheer; N1–N12, with D1–D16 from the paper); replanned 2026-12-05 (N17–N22, Build's four step-1 gaps, Q-H1 and Adoption first; Basheer). Migration number: next free one when built (0078 as of 26 Dec).
**Traceability rows:** 6.1 "Demo outcome tracking + demo-to-sale
conversion" (Partial; signed, the outcome half). The demo-to-sale
conversion report (6.1, Not started) is its own plan (N8). The checklist, the manager's
approval, the GM's urgent override and the rule switches are beyond the
signed scope (paper section 2, D10).
**Design / discussion:** `docs/Discussion-Demo-Qualification-2026-11.md`
(D1–D16, Basheer 9–30 Nov). Sister plan, not yet written: Stage Moves and
Stage-Limit Alerts (BR-OP-06), which adds its own switch to the screen
this plan builds (D16).

## Decisions

From the discussion paper (already decided):
- D1–D8, D10, D11 as written in the paper, section 3 — Basheer, 2026-11-09/10/14
- Checklist questions worked out by Basheer with Haroon and Pranav (D12) — Basheer, 2026-11-30
- The GM can override for urgent demos (D13; details below) — Basheer, 2026-11-30
- One settings screen, per SBU, set by Admin and GM; a switch changes only what reps are asked or warned about, recording always runs (D14, D15) — Basheer, 2026-11-30
- Switches planned with the demo checklist and the stage-limit alerts (D16) — Basheer, 2026-11-30

New for this plan:
- N1. The checklist questions are a list Admin and GM edit on screen (per SBU: question, answer type yes/no / choice / text, required or not, order), so the final questions from Haroon and Pranav go in without a build. Answers are saved with the question's wording at the time, so a later edit never changes an old answer. Lighter alternative, not chosen: the questions fixed in the code, each change a small build — Basheer, 2026-11-30
- N2. Who approves: the Opportunity owner's own manager (as the Fast-Track approver today, BR-OP-14), or any General Manager when that manager is away. The approver gets a bell notification; the rep gets one on approve or reject. A reject needs a reason and sends the Opportunity back to fill in or change the checklist — Basheer, 2026-11-30
- N3. Where managers find waiting demos: a "Demos to approve" list on My Work for anyone who has one waiting, plus the bell. No separate screen — Basheer, 2026-11-30
- N4. GM urgent override (D13): the GM approves straight away, without waiting for the manager; the checklist is still filled in (it is what makes the demo "qualified"); a reason is required; the owner's manager is notified. It is a new, separate action, not the existing Fast-Track (Fast-Track skips the demo altogether) — Basheer, 2026-11-30
- N5. Which demos need approval (Q-L1; Basheer's idea, 30 Nov): a tick box on each product in Product Catalog, "Needs customer qualification before a demo", set by Admin and GM in the Add Product and Edit Product pop-ups. An Opportunity needs the checklist and approval when any of its products is ticked and the feature is on. Products start unticked; Admin or GM ticks the machines before switching on — Basheer, 2026-11-30
- N6. The demo outcome (D4) is a new field on the Opportunity: Positive / Needs follow-up / Negative, plus a short note. Required, with the demo end date, to move past Demo once the feature is on (the end date decides the quarter, D5); optional and still recordable when off — Basheer, 2026-11-30
- N7. Switch-on day (D3, D8): Opportunities at Qualified need the checklist and approval before moving to Demo; those already at Demo whose demo hasn't ended can't move past Demo until their checklist is approved; those whose demo has already ended are left as they are and never count as qualified demos — Basheer, 2026-11-30
- N8. The demo-to-sale report is its own plan, after this one (Backlog "Demo-to-sale conversion report"). This plan records what it will need: the demo outcome and end date, and which demos were approved — Basheer, 2026-11-30
- N9. The Configuration screen (Administration menu, Admin and GM) is where anything in Cabio Sales OS is made configurable, not only demos: features are built switched off and turned on when the sales team is ready, and the screen sets how and when each is turned on. The general direction is ADR-038. This plan builds the screen with its first feature, "Demo qualification"; the Stage-Limit Alerts plan adds the next. Each change is recorded (who, when, what) in the Audit Log — Basheer, 2026-11-30
- N10. Built and tested on Dev with the feature off; reaches UAT, still off, only once the adoption gate opens (N20); Admin or GM turns it on when Haroon's team is ready — Basheer, 2026-11-30, revised 2026-12-05
- N11. How a feature is turned on (N9's "how"): each feature on the screen says whether it applies to the whole company or to chosen business units, and the screen offers only that. Demo qualification: the whole company, because N5's tick box already picks the machines. Stage-limit alerts: chosen business units (D15) — Basheer, 2026-11-30
- N12. When a feature is turned on (N9's "when"): besides on and off, Admin or GM can set a date it turns on by itself, for example from 1 January, shown on the screen as "Turns on 1 Jan". Lighter alternative, not chosen: on and off only, switched by hand on the day — Basheer, 2026-11-30. **Shape changed by N17:** one "On from" date in place of a switch plus a date
- N13. Switch-on day, an Opportunity at Demo with no demo end date counts as "not ended" (N7): checklist and approval before it moves past Demo. Found writing the E2E plan (Q1): 6 of 8 open at Demo on Dev have no end date — Basheer, 2026-11-30
- N14. A demo that ended before switch-on is left as it is (N7): no checklist, and no demo outcome needed to move past Demo (E2E plan Q2) — Basheer, 2026-11-30
- N15. The demo outcome (N6) is needed only when the Opportunity has a ticked product. A customer who hasn't chosen a machine still has one listed (a product is required to reach Qualified today), so the rep lists the machines to be shown. A ticked product added to an Opportunity already at Demo blocks it from moving past Demo until its checklist is approved, as on switch-on day, so swapping products can't skip the check (E2E plan Q3) — Basheer, 2026-11-30
- N16. An Opportunity created straight at Demo for a ticked product (New Opportunity pop-up, or converting a marketing lead) saves: the checklist is filled in the pop-up and sent for approval on save; it can't move past Demo until the manager approves or the GM uses the urgent override (N4), and it doesn't count as a qualified demo until then. Not chosen: refusing it with "create it at Qualified first" (more steps for the same result) (E2E plan Q4) — Basheer, 2026-11-30

Replan, from Build's step-1 gaps (1 Dec) and its 5 Dec note:
- N17. One "On from [date]" per feature replaces the on/off switch and the turn-on date (Build's gap 1). Blank means off; turning it on today fills in today; a future date shows "Turns on 1 Jan"; past dates are refused on screen. That date is the switch-on day N7, N13 and N14 count from, so the plan and the record can't disagree. Not chosen: keep the switch and the date and store the switch-on day separately — Basheer, 2026-12-05
- N18. Turned off and on again: the latest "On from" date counts as the switch-on day (Build's gap 2). Example (made up): on 1 Jan, off 10 Jan, on 1 Feb; Fahad's demo that ended 20 Jan, while it was off, is left as it is. Not chosen: the first date counts — Basheer, 2026-12-05
- N19. The build doesn't wait for the final checklist questions (Q-H1, Pranav): built with the paper's seven draft questions as placeholders (section 5), replaced on screen (N1) before the feature is turned on — Basheer, 2026-12-05
- N20. Parked, not built: no work on new features until adoption and data quality go up (Backlog "Adoption first"). Replaces "built on Dev now, switched off" (2026-12-05). When it resumes, the plan review's open points come first (Progress-Archive 2026-12, 20 Dec, trial 2) — Basheer, 2027-01-02
- N21. An Opportunity created at Clinical Evaluation or later (D6) fills in the checklist with no approval; its card shows "Recorded" and it does **not** count as a qualified demo, so entering an Opportunity late can't skip approval (Build's gap 3) — Basheer, 2026-12-05
- N22. The record shows who actually approved or rejected, apart from who was asked: Fazal away, Haroon approves, the card and record say Haroon (Build's gap 4). Each saved answer also links to its question, besides keeping the wording of the day (build detail, nothing on screen) — Basheer, 2026-12-05

## Figures and sources

- Stage order Lead → Qualified → Demo → Clinical Evaluation → Negotiation → Order — `opportunity/validators.py:25-31`, read 2026-11-30
- Today's Qualified → Demo check: only a demo start date, waived for Repeat Order and Fast-Track — `validators.py:91-95`, read 2026-11-30
- Demo outcome not stored or checked today — `validators.py:97-99`; Traceability row 6.1, read 2026-11-30
- Fast-Track approver: the owner's own Area Manager, or any General Manager — Business-Rules BR-OP-14, read 2026-11-30
- No settings, checklist or rule-switch table exists — `docs/Physical-Schema.sql`, searched 2026-11-30
- Administration menu today: Product Catalog, User Directory, Territory Map, Audit Log, Rate Customers, Brand Target Tracking — `DemoApp.tsx:107-116`, read 2026-11-30
- Existing approval pattern (pending, approved, rejected, approved by) — target plans, `planning/models.py:28-50`, read 2026-11-30
- Imaging's heavy machines, PNDT approval, the vendor's application engineer — Basheer, 2026-11-30 (D15)
- The draft checklist's seven items — paper section 5 (Claude, web search, 9 Nov)
- Example names Fahad (Sales Staff, Imaging, manager Fazal) and Haroon Sidheeq (General Manager) — Dev query, 2026-11-30

## 1. In plain terms

Before a demo of a product ticked in Product Catalog as "Needs customer
qualification before a demo" (for example a heavy Imaging machine), the
rep fills in a short checklist about the
customer on the Opportunity, while it is at Qualified. The checklist asks
about budget, who signs off, when they expect to order, and so on. The
final questions come from Basheer, Haroon and Pranav. The rep then sends
it to their manager. For example, Fahad sends it to Fazal. The manager
approves or rejects it, and a rejection needs a reason. Only after
approval can the Opportunity move to Demo. If a demo is urgent, the GM can
approve it at once, with a reason, and the manager is told.

After the demo, the rep must record how it went (Positive, Needs
follow-up or Negative, with a note) before the Opportunity moves on.
Approved demos count as "qualified demos" on Target vs Actuals, in the
quarter the demo ended, for the Opportunity's owner.

A new Administration screen, "Configuration", lets Admin and GM turn this
on or off. It is the first feature on a screen meant to hold every
setting in the app that can be turned on, off or set differently
(ADR-038). While it is off, nothing is asked of reps; the app still
records the demo outcome whenever someone enters one. The demo-to-sale
report is a separate plan.

Repeat orders and Fast-Tracked Opportunities have no demo, so they skip
the checklist, as they skip the demo date today. Opportunities created at
Clinical Evaluation or later get the checklist when they are created, with
no approval (D6).

Built on Dev with the feature off; reaches UAT with the next normal move,
still off, until Admin or GM turns it on.

### On a phone

- Opportunity, new "Demo checklist" card: one question per row, the answer
  below it, full width; a status line (Not started / Waiting for Fazal /
  Approved by Fazal on 2 Dec / Rejected: reason); "Send for approval" at
  the bottom. The approver sees "Approve" and "Reject" there instead.
- Demo outcome: three choice buttons stacked, the note below.
- My Work, "Demos to approve": one block per Opportunity: name (hospital),
  rep, demo date, "Open".
- Configuration: one block per feature: its name, a line on what it
  does, and its "On from" date, blank when off (or one per business
  unit, N11; N17).
- Checklist question editor: one block per question (wording, answer
  type, required, up/down arrows).
- Product Catalog, Add and Edit Product: the new tick box on its own row.

## 2. Build order

1. Database: feature switches, the product tick box, checklist questions, checklist answers and
   approval, demo outcome fields. Basheer runs `alembic upgrade head`
   himself (command given at the time). Physical-Schema regenerated.
   Checkpoint commit. Nothing changes on screen.
2. Configuration screen, checklist question editor and the Product Catalog tick box (Admin, GM).
   Checkpoint commit. Switches exist but nothing reads them yet.
3. Checklist card, send for approval, approve or reject, GM urgent
   override, bell notifications, "Demos to approve" on My Work; the
   Qualified → Demo check reads the switch and the tick box. Checkpoint
   commit. With the feature switched on in Dev, demos of ticked products
   need approval from here.
4. Demo outcome field and its check past Demo. Checkpoint commit.
5. "Qualified demos" column on Target vs Actuals. Checkpoint commit.
6. Pre-E2E review and manual E2E (test plan written before the build).

## 3. What could be affected

- (a) Screens that save or move an Opportunity's stage: New Opportunity
  pop-up, Opportunity Edit, the pipeline board's drag between stages,
  marketing lead convert. Each is checked with the switch on and off.
- (b) Reports that open those screens with a filter: Pipeline Report and
  Stagnant Opportunities drill-downs open Opportunities but don't save
  them. They are checked to still open.
- (c) Target vs Actuals, Quarter and Year views (new column); My Work
  (new list); the bell (new notification types).

## 4. Not in this plan (with reasons)

- Stage-limit alerts and recording every stage move: the sister plan
  (D16).
- The demo-to-sale report (N8): its own plan.
- Moving today's fixed settings onto the Configuration screen: each its
  own plan (ADR-038).
- A "Repeat orders" filter (paper P1): its own Backlog entry if approved.
- Changes to Fast-Track (BR-OP-14): it skips the demo, so no demo money is
  spent (paper section 7).

## 5. Business rules and records to update

- Business-Rules: a new rule for the checklist and approval, the GM urgent
  override and the switch; BR-OP-01's Demo → Clinical Evaluation gate
  (outcome required when on); BR-OP-13 (D7's Repeat Order check).
- Traceability row 6.1 (both) when built and the E2E passes; beyond-
  contract list for the checklist, approval and switches.
- Discussion paper: status points to this plan.

## 6. Technical addendum

- New tables (names checked against `docs/Physical-Schema.sql` at the
  build): `feature_switch` (feature_code, scope COMPANY / SBU, sbu_id empty
  for a company-wide switch, on_from date, empty = off, for N12/N17;
  the feature is on when on_from ≤ today; audit columns; ADR-038); `product.needs_demo_qualification`
  (boolean, default false; Add/Edit Product pop-ups in
  `ProductCatalogScreen.tsx`, `:703`, `:926`);
  `demo_checklist_question` (sbu_id, wording, answer_type, choices,
  is_required, display_order, is_active); `demo_checklist` (opportunity_id,
  status DRAFT / PENDING_APPROVAL / APPROVED / REJECTED / RECORDED (N21),
  approver_id (who was asked), decided_by_id (who decided, N22),
  decided_at, reject_reason, is_urgent_override, override_reason);
  `demo_checklist_answer` (checklist_id, question_id, question_wording,
  answer; N22). Qualified demos count APPROVED only.
- Opportunity: `demo_outcome` (POSITIVE / FOLLOW_UP / NEGATIVE),
  `demo_outcome_note`.
- Gate: `validators.py` Qualified → Demo and Demo → Clinical Evaluation
  read the switch and whether any of the Opportunity's products is
  ticked, both passed in by `service.py`; waived for
  `REPEAT_ORDER` and gate override as today. D7: refuse switching to
  Repeat Order while a demo date is set without an approved checklist.
  One rule covers N7, N13, N15 and N16: Demo → Clinical Evaluation is
  refused while the switch is on, a product is ticked and the checklist
  is not approved, unless the demo ended before switch-on (N14).
- Approver check reuses BR-OP-14's manager lookup (`user_profile.manager_id`,
  General Manager path).
- Notifications: new types on the existing bell; mirror the target plan
  approval's recipients.
- Qualified demos: Target vs Actuals service (`planning/service.py:982`,
  `:1182`) counts approved checklists whose Opportunity's
  `demo_end_date` falls in the quarter, credited to the owner.
