# Backlog

Deferred/parked work and undecided product questions — not scheduled, not
part of the current task. See `.claude/session-handover-plan.md` and `-build.md` for what's
actively being worked on right now. Items here move out once picked up
(into the active task) or once formally decided (into the relevant
authoritative doc — ADR, Business-Rules, a standards doc — per CLAUDE.md's
Session Handoff rule).

## Adoption first — training held 23 and 24 Dec, new features to UAT only after usage rises (Basheer, 2026-12-01)

**No work on new features (Basheer, 2027-01-02)** until adoption of the
current features and data quality go up. Before this, only the UAT move
waited. "Usage has gone up" is defined in the training plan, D13; what
counts as better data quality is not decided yet. The "How do I…?" page,
already part-built, is still finished on Dev, because it helps adoption
(Basheer, 2027-01-02).

The Cabio leadership team felt the sales team was not using the features
already on UAT. The usage check of 1 Dec (UAT database count since 25 Oct
plus the 24 Nov–1 Dec server log; archive 2026-12-01) confirmed it: the
app is used daily as a visit diary; planning, manager reviews and the
reports are used by Haroon or nobody. Decided (Basheer, 2026-12-01):
building continues until 10 Dec; training runs from 11 Dec (the team is
busy until 10 Dec, Haroon) — moved to from 14 Dec, tentative, as the team
is busy a few more days (Basheer after speaking to Haroon, 2026-12-11;
training plan D15), and held in two meetings, Bangalore 23 Dec and
Kozhikode 24 Dec (training plan D17, D22); the UAT-move gate is in
`docs/Deployment-Topology.md` "UAT moves wait for adoption". Weekly from
now on (Basheer, 2026-12-01): the same usage check (7-day server log,
database count, open next-action piles per person), compared in the
Progress-Archive with the 1 Dec baseline; last run 15 Dec; each run needs a
new temporary Render key. Training mode, content per role and how much
usage counts as "gone up": decided 8 Dec, in
`docs/Team-Training-December-Implementation-Plan.md` (D2, D3, D9, D13;
Approved). Training content includes clearing each person's
overdue next actions (Basheer, 2026-12-02): the overdue paper's questions
(`docs/Discussion-Overdue-Next-Actions-2026-11.md`) were taken up with the
training, not ahead of it — Q1–Q3 and Q5 settled 10 Dec (paper section 6),
Q4 (visit
compliance) is built: `docs/My-Work-Redesign-Implementation-Plan.md`.

## Due today is not overdue (Basheer, 2026-12-08)

Decided (Basheer, 2026-12-08, overdue paper Q5): a next action due today
is not overdue; it must be done that day, or it becomes overdue the next
day. The app today counts it as overdue (due on or before the end of
today, India time): My Work's Overdue list and customers box (My Work
redesign D19), the Insights
Overdue tab and Hand Over Work's count (checked 8 Dec; the UAT
data-quality check doesn't count overdue) (`backend/app/domains/reporting/service.py:480`,
`backend/app/domains/organization/service.py:36`); My Work shows such an
item as 0 days overdue (Basheer, 2026-12-08). Not changed for now:
minor; build it only if Haroon's team asks (Basheer, 2026-12-08). If
built: count from the next day, and add a Business-Rules rule for what
"overdue" means. Meanwhile the training says "0 days overdue" means due
today.

## Waiting on people

One line per question someone outside the team must answer: who, when
asked, what, and where the detail lives. The detail stays in that doc;
this is the single list to call from. When answered, record the answer in
its home doc and delete the line. The tidy-up sweep (check 8) asks Basheer
about any line older than 14 days (Basheer, 2026-10-16).

- **Latheef Bhai** (sent 2027-01-02) — four questions on
  commission paid on a sale: who receives it, who approves it and any
  limit, when it is known, and how it affects the rep's incentive. Detail:
  "Commission paid on a sale" below.
- **Haroon** (to ask; not sent yet, 2026-12-11) — should the app make
  Lead Source compulsory when a Lead is first added? Today the "+ Lead"
  form lets a rep leave it blank, and the app insists only at the move to
  Qualified (UAT `QuickLeadModal.tsx:560`, `validators.py:77`); Marketing's
  lead form already requires it. Meanwhile training tells reps to fill it
  in at Lead (Opportunity journey diagram, Lead card). A yes is an app
  change — after the adoption training, per "Adoption first" (Basheer,
  2026-12-11).
- **Haroon** (sent 2026-11-28, leadership WhatsApp group) — his new price
  sheet with probe sets is not final: how product variations are named
  (especially the SonoScape ultrasound machine variations) and priced is
  still not settled (Basheer, 2026-12-02). Only once it is settled does
  the final sheet come, and the product catalog is updated from it. Within
  it, 5 questions (what happens to the 14 current SonoScape machines, X3,
  the duplicate E1 EXP row, the P9 elite price, the probes as
  accessories). Then the final sheet's Dev trial, then UAT with Basheer's
  yes (pricing plan D7). Detail: Progress-Archive 28 Nov "Haroon's new
  price sheet".
- **Haroon / Pranav** (raised 2026-11-10) — the demo qualification
  checklist items and which are required (Q-H1): Pranav, Cabio's
  SonoScape vendor contact, promised Cabio the checklist its sales staff
  should use. The 2 Dec meeting didn't happen; on a call on 3 Dec he said
  he'd share it; Basheer followed up on WhatsApp on Mon 7 Dec, and he said
  he'd send it — not received by 10 Dec. Haroon to follow up with him
  (Basheer, 10 Dec). Not urgent: adoption of what's on UAT comes first
  (Basheer, 10 Dec). Checked 10 Dec. (Q-H3, Q-H4 dropped 2 Dec.) The
  build doesn't wait for it (plan N19, 5 Dec): placeholders until then,
  replaced on screen before the feature is turned on.
  `docs/Discussion-Demo-Qualification-2026-11.md` section 4.
- **Haroon** (WhatsApp 2026-11-23) — elite V6 on the ZYRA Koppam
  Opportunity: which model instead? SE-1202E marketing lead: which ECG
  model, or close it?
  `docs/Product-Pricing-And-Cost-Implementation-Plan.md` D7, D12.
- **Cabio leadership team** (raised 2026-11-13) — review of
  `docs/Payment-Terms-Implementation-Plan.md` before it is built (Basheer).
  Checked 2 Dec: still open; taken up after the training starts (11 Dec) —
  not urgent under "Adoption first" (Basheer). Checked 10 Dec: the review
  waits until the adoption training is done; then Payment Terms is one of
  the first features to build once new features are prioritised (Basheer).
  Parked until basic Opportunity details are captured properly (Basheer,
  raised 2027-01-01, confirmed 2027-01-02); the early January review waits
  with it.
- **Haroon** (sent 2026-12-26): four questions on Jan–Mar 2027 targets:
  Imaging given out above the SBU target, Critical Care not fully given
  out, Shruthi's plan far above target, ten brands with no target. Detail:
  Progress-Archive 26 Dec.
- **Shruthi and Fazal** (asked 2026-12-26): which taluks each covers in
  Kodagu and Chikkamagaluru. Detail:
  `docs/Zone-Hierarchy-Territory-Data-2026-08.md`, "Update 2026-12-26".
- **Fahad** (asked 2026-12-26): is Rekha hospital needed in the plan due
  31 Dec? Detail: Progress-Archive 26 Dec.
- **Parked 26 Dec until next week, once target setting and planning are
  done (Basheer):** ask him whether these are still open. Haroon: models to
  replace elite V6 (ZYRA Koppam) and SE-1202E; SonoScape price sheet names
  and prices; switching off the 11 unsold products; Lead Source compulsory
  at Lead (asked him yet?). Leadership: the ultrasound (USG) list; Payment
  Terms review. Pranav: demo checklist.

## Parked initiatives

### Team Plans and Target vs Actuals: a manager sees only their own reports — parked, only if two managers must share the same town or taluk (Basheer, 2026-12-26)

An Area Manager sees everyone in the SBU whose area overlaps theirs, not only
the people who report to them, so Fazal and Shruthi saw each other's plans
through Kodagu. Solved without an app change: the shared district was taken
off on UAT on 26 Dec, and the two are dividing the towns and taluks. This
holds only while each person has just their own towns or taluks and nobody has
the whole shared district.
Left as it is meanwhile: the screens show Sales Staff only their own plan, but
the database would let them read plans of colleagues in the same area (plan, D3).
Draft plan, reviewed, nothing built: `docs/Plan-Visibility-Implementation-Plan.md`.
If picked up: Haroon's approval comes before any UAT move, and the plan covers
plans only, not the other screens that go by area.

### In-app guidance hints and "Watch the video" pop-up — parked on a branch, revisit after the December training only if the team and Haroon ask for it (Basheer, 2026-12-12)

Built as an experiment on 9 Dec (from Plan & Chore 2, checked on Dev at
desktop and 390 px, nothing saved) and parked: Basheer isn't sure the hints
will help. It adds explanatory empty-state text and buttons on Customer 360
(Activities and Opportunities tabs) and on the Opportunity Stakeholders tab
(the tab's own "+ Log" / "+ Add" / "+ Link" hide while the list is empty),
and a "Watch the video" link in the Account Management "?" help that opens a
phone-shaped pop-up with the Drive preview player. Known: Google's player
asks "Allow cookies" inside the pop-up (since 2026-12-25 videos play from the
app's own storage, `docs/Training-Videos-Page-Implementation-Plan.md`, so this
player would not come back); Customer 360 buttons inherit italics.
Kept on the local branch `guidance-experiment` (commit `836df07`, five files
under `sales-os-app/src/`, never pushed, not for merge as is); `stash@{0}`
"guidance experiment" also still holds them. To bring it back:
`git checkout guidance-experiment -- <the five files>` — the files may need
merging by hand if the Date Format Sweep or other work has changed them.
If the team says it isn't needed, delete the branch and the stash.

### "Use this one" — log the visit or convert the lead straight into the existing Opportunity — after the duplicate warning is in use (Basheer, 2026-12-14)

When the duplicate Opportunity warning (BR-OP-23) shows while a rep is
closing a next action or converting a marketing lead, the first build
offers only "Cancel — I'll use the existing one"; the rep then logs the
visit on the existing Opportunity as a separate step. A one-press "Use
this one" would save the visit and its follow-up on the existing
Opportunity, or mark the lead converted into it. Raise it if reps find the
Cancel route awkward. Plan: `docs/Duplicate-Opportunity-Warning-Implementation-Plan.md`, decision 7.

### Next planning cycle (Apr–Jun 2027): rate hospitals first — not started (Basheer, 2027-01-02)

First step, before targets and plans: Haroon or the Admin sets Business
Potential on customers (BR-ACC-04). On UAT, 2 Jan, all 982 were Not
Classified, so nobody could plan by potential. Counts: Progress-Archive,
2 Jan 2027.

### Monthly planning and review cycle — Phase 2 (Basheer, 2026-12-11)

Pranav told Basheer SonoScape is moving to a monthly planning and
execution cycle. Phase 1 stays quarterly; the switch to monthly moves to
Phase 2 (Basheer, 2026-12-11). Not a setting today: plans, rep targets
and brand targets accept only a quarter label (`^\d{4}-Q[1-4]$`,
`docs/Physical-Schema.sql:597, 913, 1097`), the seasonal pattern has four
quarter boxes (line 1033) and a brand's year can start only in Jan, Apr,
Jul or Oct (line 555). Open: does SonoScape want monthly targets and plans
(large change), or only a monthly review of Won against target (a
reporting change)? Ask Pranav, alongside his checklist.

### Selling to a set margin, with incentives tied to it — Phase 2 (Basheer, 2026-12-02)

Not now. Comes once the system is mature, with the incentive and
Quotation modules in Phase 2 (Cabio leadership team's answer, via
Basheer). The lowest-price levels are already on UAT (29 Nov,
`docs/Product-Pricing-And-Cost-Implementation-Plan.md` D10; BR-CAT-04).

### Commission paid on a sale — Phase 2 (Latheef Bhai via Basheer, 2027-01-02)

- **Need (Latheef Bhai):** Cabio sometimes pays a commission on a sale
  from its own profit; the bill is never raised to cover it. It used to be
  very rare; they recently noticed three or four cases in a row. Accounts
  records only the invoice and keeps the commission as a separate payment,
  so it can be missed when incentives are worked out. They want it linked
  to the sale and deducted from the selling rate.
- **Agreed (Basheer, 2027-01-02):** tracked separately from Payment Terms,
  in Phase 2 with the margin and incentive work (entry above). PRD line 423
  keeps commission calculations outside Phase 1.
- **Proposed shape (Claude, not yet decided):** one commission amount per
  Opportunity, normally blank, with who it is paid to, the reason and who
  approved it. The Opportunity value does not change (it matches the
  invoice and counts towards targets); the Margin Report and the later
  Finance incentive file deduct it. Seen by GM and Admin only, like product
  cost (BR-CAT-04). Until built: Accounts writes the customer and
  Opportunity name against each commission payment.
- **Before any plan:** Latheef Bhai's answers (Waiting on people). If the
  receiver is a doctor or hospital staff, Cabio takes legal advice first.

### Machine-and-probe sets in Phase 2 — Quotation module packages and Tally (Basheer, 2026-12-02)

- **Why:** SonoScape sells a machine with a fixed probe set on one invoice
  at one price; Cabio sells it with fewer probes and keeps the rest in
  stock (left-over probes do sell — Cabio leadership team, via Basheer).
- **Phase 2 direction (proposed, in the discussion paper for the Cabio
  leadership team, 2 Dec):** the rep builds the quote from the machine and
  ticked probes, one package price, probes "included"; cost adds up from
  the parts; when Won, the sale goes to Tally for a stock entry (machine +
  probes out, one set in) and a one-line invoice. Sets from Phase 1 become
  package templates.
- **First step when built (Basheer, 2 Dec — wait until then):** a parts
  list per set (machine and each probe, with its share of the cost). Not in
  Phase 1 (BR-CAT-08).
- **Answers (Cabio leadership team, 7 Dec, via Basheer 8 Dec):**
  Q1 yes — SonoScape's one total is split across the machine console and
  each probe in proportion to their one-off prices, so every item goes
  into stock at the same share of its separate price (paper's made-up
  example: 81%; machine ~₹17.7 lakh, each probe ~₹1.2 lakh).
  Q2 yes — Musheer confirmed the purchase may be entered in Tally split
  across the machine console and each probe. Their one request: the
  invoice picks the items by the machine's serial number entered
  (Basheer, 8 Dec). Whether Tally can do this: not confirmed — Tally's
  help shows batch tracking (one batch per serial number is a common
  workaround), no clear built-in serial-number option (web search 8 Dec);
  to be asked of Cabio's Tally person with Q3.
  Q3 not answered: Cabio hasn't tried it; they need to be shown how to set
  it up from now on (Basheer, 8 Dec) — a parts list per set in Tally, the
  stock entry that turns machine + chosen probes into one set before the
  invoice (by hand until Phase 2), picking the machine by serial number,
  and whether Tally can take the parts out from the invoice line itself.
  Fact (Basheer, 8 Dec): today Cabio enters a SonoScape purchase in Tally
  with the whole price on the machine and ₹0 on each probe, because
  SonoScape won't split it; the split (Q1) changes that going forward.
  Phase 1 catalogue: fixed sets stay (BR-CAT-08, confirmed 8 Dec — the
  set's lowest price must show when a rep adds it). Cabio's "USG List as
  per sales history" (Desktop, reviewed 8 Dec): 80 rows, 73 different
  sets, 17 machines; fixes needed before loading — probe count not
  matching the codes (4 rows), a repeated probe (1 row), code spellings
  (3PA/3P-A, 2P-1/2P1, C1-6/C1-6A?), three category names, spacing.
  "Portable USG Machine B/W" becomes its own category, with E1 moved
  into it (Basheer, 8 Dec); Dev and UAT today have only "USG Machine"
  and "Portable USG Machine", E1 under the latter (read-only check
  8 Dec). Machine names differ between the sheet and the app (P11 ELITE
  / P11elite, S11 PLUS / S11plus, S70i / S70); E1V, P10, P12 ELITE, S60
  and plain P40 are not in the app. UAT has an empty Imaging brand
  "L741" (a probe code; nothing under it; no Audit Log entry) — the app
  has no way to remove a brand, so removal is a one-off database change,
  shown to Basheer first. Message with 5 questions (count mismatches,
  repeated 3C-A, C1-6 vs C1-6A, P40 vs P40 ELITE, L741) sent to the
  leadership team 8 Dec; waiting for replies.
- **Waits on:** the paper's other answers (Tally stock entry, GST codes, set names — Haroon, shared item list). Archive
  2 Dec.

### People changes SOP — what Admin, GM and Area Managers do in the app when someone leaves, joins or moves (Basheer, 2026-12-01)

- From Rudrappa leaving (archive 1 Dec): Basheer moved his Opportunities
  to Abijith P, but his 153 open next actions stayed in his name — the
  app has no way to hand them over, and nobody knew to check.
- Basheer: build an SOP document for this and similar events, for the
  Admin, GM and Area Managers. Not started; scope (which events, who does
  each step) to agree with him. Likely events: someone leaves, someone
  joins, a manager changes, zones change, someone moves SBU (see the
  split-shares gap above, "moving a person to another SBU").
- The SOP should say what the app does and doesn't move today (read the
  User Directory and Opportunity code before writing it). The in-app
  step is now `docs/Hand-Over-Work-Implementation-Plan.md` (approved 2
  Dec, BR-ORG-04); write the SOP after it is built, so it describes the
  real steps.

### Moving a manager's direct reports at hand-over — approvals follow the reporting line (Basheer, 2026-12-03)

- **Decided (Basheer, 3 Dec):** kept out of the Hand Over Work build.
  Changing each report's manager on the User Directory edit form is the
  step for now, and the people-changes SOP will list it. It gets its own
  small plan only when a manager change is coming (for example, a Sales
  General Manager hire).
- **Gap:** Hand Over Work (`docs/Hand-Over-Work-Implementation-Plan.md`)
  moves a person's own work, not the people who report to them. Plan
  approvals go to the owner's manager, read live from
  `user_profile.manager_id` (`planning/service.py` lines 117–129, 414–417);
  a gate override must name the owner's own manager and the name is saved
  on the Opportunity (`opportunity/service.py` lines 47, 330). So after a
  manager hands over, their reports' plan approvals and gate overrides
  still point to them until each report's manager is changed (a plan
  already waiting is not stuck, see "To decide").
- **When it matters:** a manager leaves, or a Sales General Manager is
  hired and Haroon hands over. Not for a sales rep leaving (the Rudrappa
  case).
- **Meanwhile:** General Manager or Admin changes each report's manager on
  the User Directory edit form, and can approve plans themselves.
- **To decide:** whether the new manager may manage that person (SBU, zone);
  plans already waiting for approval: not stuck — approval re-reads the
  owner's manager at the moment of approval (`planning/service.py`
  `approve_or_reject_target_plan`), and Admin or General Manager can always
  approve; only the "sent for approval" notification went to the old
  manager; gate
  overrides already saved with the old manager's name; whether it is an
  "also move direct reports" tick on the Hand-over screen or its own step.

### "What is pending" skill — after `/progress-update` works well (Basheer, 2026-12-01)

A separate skill listing everything pending: approved plans not yet built
(with what each waits for — a review, answers, its test plan), drafts
waiting for approval, and a suggested session for each based on the
screens it shares with work in progress, so Basheer can schedule them.
Kept out of `/progress-update`, which lists only what was worked on that
day (Basheer: one step at a time). Starting material: Progress-Archive
1 Dec 2026, Plan & Chore.

### Opportunity data habits: re-run the case-study scan on UAT — parked to the week of 26 Nov (Basheer, 2026-11-19)

Two anonymised case studies and best practices went to the Area Managers'
WhatsApp group on 19 Nov; managers now review their teams' Opportunities
against them. Findings from the 19 Nov scan are parked (detail: archive
19 Nov, Plan & Chore).
- **Next (week of 26 Nov):** re-run the scan read-only on UAT (ask
  Basheer first), compare with the 19 Nov counts — of 244 non-Lost
  Opportunities: closing date passed 36, stage skipped or Won in the
  same save 30, possible duplicates 14, Won without payment
  confirmation 39 (mostly before the 25 Oct gate).
- **Second round of case studies: good examples** (positive
  reinforcement). The 19 Nov good-example test found none — loosen it
  (e.g. ignore a passed closing date) before the re-run. An Opportunity
  that follows nearly all the best practices (about 95 %) is good enough;
  name the one small gap kindly, as a tip, so the example still shows
  what a good Opportunity looks like (Basheer, 2026-11-19).
- The scan script is in the 19 Nov session's scratchpad
  (`uat_case_study_candidates.py`), which can be cleared; copy it into
  `scripts/` before the re-run (Basheer's yes).
- The manager weekly-check message (drafted 19 Nov) was not sent; offer
  it again with the re-run results.

### Team Activity count: Manager Note named in code — add a table column only when a second internal-only type appears (2026-12-02)

Insights Dashboard, Team Activity tab (manager roles): the count of
activities per rep leaves out Manager Notes by naming the type in the
query (`backend/app/domains/reporting/repository.py`, `activity_levels`,
`Activity.activity_type != "MANAGER_NOTE"`), because Manager Notes are
private to the rep and their managers and counting them would make a rep's
number depend on who views the report. Every other place takes its type
rules from `activity_type_ref`. Works correctly today. When a second
type that must stay out of counts is added, give the table a "hidden from
counts" column and read it here. Rule of thumb: plan
`docs/Activity-Type-Table-Implementation-Plan.md`, standing rule 2 Dec.

### Marketing User: narrow the hospital and user lists to what the lead form shows — accepted as is, not planned (Basheer, 2026-12-03)

Found in the Marketing User Access E2E (B6). The server lets a Marketing
User read the lists behind the New Marketing Lead pop-up in full, because
the check goes by address only
(`MARKETING_USER_ALLOWED_GETS`, `backend/app/api/dependencies.py:48`):
all 39 hospitals with zone, customer type, payer behaviour and business
potential (no contacts; notes empty), and all 17 users including inactive
ones, with role, zone and manager. Basheer accepted this (plan
`docs/Marketing-User-Access-Implementation-Plan.md` D9, BR-ORG-05). To
narrow later: for the Marketing User role, return only hospital id and
name, and only active reps for the assign-to list; then re-run B6 and B7.
Do it if marketing staff ever include someone outside Cabio, or if payer
behaviour and business potential get filled in widely.

### Report tables: keep a date on one line — only if the team asks (Basheer, 2026-12-14)

On a laptop, some dates break onto two lines in Customer with No Activity
("Last activity") and Sales Loss Report ("Closed date"). Phones show cards,
so it does not arise there. Older than the Date Format Sweep: UAT's copy of
both screens has the same table (read from code, not seen on a UAT screen).

### Query load fixes — fixes 1–3 on UAT; fix 4 low priority, no date (2026-10-06)

Eight screens fetch far more than they show (the cause of the Next Actions
outage). Plan, priority order and progress table:
`docs/Query-Load-Fixes-Implementation-Plan.md` (approved 2026-10-06).
Fixes 1–3 are on UAT; the clean-up after fix 3 (plan section 9) is done
(2026-10-24). Fix 4 is low priority, built after a Dev → UAT move, no
date (Basheer, 2026-10-14).
- **Close this entry** when every row in the plan's progress table shows
  both a `main` commit and a UAT move.

### Duplicate hospital and sale: Life Line Health Care, Mangalore — credit decided, clean-up plan next (2026-10-16)

- **What:** one S70 sale (₹30 L) is Won twice on UAT — Haroon's at
  "Life Line Health Care BC Road Manglore" (keep) and Fahad's at "Life
  Line Health Care Plus Falnir" (duplicate hospital, added 4 Sep, before
  the duplicate warning reached UAT on 8 Sep). Counted twice in revenue
  and Target vs Actuals until cleaned up. Lookup results: Progress-Archive
  2026-10-08.
- **Credit decided:** the sale goes to Haroon (Basheer, 2026-10-16).
  Next: the clean-up plan below, its own approval.
- **Clean-up (needs its own plan before any change — Basheer: "figure out
  and do it carefully"):** (1) agreed credit on the kept Opportunity;
  (2) remove the duplicate Opportunity — its 3 visit notes and 2 open
  reminders move to the kept one (Activities are never deleted);
  (3) merge the duplicate hospital — contact, 2 other visit notes and the
  installed machine record (Basheer, 2026-10-08) move to BC Road; then
  remove it. Every table pointing at a hospital or an Opportunity is
  checked first; fresh UAT backup before each step; Basheer runs each.
- **Prevention:** see "Duplicate hospitals on UAT — clean-up and
  prevention" below.
- **Demo dates (Basheer, 2026-10-08):** the two records show different
  demos (12–15 Aug, 27–28 Aug). Seen elsewhere too — dummy demo dates
  were probably entered to pass the demo gate before Fast-Track (UAT
  2026-09-08). Proposed: the data check lists suspect demo dates for
  review; no data changed.

### Duplicate hospitals on UAT — clean-up and prevention (2026-10-08)

- **Found:** about 13 likely duplicate hospital pairs on UAT and 5 to ask
  the field team about; S M Diagnostic Laboratory has the same open
  Opportunity on both records (₹22 L + ₹20 L, one P25 Elite). "Create
  Anyway" can be pressed repeatedly (Radians ×3); the warning was passed
  42 times in 8 days, mostly false alarms on town names. Detail:
  Progress-Archive 2026-10-08; report
  `C:\Backups\CabioUAT\data_consistency_reports\drafts\Duplicate-Hospitals-Check-2026-10-08.pdf`.
- **Prevention:** `docs/Duplicate-Hospital-Prevention-Implementation-Plan.md`
  (Draft) — Part A button fix built on Dev (`f04d309`, E2E Pass
  2026-10-14), to UAT with the next full move (Basheer, 2026-10-13); then fewer false alarms, "Lifeline" =
  "Life Line", database rule.
- **Clean-up (not planned yet):** per pair, field team confirms → own
  plan per merge (Opportunities, visits, contacts move; fresh UAT backup;
  Basheer runs it). S M Diagnostic first (two salespeople on one sale).
  Life Line has its own entry above.
- **Decided (Basheer, 2026-10-08):** about a week after Part A (button
  fix) is live on UAT, check UAT again for new duplicates. Only if they
  still appear, propose: manager notified on a passed warning, Admin
  merge tool, Admin approval to pass the warning.
- **Close** when the plan's parts are on UAT and the pairs are resolved.

### Similar-hospital warning: also mention same-name hospitals in other zones — not started, needs Haroon (2026-10-25)

- **Found (Dev role check, 2026-10-25):** Rudrappa (Bangalore) added
  "kims" with no warning, though "KIMS Hospital Trivandrum" exists. The
  warning only compares hospitals under the rep's own zone (the form
  fills it in; BR-ACC-03, Haroon's Option B, 2026-09-07), and Trivandrum
  is South Kerala.
- **Idea (lighter option):** keep the same-zone warning as it is; add a
  plain note, not a block, listing similar names in other zones ("KIMS
  Hospital Trivandrum, South Kerala, is already in the directory").
- **Needs:** Haroon's decision, since it changes BR-ACC-03; then a short
  plan. Not before the October UAT move.

### Help Pages: Save can stay locked on a very weak connection — not started (Basheer, 2026-12-28)

- **What happens:** on the Help Pages screen, the requests that read and save help have no time limit. If the connection is very weak but not fully lost, Save stays on "Saving…", with the text, Cancel and "Back to the list" locked, until the browser gives up. Reloading the app frees it, but the unsaved text is lost. Add and Edit on the list can stay locked the same way while the help is being opened.
- **Already handled:** with no connection at all, it fails with a message (`6341b4b`).
- **Possible fix:** a time limit on these requests, then a message and the page unlocked with the text kept. A save that timed out may still have reached the server, so the message should say so.
- **Technical:** `services/helpPages.ts` sets no `timeout`, nor does the shared `lib/api.ts`, so other screens' requests have no limit either. Found by reading the code, not seen in use.

### "Account" → "Customer" in screen text — parked until Basheer checks with Haroon, not started (Basheer, 2026-11-17; parked 2026-11-18)

- **Found (17 Nov, during the Customer Wording E2E):** the live app still says "Account" in about 27 lines of screen text across 12 files (hand count from a search of `sales-os-app/src`, excluding the generated `types/api.ts` and the old prototype `App.jsx`). The Customer Wording plan only covered "hospital" and "deal", so these were left out on purpose, to keep that build small.
- **Where a user sees it:** side menu and page heading "Account Management" (`navSections.ts:16`, `DemoApp.tsx:620`); Customer 360 ("Account Name", "Account Details", "Child Accounts"); the "Account *" field in the New Opportunity (Quick Lead) pop-up and the Projects form; the Marketing Lead create form; "Select account" in Log Activity; "Account is required" errors (3); "Unknown account" on Marketing Lead cards; the Audit Log record-type filter; the Projects detail label; the notification pop-ups' fallback name; the `?` help text (title "Account Management — Help" and about 6 more lines).
- **Parked until Basheer has checked with Haroon (Basheer, 18 Nov):** the whole entry waits, including the menu name. Basheer likes "Customers & Projects" ("Customer Management" doesn't fit, because the screen has two tabs, Customers and Projects); the alternative is keeping "Account Management" (nothing breaks; the screen keeps two words for one thing). If it goes ahead, the menu name and page heading are two lines of code (`navSections.ts:16`, `DemoApp.tsx:620`), and the help title is changed on the **Help Pages** screen (Admin or General Manager), not in code; the living docs naming "Account Management" (UAT manual, help catch-up plan, Weekly Follow-up plan and test plan, In-App Help Editor test plan) follow. Do the other "Account" lines as a separate step right after the wording commit, once the Customer Wording E2E is closed and the server-message search is done (Claude's recommendation; folding them in would mean re-running E2E steps already passed). Still open: whether "Child Accounts" becomes "Child Customers". No splitting of Customers and Projects into two menu items was discussed or recorded; if wanted, it is its own navigation change.
- **Not searched yet:** server messages and role names ("Account Manager" appears only in the prototype so far).
- **Leave alone:** query keys, web addresses (`/accounts`), prop names and comments are code names; they wait for the code-names step of the wording plan.
- **Then:** a short plan or a plan step, with the exact lines shown first; E2E re-checks the changed labels.

### Business rules vs code — 6 gaps awaiting decision (2026-10-08)

Found while checking all 59 rules for the matrix rewrite (Progress-Archive
2026-10-08, "Business-rule matrix brought up to date"). Each needs Basheer
to decide: change the code, or change the rule.
- BR-FIN-05: no automatic 100 % split row; reports assume one.
- BR-OP-06: Stalled status not built. Reworded 2026-10-14 (Basheer) in
  `docs/Business-Rules.md` to time in stage, switched off during adoption;
  see "Stuck in stage" below. "Nobody has visited" is now BR-OP-20.
- BR-ACT-07: rule text predates company-wide product visibility.
- BR-PROJ-01: no bid-submission-date check.
- BR-ACC-01: Account Health not built.
- **Close** when each has a decision recorded in Business-Rules (and the
  matrix, same commit) or a build entry of its own.

### Projects: track the requirements that go to dealer partners — not started, future (2026-10-30)

- **Today (Basheer, 2026-10-30):** a Project groups Opportunities for
  Cabio's own products only, across more than one SBU, under one customer.
  The customer's other requirements are passed to a dealer partner by
  word of mouth, so the app records nothing about them.
- **Wanted when more such Projects come:** a way to track those
  requirements — who the partner is, what was handed over, and its
  progress. Not decided; needs its own plan. Until then they live in the
  Project's own next actions and activity notes.

### Reporting line when Haroon moves to CEO — waits on the org change (2026-10-22)

Today Haroon is rep, GM – Sales and CEO at once, and has no manager in
User Directory (Annual Target plan D69). When a GM – Sales is hired and
Haroon moves to CEO only, the reporting line becomes GM → CEO → Admin,
and these need deciding then:
- Gate-override approver list (New Opportunity form, Opportunity edit):
  it offers the owner's manager plus every GM, but the server accepts the
  manager only if they are an Area Manager — a GM reporting to the CEO
  would see the CEO offered and the save fail (`QuickLeadModal.tsx:263`,
  `OpportunityDetailScreen.tsx:1713`, `opportunity/service.py:925`).
- A GM can name themselves as gate-override approver on their own
  Opportunity (no owner ≠ approver check, `opportunity/service.py:932`).
- Plan approvals and notifications then follow the reporting line with no
  code change (D18, D69).

### One planning rule at every level, General Manager included — not decided, Basheer to discuss with Haroon (2026-12-30)
Target & Coverage Planning, plan pop-up. Today an Area Manager commits own
selling plus "My Team", and only that figure is counted; the reps' plans are
compared with it. A General Manager plans own selling only, and it is counted
beside the managers' plans (BR-PL-13; Target Plan Fixes D2, D5; Brand Targets
per Person D24). Basheer asked why the two differ, since Haroon as an Area
Manager would do the same job. No recorded reason was found for stopping at
the managers' level.

Idea: the General Manager also commits own plus "My Team", pre-filled from
the targets passed to the managers; only the top figure is counted, and the
managers' plans are compared with it.
- Changes totals on Brand Target Tracking, Team Plans and Target vs Actuals.
- The SBU total would show nothing committed until the General Manager's
  plan is sent, and a manager committing less than their share would show as
  a mismatch, not a lower total.
- Deciding question: is Haroon expected to commit one figure for the whole
  SBU to Latheef Bhai?
- Lighter option if not: a view-only "My Team" on the General Manager's
  pop-up showing the managers' plans, totals unchanged.
- Also check before a second General Manager is hired (e.g. a Sales GM under
  Haroon): approvals, passing targets down and the "left for you" figure
  with two General Managers (not checked). Related: "Reporting line when
  Haroon moves to CEO" above.

### Target Planning: GM can't change a target set below them on screen — parked until an SBU Manager is appointed (2026-10-24)

Annual Target plan D32/D45 say Admin and GM may change anyone's target.
The server allows it (`planning/service.py` `_settable_person`), but the
GM's Team Targets card lists only the people at the top of the SBU
(`repository.py` `sbu_top_people`), so a target set by an SBU Manager or
an Area Manager (e.g. Fahad's, set by Fazal) has no Change button for the
GM. The GM sees every target on the Insights Dashboard's Target vs
Actuals and asks that manager to change it. Found in Annual Target E2E
G4 (Shruthi under Basheer K, Dev). Cabio has no SBU Manager today, so
the GM's card already lists every Area Manager he sets. Possible fix when
needed: each row on the GM's card opens to the people under that person,
each with Change. Basheer, 2026-10-24: leave it for now.
The same gap for approvals: the server lets the GM approve or reject any
plan except his own (`service.py:435`), but his "Needs Your Approval" list
shows only his direct reports and people with no manager
(`repository.py:110–114`), so he can't approve Vivek's plan on screen.
Found in Annual Target E2E J9, 2026-10-30; skipped there.

### Rollout: when planning starts to count — Plan & Chore to plan, first question decided (2026-10-30, 2026-11-01)

**Decided (Basheer, 2026-11-01): Option B.** Planning started in Oct–Dec
2026 and carries on, but that quarter is the team's learning quarter —
it was a third over when planning began, and the planning and tracking
screens may be tweaked from what the team learns in it. Jan–Mar 2027
(2026-Q4) is the first quarter the team is expected to plan properly.

**Decided (Basheer, 2026-11-01): Target vs Actuals shows Oct–Dec 2026
labelled "Learning quarter, not counted"** (option (a); not (b) counted as
today, not (c) hidden). Its Quarter view works as normal with the label;
the FY 2026-27 Year view counts from Jan–Mar 2027 and shows Oct–Dec as a
separate line for reference. Changes Annual Target D66. Built as a
follow-up fix after the Simpler Table merge (1 Nov), during its E2E —
not before the merge. After the merge, Plan & Chore adds this to the
Simpler Table plan's Decisions, its E2E plan and the Business-Rules Year
view rule (those files have unmerged Build edits until then). Brand
quarters keep being worked out and saved from Oct–Dec 2026 (D46a
unchanged).

**Decided (Basheer, 2026-11-01): the Jul–Sep and Oct–Dec 2026 paper
targets stay on paper** — not typed into the system, not even as one
"from paper" line per SBU. Paper is the official record of both
quarters' targets; the system shows nothing for Jul–Sep, and Oct–Dec
keeps whatever the team saves while learning.

Still open: the exit criteria — what must be true before paper stops
and who signs it off (question 4, Plan & Chore 2026-11-01).

Basheer, 2026-10-30, during Annual Target E2E K1. Reality on UAT: Cabio
Sales entered and closed many Opportunities in July–September; the
Target & Coverage Planning feature wasn't there, so those quarters' team
targets exist on paper only. The feature soft-launched on UAT in October
and is still being tuned, so Oct–Dec 2026 planning in the system won't be
done properly either. A team can't be asked to start on the first day of
a quarter or year, so how are the old and the new process run together?

What the system does today: the Year view counts only from the first
quarter whose targets count; earlier quarters read "No target that
quarter, so not counted" (Annual Target D66, E2E I2). A brand's year that
began before Oct–Dec 2026 saves only its quarters from Oct–Dec 2026 on
(D46a; SonoScape's Dev example: ₹280 L of ₹800 L counts), and "Brands
Billing to Cabio" shows an even split of the brand's own figure (D68).
Not yet read: whether the first quarter that counts is a setting or
follows from whichever targets are saved.

General rollout practice (Claude's own knowledge, not checked against a
source): keep actuals (Opportunities, Won) in the system from day one,
since they need no target; start targets and plans from a named first
full period; don't type old paper targets in as if planned in the system
(optionally one line per SBU, marked "imported from paper"); show "no
target set", not 0 %, before go-live; run the pilot quarter next to
paper with written exit criteria, then retire paper.

Options: A — accountable from Oct–Dec 2026 (today's design); B — Oct–Dec
2026 a pilot, first accountable quarter Jan–Mar 2027 (Claude's
recommendation: brands' 2027 years start in January, so no partial brand
year); C — wait for Apr–Jun 2027, the start of the Indian financial year.
Risks: paper and system disagree (name which is authoritative per
quarter); FY 2026-27 Year view is a partial year; pilot never ends
without exit criteria. Touches the Target vs Actuals redesign (how
a pilot quarter shows) and the Target & Coverage Planning tabs (built,
awaiting merge). Likely an ADR. Basheer decides the option.

### User Directory: org tree view — not started (2026-10-24)

User Directory lists everyone flat, each row saying "reports to X"
(`UserDirectoryScreen.tsx`), so checking or fixing reporting lines means
reading names one by one. An org-chart view — each manager's people
indented under them — would make a wrong reporting line easy to spot. The
same tree is already built for Target vs Actuals and Team Plans (Annual
Target plan D76, shared `utils/reportingTree.ts`); Team Activity and
Overdue Actions on the Insights Dashboard could use it too, optionally.
Raised during Annual Target E2E G5. Basheer, 2026-10-24: Backlog for now.

### Brand Target Tracking: start a new year with last year's season percentages — not started (Basheer, 2026-11-10)
Haroon asked whether a brand's season percentages carry over to the next
year. They don't: the SBU's pattern and a brand's own pattern are both
saved for one year only, so each January he enters each SBU's pattern
again (a brand's yearly figure can't be saved until it exists), and
re-ticks and retypes any brand that has its own split. Improvement: fill
in last year's percentages for him to confirm or change. Small change;
needs a short plan and a build. Whether it's needed before January 2027
is not decided.
(Today: `set_annual` reads only that year's `sbu_seasonal_pattern`;
`brand_annual_target.pct_*` is per brand per year.)

### Cap the General Manager's plan at the part of the target not passed on — not started (Basheer, 2026-12-15)

Today (Target Plan Fixes D16, `98450de`): when the General Manager has
passed the whole SBU target on, he cannot start a plan and is left out of
"N of M haven't submitted"; a draft or rejected plan he already has can
still be sent, after an amber warning, and the approver can reject it
(Basheer chose a warning over a refusal, 15 Dec). Not built: a hard cap, so
his plan can never go above the SBU target less his managers' targets. Build
it only if a plan sent over the line turns out to cause trouble.

Leftovers from the 15 Dec code reviews, all small, none changes what is saved:
- The "passed on" sum leaves out a manager who has left the roster but still
  holds a target, so the General Manager can look like he has something to
  plan when the target is in fact fully given out.
- A new plan from him is refused only after he saves it; the pop-up shows no
  warning first. Hardly reachable: My Plans hides the Plan button for him in
  that state.
- On the plan pop-up, "My team" fills in when the reps' targets finish
  loading, not before; My Plans shows the Plan button until the roster has
  loaded.
- Checked 15 Dec: Haroon's record has no SBU, so an SBU Manager never sees
  his row; the "nothing to plan" flag cannot differ between viewers.

### Number boxes can change by accident, and one decimal hides it — not fixed; change if it is seen again (Basheer, 2026-12-16)

Seen in Stage 1's E2E of Brand Targets per Person: Arun's EDAN figure was
saved as ₹44.98 L where ₹45 L was meant, in the save that added Medion
(Basheer did not type it). Team Targets showed the total as ₹60.0 L and said
"₹0.0L isn't passed on yet". Likely cause, not proven: the mouse wheel or an
arrow key over the box that has the cursor (step 0.01). If seen again:
- stop the mouse wheel changing number boxes, across the app;
- show the second decimal on Team Targets and My Targets when there is one.

### Target vs Actuals: a manager's "likely finish" leaves out the reps' expected — no screen shows it (2026-12-14)

A manager's Won is their team's, but the "likely finish" the server works
out adds only the manager's own expected. No screen shows the figure today.
Fix it, or remove the figure, before any screen starts showing it.
(`planning/service.py` `_person_response`, `likely_finish_lakhs`.) Found in
the Target Plan Fixes review, 14 Dec.

### Annual Target Part 2: code tidy-ups from the pre-E2E review — not started (2026-10-25)

Nothing a user sees; found in the review of `f5d30d5` and `99c64ad`, left
for later so the E2E could start:
- The brands list is not held back by the "detail" check (review note,
  wording only — re-read the code before fixing).
- The rule for a quarter's state (ended / in progress / upcoming) is
  written in two places on the server; keep one.
- The four plan screens each repeat the same "refresh the bell" lines;
  move them into one shared helper.
- The year's saved brand quarters are looked up twice on one save.
- The Year view asks for actuals for upcoming quarters too, though it
  shows none for them.

### Target vs Actuals: time the Year view on UAT, once Part 2 is there with real plans — not started (2026-10-25)

The Year view does the Quarter view's work once per counted quarter, one
after another. On Dev (25 Oct, as Haroon) it took about 2.4 s for FY
2026-27 and 3.6 s for FY 2027-28, against 1.8 s for a quarter (detail in
Progress-Archive-2026-10). Fetching the quarters at the same time could
shorten the wait, but would hold up to four database connections per
load. Dev can't settle it (the app there runs on this computer, far from
the database) and UAT has no Year view or plans yet. Once Part 2 is on
UAT and the Oct–Dec 2026 plans and targets are entered, time it there —
ask Basheer first (UAT rule) — then decide whether to build it
(Basheer, 2026-10-25).

### Target vs Actuals: Area Manager misses a member's share outside the team — accepted, not planned (2026-10-07)

When someone in an Area Manager's team holds a split share on an
Opportunity whose owner is outside that team, the manager can't see that
Opportunity (privacy rules follow the owner), so the member's share is
missing from the member's row and the team totals on the manager's
Target vs Actuals card. The member's own card and the Admin/GM view show
it correctly. Basheer accepted this as is on 2026-10-07 (option a, step 6b
review of BR-FIN-09); the card notes that team totals are members' shares.
Revisit only if managers report numbers that don't match their team's own
cards.

### Target vs Actuals: follow-ups after the combined E2E — not started (2026-10-12)

Moved from the handover note 2026-10-12; none of these blocks the E2E.
- **Indicative Value vs products (found at G2, 2026-10-10):** "New USG
  m/c" said ₹2L while its products totalled ₹1L. BR-FIN-03 says they must
  match, but only the screen keeps them in step. Repaired on Dev by
  re-saving the product.
- **Rename the docs:** at the feature's post-commit checklist, rename
  both `Plan-vs-Actuals-Tracking-*` docs to `Target-vs-Actuals-*` and fix
  links (Business-Rules, Traceability, Insights-Dashboard plan,
  Hospital-Wise plan, Salesperson-Performance discussion, the handover
  note); history docs keep the old name.
- **Dev test Opportunity "Test +lead screen" (Basheer K):** reassign,
  don't delete (it has Activity rows).
- **Marketing User on the people list (UAT smoke test, 2026-10-25):**
  Haroon and Basheer K saw the Marketing User on Target vs Actuals. The
  list takes every active SBU member except Admin
  (`TargetVsActualRepository.roster`), and that UAT user still had an SBU
  from before BR-ORG-03. Fixed on UAT by re-saving him in the User
  Directory (Basheer). Code fix to build: leave Marketing Users off the
  list even with an SBU, as `sbu_top_people` already does; it also feeds
  the Target & Coverage Planning roster (`_build_roster`).

### Target Planning: screen keeps its own copy of who sees the SBU target — not started (2026-10-10)

Found by the step 6c code review. Target Planning decides whether to show
the SBU target box from its own role list, separate from the server and
database checks. When the backend let Area Managers read the target, the
screen still hid the box until its list was changed too. Fix: the screen
shows the box whenever the server returns the target and hides it when
refused; only the backend holds the rule (its server and database checks
both stay). Other screens use the same own-role-list pattern, so decide
first whether to do this app-wide. Code: `TargetPlanningScreen.tsx`
`SBU_TARGET_VIEW_ROLES` vs `service.py` `_SBU_TARGET_READ_ROLES` and the
`sbu_target_read` policy (migration 0061).

### Opportunity stage change: check the required fields before the "Why this change?" pop-up opens — held back (Basheer, 2026-11-17)

- **What:** a "check only" call to the server before the pop-up opens, so the rep hears about a missing field (e.g. Demo Start Date) first and the rules stay in one place.
- **Why held back:** the typing-is-kept fix (`2ee250c`, 18 Nov) removed the lost-typing pain. Build this only if reps still find the Cancel-and-fill-in round trip a hassle (Basheer, 17 Nov).

### Product prices: four small follow-ups from the pre-E2E review — not started (Basheer, 2026-11-18)

Found in the pre-E2E review of `docs/Product-Pricing-And-Cost-Implementation-Plan.md`
steps 1–3. Pick up when prices are in real use.
- **Two Admins editing one product at once can overwrite each other's
  prices** — the second save wins without warning. Accepted for now: it will be
  rare (Basheer, 2026-11-18). Fix later if it happens: refuse a save made on
  an out-of-date copy of the product.
- **One extra product lookup per Opportunity line** — each line asks the
  server for its product's prices separately. Fine at today's sizes; make one
  call for all lines if a long Opportunity feels slow.
- **"No prices" arrives in two shapes** — the server sends nothing (null)
  for a role that may see none (Marketing User, or anyone but General Manager
  and Admin on the list), but an empty block (`{}`) for a role that may see
  prices when none are entered yet. The screens treat both as "draw nothing".
  Settle one meaning next time the product shape changes.
- **The role lists are written out in more than one place** (who edits prices;
  which role sees which levels, on the server and in the screens' wording).
  Fold into one list per side when a fourth role (an own SBU Manager level,
  plan D3) is added.

### Lead Source shows stored codes, not names — not started (Basheer, 2026-12-11)

- **What:** on the Opportunity page, the Edit form's Lead Source list and the Overview show the stored code ("COVERAGE_PLAN") instead of a plain name ("Coverage Plan"). Seen on Dev while capturing explainer video 8, 11 Dec.
- **Also seen:** Dev's list has three sources beyond the original ten: INDIAMART, CONFERENCE and META AD. Check whether UAT has them and whether they were meant to be added.
- **Code:** both places print the lead source's `name` field (`sales-os-app/src/screens/OpportunityDetailScreen.tsx`, Overview `Field label="Lead Source"` and the Edit form's menu), which holds the code. The New Opportunity form's list does the same (`QuickLeadModal.tsx`, found 26 Dec). When fixed, change REPEAT_ORDER to the plain name in `docs/UAT-User-Manual.md`.

### Won/Lost Opportunity: lock Overview and other edits too? — not started, undecided (Basheer, 2026-11-25)

- **Why:** found while deciding the Margin Report's D13 (25 Nov). On a Won
  or Lost Opportunity, only the stage and status are frozen and only the
  Splits tab is locked (Won: GM only; Lost: nobody). The Overview Edit
  (value, PO number and date, owner, dates), Stakeholders and Documents can
  still be changed by anyone who can edit the Opportunity, with no reason
  asked (read from `opportunity/service.py` and `OpportunityDetailScreen.tsx`,
  25 Nov). Products get the GM/Admin lock and reason with the Margin Report
  (`docs/Margin-Report-Implementation-Plan.md` D13, D13a–D13e).
- **Already safe:** every such change is in the history log (before and
  after, who, when); only the "why" is missing.
- **To decide:** which Won/Lost edits to lock to GM/Admin, and whether they
  use the same reason-only "Why this change?" pop-up.

### Opportunity product line: a short note per line (e.g. "2 probes, not 3") — not started (Basheer, 2026-11-24)

- **Why:** raised at the partial demo to the Cabio leadership team (24 Nov).
  An ultrasound machine's price includes its standard 2 or 3 probes, but a
  customer sometimes asks for fewer. The Opportunity line can't say so today.
- **For now (Basheer, 24 Nov):** the rep enters the quoted price on the
  machine's line and records the setup ("quoted with 2 probes") in the
  activity note, at Opportunity level.
- **Wait (Basheer, 2 Dec):** not before training (from 14 Dec, tentative) or while
  usage is low; the note wouldn't fix the margin anyway (the set's cost is
  still used). Phase 2's Quotation module handles one-offs with an exact
  margin (entry "Machine-and-probe sets in Phase 2"). Open: how often
  one-offs happen (ask Haroon? not decided).
- **The idea:** let the rep type a short note on a product or accessory
  line, shown under the product name. The database already stores a
  description on every line (today only the trade-in line uses it, as
  "Machine description"), so this is screen-only work, no migration.
- **Watch-out:** keep the Add product row uncluttered (Basheer's concern) —
  e.g. an "Add note" link that opens the box only when pressed. The items
  list now shows the description *instead of* the product name; it must
  show both.
- **Related:** a quotation module (setup, price and discount
  per quote, as in Salesforce CPQ or Dynamics Quotes) is beyond the signed
  Phase 1 scope — the PRD has quotations only as attached documents
  (B.2.13) — and is in the Phase 2 requirements (Basheer, 2 Dec). The GST question on selling a machine with fewer probes belongs
  to wherever Cabio makes its quotations and invoices, with Cabio's tax
  adviser (archive 24 Nov).

### Lost Opportunities with no product line: Sales Report win rate and the Lost rule — not decided (2026-11-13)

**The Sales Loss Report itself is built and tested on Dev (2026-11-28):**
`docs/Sales-Loss-Report-Implementation-Plan.md` (Traceability row 1.4). Its
D10 leaves the two questions below outside that plan.

Raised by the Small batch 12 Nov E2E (step 19). UAT read-only check, 13
Nov: 25 Lost Opportunities, 6 with no product line; the Sales Report
headline counts 19 Lost, so its win rate shows 68.9 % against 62.7 % with
all 25. Five of the six were closed from Lead although a quote or final
rate had been given; the machine was known. Two related questions are still
open and not decided: (1) make the Sales Report count Lost Opportunities
with no product line (Won is unaffected, it needs a line); (2) ask for the
product line when an Opportunity past Lead is marked Lost. (The Sales Loss
Report shows these six, plan D2.)

### Edit on a Won or Lost Opportunity cannot be saved — not started (2026-11-26)

Opportunity → Overview → Edit shows on a Won or Lost Opportunity, but Save
is refused ("Cannot change the status of a LOST opportunity", or "WON")
even when the status is untouched. Found in the Sales Loss Report pre-E2E
code review; read in code, not tried on screen. Older than that build
(commit `52ef342`). So a competitor or competing product cannot be added or
corrected after the loss, and the report's plan D16 clearing cannot be
reached on screen for an Opportunity already Lost. How: the screen always
sends `status_id` (`OpportunityDetailScreen.tsx`), the service then
validates it, and `opportunity/validators.py` refuses a Won/Lost status
before it checks for "same status". Option offered, not chosen: on a
"Competitor Won" loss, allow only the competitor name and competing product
to be added or corrected. BR-OP-09 stands: Won/Lost cannot be reopened, and
any administrative change to one must be in the audit history.

### Sales Loss Report: Owner box lists only the first 100 users — not started (2026-11-26)

`listUsers` (`services/masterData.ts`) asks for one page of 100, the
server's maximum, and the report's Owner box is filled from it. Beyond 100
users some owners cannot be picked; their Lost Opportunities still show with
"All owners". Dev had 12 active users on 25 Nov (inactive not counted).

### Sales Loss Report on iPhone: tapping the Zone box may zoom the page — left as is until iPhone users report it (Basheer, 2026-11-28)

On a phone the report's filter text is 14 px (plan D26). iPhone Safari
usually enlarges the page when a box typed into has text under 16 px; Zone
is the only typed filter. From the code review and usual iPhone behaviour;
not tried on an iPhone. Fix if reported: apply the smaller text to the
drop-downs only (`SalesLossReportScreen.tsx`, the style
`& input, & [role='combobox']` → `& div[role='combobox']`) and reword D26.

### Sales Loss Report: view by Product — not planned; build if the leadership team asks (Basheer, 2026-11-28)

It would show which of Cabio's products are lost most, and to whom. PRD
Appendix A.3.5 lists grouping by Product; the signed requirements list (v4
Grouped, Feature 1.4) does not. Today the report neither lists, filters nor
groups by Cabio's product. A Lost Opportunity with no product line would not
appear in such a view (6 of 25 on UAT, 13 Nov).

### Block an SBU change while the user owns open Opportunities in another SBU — not started (2026-10-04)

Rule decided: BR-OP-18 (`docs/Business-Rules.md`). Found when Basheer K
(moved Admin → SBU Manager, Imaging, on 3 Sep 2026) still owned an open
Critical Care Opportunity; fixed on Dev by hand 2026-10-04 (reassigned to
Nishad K V).
- **Save block (lighter option, Basheer 2026-10-04):** the user-edit save
  is refused with a message naming each blocking Opportunity; the admin
  reassigns on the Opportunity screen. No in-dialog owner picker.
  `organization/service.py` `update_user`; the dialog only shows the
  server's message.
- **Owner-change check on the server:** refuse an owner outside the
  Opportunity's SBU on edit (Admin/GM override), reusing
  `get_user_sbu_ids` in `opportunity/service.py` `update_opportunity`.
  Low priority — the screen's owner picker already prevents it.
- **One-time UAT check (read-only, Basheer's go-ahead on the day):** list
  open Opportunities whose owner's SBU differs from the Opportunity's SBU
  (owner not Admin/GM), so any existing stranded ones can be reassigned
  before the block goes live.

### Cross-SBU splits: clean up old ones, block on user SBU change — not started (2026-10-12)

A split share held by someone outside the Opportunity's SBU shouldn't
exist (BR-FIN-06), and new saves already refuse one. Found at the Target
vs Actuals E2E (G3, 2026-10-12): Vivek (Critical Care) held 50 % of
Imaging's "New USG m/c", so that share counted in the Imaging total but
showed on no card he or anyone could open.
- **How it got in:** the share was added 2026-07-05, before BR-FIN-06's
  block existed; BR-FIN-06 keeps existing participants on later saves.
  Vivek's SBU hasn't changed since the Audit Log started (2026-09-02).
- **Dev, read-only check 2026-10-12:** that was the only one. Basheer
  gave Vivek's share to Fazal the same day (E2E step G4b), so Dev now has
  none.
- **Still open:** (1) a one-time read-only UAT check for old cross-SBU
  shares (Basheer's go-ahead on the day), then he decides how to clean up
  any found; (2) moving a person to another SBU on the User Directory
  leaves their shares on open Opportunities behind — extend the save
  block in the entry above to cover split shares too (refuse, naming each
  Opportunity). The card's "team members' shares" note stays either way:
  it also covers shares within one SBU ("Target vs Actuals: Area Manager
  misses a member's share outside the team").

### Forecast by closing period — questions answered, plan not started (2026-10-01)

Latheef Bhai's request (Traceability 2.5, month/quarter half):
`docs/Discussion-Forecast-By-Closing-Period-2026-09.md`. All questions
decided except Q4, parked until reps correct Expected Closure Dates (only
3 of 112 open Opportunities had a future date). Common Opportunity
filter, lighter option; rule in both standards docs. Date catch-up is
tracked by `scripts/uat_closure_date_report.py`, run with the UAT
data-quality check.
- **Next:** write the implementation plan when Basheer says.

### Doc tidy-up 2026-10-04 leftovers — one item (2026-10-04)

- The untracked plan from another tool (Forecast-By-Closing-Period): fix
  it per the 2026-10-04 review, each edit shown before/after first, after
  the Plan vs Actuals E2E. (The Weekly-Follow-up-Report draft was replaced
  by `docs/Weekly-Follow-up-Daily-Hub-Implementation-Plan.md` and deleted
  2026-10-11.) (The third, Opportunity-Create-Form-Unification, was
  replaced by `docs/Win-Probability-Rule-and-One-Create-Form-Implementation-Plan.md`
  and deleted 2026-10-09.)

### Audit trigger: skip a missing parent only on DELETE — parked (found 2026-10-03)

Found by the Audit Trail Redesign `/code-review high`. The line-table
audit trigger (`alembic/versions/0059_audit_trail_redesign.py:103`) skips
the log row whenever the parent record can't be found. That is right for a
cascaded delete (the parent's own removal is logged) but too broad: an
add or edit with a missing parent would also go unlogged.
- **Risk: low.** The database link means a line can't normally be added or
  edited without its parent, so no history is lost today.
- **Fix when wanted:** change the check to `parent_rows = 0 AND TG_OP =
  'DELETE'` in a small migration (0060) that redefines the function. Touches
  Dev first; could ride with the combined UAT move.

### MUI good practice on phone, tablet and laptop — standard, review step, screen audit — decided, not started (2026-10-26)

Basheer, 2026-10-26: the phone fixes of 22–26 Oct fit the screen but don't
follow MUI's own way of doing it. Each table row is turned into a block by
hand-written CSS (`src/theme/phoneTable.ts`: header hidden, column names
printed from `data-label`, cells floated), cells are hidden with named
classes (`phone-hidden`, `phone-chevron`) although
`docs/Frontend-Implementation-Standards.md` §6.4 says style only through
`sx`, and the CSS reaches into MUI's internal class names. MUI's way is to
detect a phone (`useMediaQuery`) and show a list or cards there; no file in
the app uses it today (grep, 2026-10-26). Rule 10 (§6.6) says *that* a
table must fit a phone, not *how*.
- **Decided:** (1) write the MUI standard into the frontend standards and
  enforce it for every new screen from then on; (2) a review step before
  the commit of any change to how a screen looks, enforcing the phone
  layout check — today the measured phone check runs only before a
  feature's E2E (`cabio-e2e-testing`), so small UX fixes committed outside
  an E2E skip it. Basheer, 2026-10-26: the review step must be an
  automatic check that does the review itself, like the lint and the
  test suite — not a line in the commit message. Shape: (a) code rules
  added to the existing commit-time lint (`.githooks/pre-commit` → `npm
  run lint`), with today's breaches listed as a baseline so only new code
  is held to them (proposed); (b) no separate automatic browser test —
  the phone, tablet and laptop check is done in E2E testing (Basheer,
  2026-10-26); (c) what a machine can't judge — a review against the
  standard, and Basheer looking at the screenshots (proposed); (3) Option A: the 25–26 Oct phone fixes for Target &
  Coverage Planning and Rate Hospitals go to UAT as built (they fit at
  390 px) and are redone to the new standard in the audit.
- **Laptop and tablet too (Basheer's concern, 2026-10-26).** A first code
  scan (grep, 2026-10-26, `sales-os-app/src`, .tsx files) suggests the
  laptop view has drifted as well: 562 lines with a hard-coded hex colour
  across 35 files — 64 distinct colours, mostly the same few greys
  repeated (`#9ca3af` 125 times, `#f3f4f6` 111) (§6.5 and §6.7 say colours come from the theme; see also
  `statusColors.ts` below), 406 lines with a hand-set font size instead of
  the theme's text styles, pop-up forms that stay a floating box with a
  32 px dimmed margin on a phone (326 px wide at 390 px; `FormModal.tsx`
  caps them at 28rem and never switches to full screen — MUI's guidance
  for long forms on a phone; read from the code, not yet seen on a
  phone), and 2 files still using `className`. Counts
  are pattern matches, not reviewed findings.
- **Filters and search boxes (Basheer, 2026-10-26):** every filter has a
  visible name above it (MUI: "Select always needs an accessible name");
  an "All …" choice shows inside the box, not as the name; a search box
  starts with a magnifying glass and gets an ✕ once typed in. Done on
  Rate Hospitals 26 Oct (`ZonePicker` gained a `placeholder`). Proposed
  for the plan: a built-in filter style on the shared zone box (name
  "Zone", "All Zones" inside) so zone filters change in one place; its 3
  filter uses switch to it (Account Management, Pipeline, Rate
  Hospitals), its 5 form uses (Add/Edit Hospital, Territory Map, User
  Directory ×2) stay as they are. Account Management and Pipeline are
  fixed when next changed or in the sweep, not now (Basheer, 2026-10-26).
- **Planned 2026-10-26:** `docs/MUI-Good-Practice-Implementation-Plan.md`
  (all decisions Basheer's, D1–D17). It supersedes this entry where they
  differ: no baseline — any changed screen file must follow the whole
  standard (D10); the three phone-fix screens are redone on the new
  shared parts before their commit, not shipped as built (D17); standard
  written as Frontend standards §6.11 on 26 Oct. The order below is
  superseded too.
- **Proposed order (superseded):** yardstick section in the frontend
  standards (phone, tablet and laptop) → Basheer approves → one shared
  table-on-laptop, cards-on-phone building block → screen-by-screen review
  of 22 screens and 30 shared components (counted 2026-10-26) with
  screenshots at phone, tablet and laptop width, findings sorted by what
  users would notice → fixes in batches, one screen at a time. The review
  is an expensive job: scope and time shown before it starts. Handed to
  Plan & Chore to plan (Basheer, 2026-10-26); built in Build & Test. Overlaps the
  front-end consistency audit below and `statusColors.ts` — fold them into
  one plan.
- **Found 28 Oct (Part 2 pre-E2E review): one shared screen header** —
  moved to "Front-end standardisation fixes, by screen" below (1 Nov).

### Front-end standardisation fixes, by screen — not started (Basheer, 2026-11-01)

One list of what each screen still owes the Frontend standards (§6.6 item
7 back button, §6.11 rules 1–9). A screen is fixed **whole** the next time
it is committed — the commit check refuses a changed screen otherwise
(MUI plan D10) — so use this list to see what a screen's commit will have
to clear. Remove a screen from here when it is committed clean.
- **How to refresh the counts:** `node scripts/check-mui-standard.js --all`
  in `sales-os-app/` (report only). Counts below are from 1 Nov 2026,
  `.ts`/`.tsx` files only; rechecked the evening of 1 Nov after MUI round
  1 steps 4–7, which cleared Opportunity Detail, the Customers list,
  Product Catalog, Daily Activity Report, Next Actions (screen and panel)
  and the Close Next Action pop-up (25 files, 400 lines left). Rechecked
  2 Nov after the Opportunity Pipeline screen was cleaned (`a07e97d`,
  49 colours + 26 text sizes): 24 files, 325 lines left. Customer
  360 is left out: its MUI round 1 is done (`6a417cb`).
- **Not seen by the check, so listed by hand:** the back button and arrow
  rules (§6.6 item 7, §6.11 rules 8–9), a filter's name above its box, a
  label on every drop-down. Plan & Chore was asked (1 Nov) to add the
  arrow checks to the commit check.

**Account Management → Projects list** (`ProjectDirectoryScreen.tsx`)
- 41 typed colours, 25 typed text sizes.
- Row chevron at line 556 has `#9ca3af`.

**Brand Target Tracking** (`BrandTargetTrackingScreen.tsx`)
- Year arrows at lines 384 and 388 are typed ◀ ▶ characters; switch to
  chevron icons in `IconButton`s with "Previous year" / "Next year"
  labels (§6.11 rule 8). Since 2026-11-28 the commit check refuses the ◀,
  so the screen's next commit must fix both. No other breach found by the
  check.

**Territory Admin** (`TerritoryAdminScreen.tsx`)
- 2 typed text sizes. The ▶ at line 205 marks an expandable row, not
  previous/next, so it can stay.

**Old screens in `App.jsx`** (not checked by the script, which reads
`.ts`/`.tsx` only)
- Three "← Back to …" links (lines 3487, 7789, 8161 on 1 Nov) in the old
  Tailwind-era file; not checked whether any is still live.

**Screen header, `DemoApp.tsx`**
- The white title strip is written out 13 times (grep, 28 Oct) — one
  shared header part (moved here from the MUI good-practice entry above).

**Found in MUI round 1 steps 5–7 (1 Nov), not fixed**
- A line spacing of 1.625 has no theme name; it is typed in 3 places
  (`ActivityTimeline.tsx:126`, `DailyActivityReportScreen.tsx:102` and
  `:113`). Name it in the theme the next time one of those is touched.
- The Log Activity "Logged For" box is now named, nothing more. Whether
  a manager may close another person's next action stays an open question.
- Check whether the Frontend standards and Process-Improvements wording
  still says the person box shows "Me (default)" — the Close Next Action
  pop-up shows "Me (default)" or "Same person (default)"
  (`CloseReminderModal.tsx:627`).

**Other screens** (typed colours / typed text sizes)
- Marketing Lead Review Queue 15 / 11; Marketing Lead Entry 9 / 7;
  Opportunities On Hold report 7 / 4; Audit Log 1 / 5; Product
  Performance report 3 / 3; User Directory 0 / 1.

**Shared parts and helpers** (typed colours / typed text sizes)
- Quick Lead pop-up 16 / 10; Activity Timeline 14 / 11; Reminder row
  15 / 7; Activity comment thread 8 / 7 and Marketing Lead comment
  thread 8 / 7; Help drawer 8 / 6; Opportunity Items list 8 / 6;
  Opportunity Item Add row 9 / 3; Urgent Notification dialog 5 / 4 (+ one
  `style`); Error boundary 5 / 4; Login screen 3 / 2; Marketing Lead Reassign pop-up 1 / 1;
  Business Potential chip 0 / 1.
- Helper files, colours only: `utils/activityTypes.ts` 13,
  `utils/businessPotential.ts` 4, `utils/marketingLeadMilestone.ts` 4.

### Marketing User sees only the Marketing module — built 2 Dec 2026; leftovers below (6 Nov 2026)

**Plan:** `docs/Marketing-User-Access-Implementation-Plan.md` (Approved
30 Nov, D1–D8); rule BR-ORG-05; E2E plan
`docs/Marketing-User-Access-Manual-E2E-Test-Plan.md`. Built 2 Dec on the
Build branch by the parallel Build session (moved from Build & Test); on
`main` 3 Dec (`e1d49d7`). Manual E2E passed on Dev 3 Dec (25 of 25); the
leftovers below stay open, so the entry stays until they are done or
dropped.

Leftovers from the build and its review (2 Dec; none blocks the E2E):
- A Marketing User's hidden screens (My Work, Pipeline, Customers,
  Product Catalog) are still mounted and make background calls the server
  now refuses. Silent (no sign-out), but noisy in the logs. Fix: don't
  start those calls for a Marketing User.
- `get_user_role_name` is copied into the activity, opportunity and project
  repositories (`activity/repository.py:319`, `opportunity/repository.py:129`,
  `project/repository.py:75`); move to one shared helper.
- No guard test for a router route hidden from the API schema; none exists
  today (the check lists routes from `app.openapi()`).
- Fixed at build, kept for the record: Edit Opportunity showed a blank
  field for a saved Marketing User owner or referrer (`f9b7329`).

The text below is the original 6 Nov entry, kept for the record.

Basheer (6 Nov): a Marketing User is an anomaly. They should see only the
Marketing module (today just the Marketing Leads entry screen, more to come)
and be blocked from every user list in the app. Needs a proper plan before
any more code.

Done so far (the filter-only part, 6 Nov): `listRepUsers` in
`masterData.ts` leaves Marketing Users out of the list; used by the rep
filters on Customer with No Activity, Stagnant Opportunities, Opportunity
Pipeline (owner), Daily Activity Report (team member) and My Work
("Showing", which had its own inline check from `ec8b9e2`). Frontend only.

Left for the sweep (read 6 Nov, all 17 places that fetch the user list):
- Pickers where a person is chosen for a record, 8 places: Opportunity
  owner (Quick Lead pop-up, Opportunity Edit pop-up), Opportunity Splits
  tab, project owner (Customer 360, Project Directory), next-action
  assignee (Log Activity, Close Reminder). Not checked: whether the server
  already refuses a Marketing User as owner. Next-action pickers ask for
  the "all users" list, so every role sees Marketing Users there; the
  others only Admin and General Manager.
- Lists that need everyone, to be decided case by case: User Directory
  (must keep Marketing Users), the approver and "colleague who referred it"
  pickers on the Quick Lead and Opportunity Edit pop-ups.
- Server side: a rule on `/users` and the other lists, rather than each
  screen filtering. Target vs Actuals people list (entry above, 25 Oct).
- Marketing Lead pop-ups already leave them out (`NON_REP_ROLES`).

### Team Targets: let the GM (and Admin) see reps' targets, view only — waits for the leadership demo (Basheer, 4 Nov 2026)

Found in the Tabs E2E (section C2, 4 Nov). On Team Targets the GM and Admin
see only the Area Managers (`get_team_targets` → `sbu_top_people`; plan D45),
because the tab divides the SBU target among the first level below it. A rep's
target is set by their Area Manager out of that Area Manager's own figure, so
the GM can't see it there, though Team Plans does show reps' plans. Basheer
would like the GM to see them, view only, "just like Team Plans". **Decision:
not now.** Basheer demos the revised Target & Coverage Planning screen to the
Cabio leadership team first; build it only if they ask.

If asked, the shape proposed 4 Nov (not yet answered by Basheer): reps as
smaller, button-free lines under their Area Manager, left out of the Total
(else they would be counted twice against the SBU target); shown to Admin as
well as the GM; same in the Year view. Example (Dev, 3 Nov): Critical Care
Oct–Dec 2026 Arun Adarsh ₹100.0 L with Vivek ₹90.0 L under him. Needs the
server to send the second level (today it sends one) and both Team Targets
cards (`TeamTargetsPanel.tsx`, quarter and year) to draw it. Related: "Target
Planning: GM can't change a target set below them" above.

### Front-end consistency audit — parked, undecided (raised 2026-09-30)

The 2026-09-30 deal-edit bug came from duplicated screen code: the deal
form exists in about four separate copies (Customer 360, Project Directory,
Opportunity Detail, QuickLeadModal — e.g. Fast-Track, PO Number, Loss/Hold
Reason each built 3–4 times), so fixes and fields reach one copy and not
the others (the Project field exists only on Customer 360's copy). The
three largest screens are ~1,400–2,000 lines each. Server-side rules are in
one place and well tested; the problem is in the screens. Basheer's concern:
maintainability once handed to the customer's IT team.
- **Prevention (proposed):** one shared edit form per business object; a
  "never copy a form" rule in `docs/Frontend-Implementation-Standards.md`
  checked at code review; an automatic check flagging the same form field
  in more than one screen.
- **Options (not chosen):** *Lighter (recommended)* — focused audit of
  the screens for duplicated forms/logic (~half a day), ranked findings,
  fixes in batches of ~1–2 days, deal forms first. *Heavier* — full
  consistency review of server and screens against all standards docs,
  several days before fixing starts.
- **Order (proposed):** the deal-edit hotfix above first (it already
  removes two copies), then the rule and check, then the audit.
- **Create forms: resolved 2026-10-14/15.** Every way of creating an
  Opportunity now opens the one create form (`a76b02d`, `86dd1a3`); the
  rule is in `docs/Frontend-Implementation-Standards.md` §6.2. **Edit forms:
  resolved 2026-10-01** — the Customer 360 and Project Directory copies
  were removed (`a430152`); only Opportunity Detail edits an Opportunity
  (code checked 2026-10-26). Still open: other objects' forms.
- **Kept separate from the MUI clean-up** (Basheer, 2026-10-26): it is
  about how the code is organised, not how screens look
  (`docs/MUI-Good-Practice-Implementation-Plan.md` D6).

### Code and UI checks — minimal-effort trial (Basheer, 2026-10-28)

Raised after three missed conventions in one day (MUI, activity types,
time zones). Aim: find repeated code and hard-typed lists with free tools,
not a project of its own. **Cap: about one working day in all; if it grows,
stop and ask.** Show scope first (expensive-job rule); read-only until then.
- **Step 1, read-only trial (a couple of hours, estimate not counted):**
  `jscpd` (repeated code, both languages), `knip` (unused code, frontend),
  `vulture` (unused code, backend). Plus a search of the code for reference
  data typed in as fixed lists (stages, statuses, activity types, zones,
  SBUs, hold reasons) against what the Dev tables hold. One ranked report
  for Basheer; nothing fixed in this step.
- **Step 2, guards only for what hurts:** each tool's count today is the
  baseline; the check fails on *new* problems only. Old ones are fixed when
  a screen is next touched (as the sweep entries above). Cheapest first:
  ESLint complexity and `jsx-a11y` (labels, contrast) are switched on in the
  existing ESLint config; ruff already runs on the backend.
- **UI, kept small:** `jsx-a11y` first; then one Playwright check that
  opens a few key screens at 390, 768 and 1280 px and fails on sideways
  overflow (the by-hand section G measurement). Needs a test sign-in and
  steady Dev data — the real cost. Storybook only later, if the customer's
  IT team will maintain the UI.
- **Not covered:** none of these judge whether a design is good, and none
  knows Cabio's own lists; the reference-data search is what catches an
  activity-type slip. A rule like "each filter has its name above it"
  needs its own small check, like `check-mui-standard.js`.
- Overlaps "Front-end consistency audit" above and the screen-header
  sweep item; fold into one plan if it goes ahead.

### Backend dependencies: finish the SQLAlchemy cap follow-ups (found 2026-09-27)

The `<2.1` cap is in `backend/pyproject.toml` on `main` (`0ffe00c`,
2026-10-03; fresh install resolves to SQLAlchemy 2.0.54). Why: 2.1 makes a
plain `postgresql://` URL use the psycopg 3 driver, which isn't installed,
so the app crashes at startup — hit on the UAT Render build 2026-09-27.
**Left to do:** (1) done 2026-10-25 — the UAT Render Build Command is back
to `pip install .` (UAT move, SQLAlchemy 2.0.55); (2) the other
open-ended dependencies — that build also jumped FastAPI, Starlette and
others to versions never tested here; now covered by the next entry.
Details: Progress-Archive 2026-09-27 "UAT move".

### Exact version list for the server's Python libraries (agreed 2026-12-26, Basheer)

`backend/pyproject.toml` gives minimum versions only (SQLAlchemy alone has an
upper limit), and Render runs `pip install .`, so a new build can pick up
versions never tested here. **To do:** keep a list of exact, tested versions
in git, including the libraries that ours bring along, and have Render
install from it (needs a Build Command change on Render, recorded in
`docs/Deployment-Topology.md`). Do it as its own job, not with the screens
library update, so a break can be traced to one change. Settle the Python
version first or together (next entry): the list should be made on the
version Render runs.

### Pin one Python version everywhere, then upgrade to 3.13 — after 2 Oct (raised 2026-09-27)

The local Dev venv is Python 3.11.9 only because that's what it was built
with; `backend/pyproject.toml` says `requires-python = ">=3.11"` (a
minimum, not a pin) and ruff targets `py311`. Nothing in the repo pins the
servers' version — no `.python-version`, `runtime.txt` or `render.yaml`,
and `docs/Deployment-Topology.md` doesn't mention it — so Render Dev/UAT
likely run Render's own default, possibly newer than the laptop. That's the
same class of laptop-vs-fresh-server mismatch as the SQLAlchemy 2.1 crash
above. Pinning one version everywhere matters more than which version.
**To do:** (1) check which Python the Render Dev and UAT services actually
run (Render dashboard); (2) pick a version — 3.13 suggested (mature package
support; 3.14 needs a compatibility check first, `psycopg2-binary` wheels
especially); (3) rebuild the local venv, run pytest/ruff/tsc/lint; (4) pin
it on Render (`PYTHON_VERSION` or a `.python-version` file), in
`pyproject.toml` and ruff's `target-version`, and record it in
`docs/Deployment-Topology.md`. Do it in its own window, not mid-feature.

### Automatic tests for the privacy (RLS) rules against a real test database — after 2 Oct (raised 2026-09-27)

The backend suite (1,039 tests, ~17 s) runs against a mocked database, so
it can't check the row-level security policies that live in Postgres —
"a salesperson can't read a colleague's plan", "a manager can read their
reports' rows but not across SBUs". Today these are checked only by
`/code-review`, manual E2E, and ad-hoc read-only queries on Dev. The
cross-SBU leak fixed in `0054` was caught by code review, not by a test.
Basheer's question on 2026-09-27 ("is 1,000+ tests too many?") concluded:
don't cut tests; the gap is this missing kind.
**To do:** a small suite (roughly 20–40 tests) against a disposable local
Postgres in Docker (Docker Desktop is already installed for
`scripts/regen_physical_schema.ps1`, which only borrows the Postgres image
for `pg_dump`; a throwaway database container would be new), migrated
to head, impersonating each role via the three `app.current_*` settings. Start with `target_plan`,
`target_plan_brand_split`, `target_plan_account` and the opportunity/
activity policies. Must never point at the shared Dev or UAT database.
Side note: `tests/test_persistence.py`'s fixed table/relationship counts
break on every schema change; consider replacing them with a check that
every model maps and every relationship resolves, without a hard-coded
total.

### A software development crew of agents — not started, three questions open (Basheer, 2026-11-29)

Basheer's words: "My quest is to build a software development crew of agents."
**Proposal (Claude's, not decided):** grow it one specialist at a time, with
Basheer as approver: (1) read-only helpers that check and report; (2) helpers
that write, each in its own copy of the code; (3) direct hand-overs between
sessions (`docs/Session-Handoff-Implementation-Plan.md`, a Draft on 29 Nov);
(4) a lead agent that runs a feature from approved plan to ready for his test,
last of all.

| Role | Done today by | Possible next step |
|---|---|---|
| Planner and records | Plan & Chore session | A helper for the paperwork after each push |
| Builder | Build session, or Build & Test | Separate screen and server builders, later |
| Reviewer | `/code-review` | A read-only specialist for access rules and database changes |
| Tester | Build & Test; Basheer runs most steps | An automated tester, once a throwaway database exists (RLS tests entry above) |
| Release | Basheer and Claude, from a move plan | Stays with Basheer |
| Coordinator | Basheer | A lead agent, last |

**Risks:** more agents means more reports and questions for Basheer (121
corrections in 40 sessions, 18–26 Nov, about half hand-sorted as unclear first
explanations, estimate; Progress-Archive 27 Nov); one agent saying "Basheer
approved" is not his approval; unsupervised testing must not touch the shared
Dev database or UAT; each helper adds to usage.

**Open questions for Basheer** (recommendation in brackets):
1. What should the crew save first: his waiting time, his testing time, or
   faults reaching his testing, such as the three screen faults of 28 Nov?
   (Faults reaching him.)
2. What may happen without his yes, e.g. a helper reviewing and reporting by
   itself but not saving code? (Commits, database changes and anything on UAT
   stay with him.)
3. Which helper first: the access-rules reviewer or the paperwork helper? (The
   reviewer: it changes nothing and covers where a miss costs most.)

**Next:** once answered, Plan & Chore writes the plan, after reading the current
Claude Code documentation on helper agents and agent teams.

### Basheer's own task: allow read-only commands without permission prompts (2026-09-24)

Basheer plans to do this himself, so Claude shouldn't do it unasked; mention
it when permission prompts come up again. Add look-only commands (`git
diff/log/show/status`, `grep`, `ls`, `cat`) to the approved list so read-only
work such as the background `/code-review` agent stops prompting. Anything
that changes files, databases or git history keeps prompting. Routes: run
`/fewer-permission-prompts`, or edit `.claude/settings.local.json` (personal),
not the shared `.claude/settings.json`.

### Live production database backup — deferred until go-live (2026-09-14)

PRD 10 (System & Architecture Constraints → Security & Compliance) asks for a
backup/DR routine on the live database; today a tested, working one exists
only for UAT (`scripts/backup_uat.ps1`). Surfaced during the Phase 1
Completion Sprint Plan prioritization, 2026-09-14. **Basheer's call: not
urgent yet** — there's no production environment to back up until go-live,
which is at least 2 weeks out. No code work needed now. **When it's time:**
the UAT script's pattern (Docker-based `pg_dump`, self-starts/stops Docker,
keeps the 14 newest dumps locally) is already built and verified — extending it to Prod
is a fast follow, not new engineering.

### PIN Code → Zone auto-mapping — parked for Phase 2 (2026-09-14)

PRD 6.2 (Geographic Coverage & Ownership Mapping) asks for a hospital's Zone
to be derived automatically from its PIN code. Today it's picked by hand
when the account is created (`account.zone_id`, direct field, no PIN-code
lookup anywhere). Found during the Phase 1 Delivery Scorecard walkthrough,
2026-09-14. **Basheer's call: not for Phase 1** — minimal data entry is the
priority, and building this would mean replicating the full Kerala/
Karnataka postal-code-to-zone mapping table inside the system, which isn't
worth it yet. Revisit if/when PIN-code coverage data becomes available or
the manual picking becomes an actual pain point.

### Reports never implement split-weighted attribution (ADR-003 vs. actual build) — found 2026-09-22

`docs/ADR.md`'s original Split design (ADR-003) says explicitly: "A
unified Opportunity with split credit prevents 'double-counting' in
organizational rollups... Revenue rollups must calculate `Value ×
Split%`." No reporting query actually does this — `reporting/repository.
py`'s `_apply_owner_scope` (used by Product Performance, Pipeline Report,
and Sales Report alike) filters strictly by `Opportunity.owner_id`'s team
membership, never joins `Split`, never reads `split_percentage`. A deal
someone holds a Split on is fully visible to them on the plain Pipeline
board (RLS's `cabio_app_has_split()` carve-out, per ADR-013) but doesn't
count toward their numbers on any report at all — not even partially.

**Found while building Product Performance's Brand drill-down** (see
`docs/Progress-Archive-2026-09.md`'s "2026-09-22" entry) — surfaced as a
report-vs-drilled-list count mismatch, not from a report-accuracy
complaint. **Deliberately not fixed** — Basheer's call was to keep the fix
narrow (make the drilled list match its own report's existing count,
`owner_team_only` in `opportunity/repository.py`) rather than build full
split-weighted attribution into reporting now, which is a materially
bigger, separate piece of work (every report's headline numbers, not just
one filter). **Needs Basheer's/Haroon's call:** should reports actually
implement `Value × Split%` per ADR-003's original intent, or was that
design superseded and never formally revised? Either answer is a real
decision, not an engineering default. **Asked Haroon 2026-09-29** (Basheer,
while approving Plan vs Actuals Tracking, whose scorecard follows
whatever the reports do). **Decided 2026-10-07 (BR-FIN-09): per-person
figures use split %, group figures count once.** Target vs Actuals is
done in its own plan (step 6b). Remaining here: the Sales Report,
Pipeline Report and Product Performance per-person views and their
click-through lists — need a short plan, and go to UAT together with
Target vs Actuals.

### Product Catalog Brand/Category/Model: Done 2026-09-23, two minor clean-ups left

Built `cd0d8ab`, full manual E2E pass complete 2026-09-23 (all 30 steps
PASS, `docs/Product-Catalog-Brand-Category-Model-Manual-E2E-Test-Plan.md`),
bugs fixed in `e1aaba4`/`bc460a4` — Feature 4.1 flipped to Done. On UAT
since 2026-09-27. Left over, none blocking:
1. ~~**Haroon's spot-check of the UAT catalog.**~~ **Done — names fixed
   on UAT (Basheer, 2026-10-16).** He
   reviews the Brand/Category/Model lists and confirms or corrects seven
   names copied verbatim from his own corrected sheet: "Kolkatta",
   "Boyils", "Vital Signe Monitor", "IX Nelcore" vs "iM50 Nellcore",
   "SE- 1515", "CX 10". Any fix is a rename in Product Catalog (Admin), no
   migration.
2. **Orphaned ECG Cable brochure** — the one Document ("Brochure") still
   attached to the inactive ECG Cable product, and to no account/project/
   opportunity, so no screen shows it any more. Decide: move it onto an
   active product, or accept it as retired with the product.
3. **E2E test data in Dev** — "E2E Test Brand"/"E2E Test Category" (+ model,
   and product if one was saved), "iM90 Test"/"iM91 Test" models and the
   "EDAN iM91 Test ECG Machine" product. Deactivate when convenient —
   from the Product Catalog's Deactivate button once the Product Deactivate
   feature is on Dev (`docs/Product-Deactivate-Implementation-Plan.md`).

### Vendor pipeline report — "Export to Excel" for Admin/GM (requested 2026-09-26)

Haroon: brand vendors ask Cabio, as their distributor, for a quarterly
pipeline report in their own Excel layout. SonoScape first; EDAN and others
to follow, possibly in different layouts. Sample layout (headers only):
`docs/Master List for Q4 2026- Cabio Kerala.xlsx` — one row per product
line on a deal: SN, Distributor, City, Customer Name, Customer Type I,
Customer Type II, Purchase Type III, Decision Maker & Contact, Area, Model,
Qty, Total Amount, Order Status, Estimate Close Time, Last Visit Date, Next
Follow-up, Main Competitor, Won with PI No., Lost with Reason.
- **Scope:** not in the signed Phase 1 requirements; closest future-phase
  item is 17.3 "Vendor/OEM Mgmt" (Contracts folder, "Cabio Sales OS
  Requirements list - backlog grouped.pdf": installation base report,
  target vs actuals, …). Client-visible as Traceability "Requested by
  Cabio leadership — to be built" #3.
- **Until the button exists:** `scripts/vendor_pipeline_report.py
  --brand SonoScape` (read-only UAT, ask Basheer first; writes to the
  Desktop, refuses to write inside the repo). The catalog cutover is on
  UAT since 2026-09-27; `--sbu Imaging` also lists open deals with no
  product. Adds a Sales Owner column (vendor asked, 2026-09-26). First
  SonoScape run 2026-09-27: 39 deals, 40 rows (Progress-Archive
  2026-09-27 "UAT move").
- **Haroon's answers (2026-09-26, filled sample
  `docs/Master List for sample.xlsx`):** all open deals; no amounts (Total
  Amount, PI No., Lost Reason blank); Customer Type I = Private/Government;
  City = district; Area = hospital department (GI, Cardiac, …); Customer
  Type II = New/Replacement; Purchase Type III optional (e.g. Expansion).
  Still open: medical colleges — Private or Government?
- **Going forward:** an "Export to Excel" button for Admin/GM, pick vendor
  (brand) + quarter. Options: **lighter** — one fixed export with all the
  standard deal columns, rearranged by hand per vendor; **heavier** — a
  saved column layout per vendor, file comes out ready to send.
  Recommendation: decide once a second vendor's format (EDAN) is in hand.
- **Column coverage today:** filled from existing data — City (the
  hospital's district zone), Customer Name, Customer Type I (from
  `account.customer_type`), Model, Qty, Order Status, Estimate Close Time,
  Last Visit, Next Follow-up, Sales Owner. Partly — Decision Maker (only
  if a contact is linked to the deal), Customer Type II ("Replacement"
  only where the deal has a trade-in line), Main Competitor (keyword search
  of visit notes; a field exists only on Lost). Not recorded anywhere —
  Area (department), New/Replacement in general, Purchase Type III.
  **Decision needed (Haroon):** add these as deal fields, or fill by hand
  per report; a proper Competitors field on open deals. Trial findings
  (31 of 70 open Imaging deals with no product, etc.): Progress-Archive
  2026-09-26 "Vendor pipeline report: trial run". No export feature exists
  anywhere in the app yet.

## Deferred / undecided items

- **Target figures with three levels, SBU Manager → Area Manager → rep
  (Basheer, 13 Dec 2026; not built).** Target vs Actuals rolls Won up one
  level only: with an Area Manager reporting to the SBU Manager, the reps'
  Won is missing from the SBU Manager's team Won and reps check, and the
  Area Manager's row shows no team figures. Dev has no such chain (read-only
  check, 12 Dec); UAT not queried. From the 12 Dec code review of the
  Target Plan Fixes (`planning/service.py`, team roll-up).

- **Follow-ups, personal scorecard and leaderboard inside the app (Haroon's
  request via Basheer, and Basheer's ideas; 30 Dec 2026; not started; preview
  page made, Basheer shows it to Haroon 31 Dec; a plan is needed before any
  build).** Three parts, scorecard first: (1) **Personal scorecard**, proposed as a
  "My Scorecard" tab on My Work. Aim (Basheer): the 20% of best practices that
  give 80% of the benefit in closing Opportunities; a helping hand, not a
  chore; new joiners included; Opportunity and customer names open the record.
  Claude's suggestions, not yet decided: three suggestions at a time, each with
  its reason; "Not yet" hides one for a week; no scores or red marks; the app
  never moves a stage itself; managers use "Showing". First checks: stage behind
  the notes, no recent customer contact, product and value missing. In the
  trial Claude read the notes by hand; how the app would do that is open.
  Trial and preview: Progress-Archive 30 Dec. (2) **Manager's message to a person**,
  instead of WhatsApp and phone: no customer needed (a Manager Note needs one
  today), optionally linked to a target, plan, customer or Opportunity, with a
  reply, due date and Done. (3) **Leaderboard**: best practice first, Won
  against target later. To decide: which checks; whether it goes on My Work;
  whether people see each other's results (training plan D21 shares figures
  privately); whether phone notifications or email are needed.

- **Show who a Manager Note is for (Basheer, 23 Nov 2026; not started, no
  design yet).** On the Customer 360 and Opportunity Activity tabs a Manager
  Note shows only the manager who wrote it, never the rep it is about; the
  reader can tell only if the note's own text names the person (found in
  Manager Note privacy E2E step 20, Aster DM: written by Shruthi, for Fazal,
  and only the text said so). Since notes are now private this matters more:
  a manager can't see why a note is, or isn't, shown to them. Likely a small
  screen change, such as "To: <name>" on Manager Note rows. The data is
  already there: `ActivityTimeline.tsx:115` shows `created_by_user` (the
  writer) and keeps `activity.user` (the rep it is about) for old rows only.
  Not part of the privacy plan (D7: no screen change).

- **My Work and Next Actions: the next-actions lookup is slow (UAT
  read-only check, 12 Nov 2026; decide after the small batch is on UAT).**
  The rule that decides which next actions a person may see scans the whole
  Activity table twice. Two ways to speed it up, neither built:
  *Option 1* — load each next action's Activity details in a second lookup
  (`selectinload` instead of `joinedload` on `Reminder.activity`): small and
  safe; on UAT data, 13 people, 696 next actions, 0 responses differing,
  per-person median 346 → 262 ms (about 24 %), 12 of 13 people faster; about
  85 ms off the whole My Work request (estimate, not measured). *Option 2* —
  rewrite the `reminder_select` rule in a form the database plans better
  (such as `EXISTS`): removes the first scan, but it changes a security rule
  on a shared table, so it needs a migration, a plan, a before/after check of
  what every person sees, a Physical-Schema regeneration and a separate UAT
  apply. Numbers: Progress-Archive 12 Nov.

- **Alert Latheef Bhai when Haroon submits a plan (deferred, Basheer,
  2026-11-06).** Target & Coverage Planning: when someone with no manager
  submits a plan, nobody gets the bell (Annual Target plan D18, D69), and
  Latheef Bhai finds it in Needs Your Approval. Left out of the training
  plan for now. Building it would reverse D18 and D69, and on UAT Irfan's
  plans would alert Latheef Bhai too, not Haroon.

- **The server doesn't check who closes a next action (found 2026-10-16,
  next-action rules pre-E2E review; deferred).** Every screen offers
  "Close" only on one's own next actions (Next Actions screen, the
  Opportunity's Next Actions tab, "Why this change?"), or on the "logged
  for" rep's in Log Activity. But the close request itself
  (`PATCH /reminders/{id}`, since Sprint 2) accepts any next action and
  any "logged for" person, so someone calling the server directly could
  close a colleague's or record the close under another name. Fixing it
  means a server rule for who may act for whom (managers for their reps),
  the same question as Log Activity's "logged for" — decide both together.
- **A new hospital starts with a next action — revisit if unused hospitals
  grow (Basheer, 2026-10-16; deferred).** BR-ACC-05 was withdrawn before
  it was built (`docs/Next-Action-Rules-Implementation-Plan.md` D21):
  Haroon was not keen on a mandatory first activity when a hospital is
  added, and the "+ Add Hospital" shortcut inside the New Opportunity
  form saves the hospital at once, so cancelling the Opportunity leaves
  it with nothing. Ways considered: remove the shortcut (reps add
  hospitals only from Customer Directory), or save the hospital and the
  Opportunity together in one step. Revisit if the data-quality check's
  "hospitals not used yet" (36 on UAT, report 13 Oct, section 9) keeps
  growing after the next-action rules reach UAT.

- **Annual view roster on Target Planning (Basheer, 2026-10-06; deferred).**
  The "who hasn't started" roster (`docs/Target-Coverage-Roster-Implementation-Plan.md`)
  shows on the Quarter view only. The Annual view already lists each
  person's four quarters, but only for people with at least one plan that
  year; the upgrade, if needed, is to list people with no plan all year
  too. Deferred because plans are made and approved one quarter at a time.

- **Home page takes ~2 s on UAT (Basheer, 2026-10-06; undecided).** A hard
  reload fires ~30 API calls at once; with the 5 + 5 pool on the free tier
  most take 1.5–3 s (median ~2 s, measured as Om Hiremath after the Next
  Actions hotfix). Query audit done 2026-10-06
  (`docs/Query-Load-Fixes-Implementation-Plan.md`); still to decide: fewer/combined calls on
  the home page, or a bigger tier (see `docs/Deployment-Topology.md`,
  "Database sizing and connection pool").

- **Reopened Next Action keeps its old closing note (Basheer, 2026-10-05;
  undecided).** The back-end accepts reopening a completed Next Action
  (BR-ACT-05 allows it, `ReminderService.patch_reminder`), but no screen
  offers it and the old closing activity is not cleared. Decide: remove the
  reopen path, or make reopening clear the closing note. Read-only check
  2026-10-05: 0 open reminders carry a closing activity on Dev (24 open) or
  UAT (610 open). The Next Actions list query was written so a reopened row
  would still show its note (separate lookup, never fired today).

- **Insights Dashboard E2E test plan (Basheer, 2026-10-05).** The dashboard
  is built (Batch 1a `d7a0e6f`, Batch 1b `087c284`, Product breakdown
  `34d0170`) but has no written manual E2E plan. Write the full plan
  together with the Plan vs Actuals verification plan, after the Plan vs
  Actuals redesign is finalised.

- **Salesperson Performance report — measures and shape undecided
  (Basheer, 2026-10-03).** Signed 11.1 names "salesperson performance" but
  nothing defines it. Discussion note for Haroon:
  `docs/Discussion-Salesperson-Performance-Report-2026-10.md` (measures,
  split-% credit, lighter vs fuller, export). Known small gap either way:
  the Sales Report can't pick a past month or quarter. **2026-10-07:**
  split-% credit answered (yes); a one-line-per-person download for
  Finance's incentive calculation is wanted from next month (first month
  still to confirm); parked until Target vs Actuals is done — detail in
  the discussion note, section 7. **2026-10-16 (Basheer):** one dedicated
  page with an Excel download. The Finance incentive file (sections
  7.2–7.4, frequency undecided) is not a signed requirement — **parked for
  Phase 2**, with the answers so far: 50 % of incentive at PO, 50 % at
  full payment; for a retention order, the second half at close.
  **2026-11-03 (Basheer):** the dedicated page is replaced by a
  Performance tab on the Insights dashboard (shape agreed, discussion
  note section 10). Open: Haroon's yes/no on its four additions and an
  Excel/PDF download (Waiting on people, above).

- **Payment collection: overdue alerts, Finance list, retention, payment
  terms per order — moved to a discussion paper 2026-10-13.** Latheef Bhai
  asked for overdue-payment control (13 Oct); his 60-day instruction answers
  the Payment Pending stall-limit value (was 30 or 45 days, Haroon to
  choose). The three earlier entries (Finance list, Payment Pending stall
  limit, retention and "fully paid") are now its questions 3, 1–2 and 6.
  Detail: `docs/Discussion-Collections-and-Cycle-Time-2026-10.md`;
  Traceability beyond-contract row 3.
  **On hold, 2026-11-07 (Haroon via Basheer):** Q1–Q4 wait until the team
  is used to moving Opportunities into Payment Pending (live since 25 Oct);
  tightening comes once everyone is comfortable. No date set.
  **Retention orders (Q6), 2026-10-16 (Basheer):** about 5 % of
  Opportunities take almost a year to be fully paid. Starting idea: the
  GM approves closing one as Won once everything except the agreed
  retention is paid; amount and release date recorded, reminder on that
  date. **Parked until "Won only after full payment" has run on UAT** —
  field feedback may change or roll back the rule, so nothing built now.

- **Stage changes only by closing a next action (Basheer, 2026-10-12;
  parked until the team is comfortable with BR-OP-22).** Today's agreed
  rules (BR-OP-22, BR-ACT-05 change) still let a stage or status be changed
  on the Opportunity page, with a note. The later tightening: remove the
  page's own stage and status controls so an Opportunity moves only when
  its next action is closed — e.g. Fahad closes "PO follow up" with "PO
  received" and moves SonoScape E1 Exp to Payment Pending in that form.
  Reading (ii) in `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md`
  section 5a.

- **Saves return a stale `updated_at` in every domain.**
  `BaseRepository.update` only flushes, so the value the `trg_updated_at`
  trigger writes isn't re-read into the response. Target plans get a
  narrow fix (hospital-wise planning step 5); other domains only matter
  if a screen starts comparing `updated_at`. `/code-review` 2026-09-29.

- **Planning: duplicated helpers.** `_ACCOUNT_NOLOADS` (planning and
  account repositories) and the IST date helpers are copied rather than
  shared. Tidy-up only. `/code-review` 2026-09-29.

- **Brand-Level Target Planning: "splits sum to the target" isn't enforced
  at the database layer.** Found by `/code-review` (high effort) on the
  feature's commits, 2026-09-23. `target_plan_brand_split` rows summing to
  `target_plan.target_amount_lakhs` is checked in
  `TargetPlanService._apply_brand_splits` (Python) and, separately, in the
  browser (`TargetPlanningScreen.tsx`) — nothing stops a write that reaches
  the database by some other path (a future report job, a data-fix script,
  a bulk migration) from leaving mismatched rows with no error. A DB-level
  constraint trigger (the same class of mechanism already used elsewhere in
  this schema, e.g. `trg_product_sync_brand_category_name`) would make this
  structurally impossible instead of relying on every future caller
  reimplementing the same sum check. Deliberately not built yet — matches
  how this codebase already enforces the analogous rule elsewhere
  (Opportunity contributor splits summing to 100% is also service/frontend-
  layer only, not DB-enforced), so this isn't a regression, just consistent
  with the existing pattern. Revisit if a non-API write path to
  `target_plan_brand_split` is ever added.

- **Marketing User can't see which of their leads have new comments.**
  **Requested by Haroon and Latheef Bhai at the 2026-09-24 demo (as a
  highlight on the lead; a bell was considered and dropped). Usage check
  done 2026-10-25 (13 of 43 comments from the sales team; no lead
  converted); Basheer sent the result to Latheef Bhai and Haroon, who
  decide whether to build the highlight —
  `docs/Discussion-Marketing-Lead-Comment-Visibility-2026-09.md`.**
  Listed as item 1 under "Requested
  by Cabio leadership — to be built" in
  `docs/Signed-Requirements-to-PRD-Traceability.md`. Found 2026-09-18 during Lead
  Follow-up Comments manual E2E (`docs/Lead-Followup-Comments-Manual-E2E-
  Test-Plan.md`, TC-14). `DemoApp.tsx:571` gates `<NotificationBell>`
  behind `!isMarketingUser` — a deliberate 2026-09-02 decision, made back
  when nothing could ever notify this role and the click-through was an
  escape hatch into `OpportunityDetailScreen`. That's no longer fully true:
  `MARKETING_LEAD_COMMENT_ADDED` can now target a Marketing User who
  created the lead, and its click-through goes through
  `onSelectMarketingLead()`, not the Opportunity path, so the original
  escape-hatch risk doesn't directly apply. Not a total blocker — Fahad can
  still open his own "Marketing Leads" screen and read the thread there
  (fixed same session, see the Lead Follow-up Comments entry below) — he
  just won't get a proactive nudge the way a rep or manager would.
  **Basheer's call, 2026-09-18: leave as-is, not in scope for this
  feature.** If revisited: the bell would need to show only
  `entity_type === "marketing_lead"` notifications for this role (never
  Opportunity/Activity types), and `onSelectMarketingLead()`'s target would
  need a role-aware branch — the Review Queue for reps/managers,
  `MarketingLeadEntryScreen` for Marketing User.

- **Admin/GM approve buttons on any target plan (undecided).** The server
  lets Admin/GM approve or reject any plan, but their screen only shows
  buttons for their own direct reports' plans (found in hospital-wise E2E
  step 27, 2026-10-01). Question for Basheer: add the buttons, or remove
  the server permission?

- **Require a district (or lower) when a hospital is added or edited
  (proposed, not decided).** Region-level filing hides hospitals from
  district-level reps' planning picker; 4th occurrence (Progress-Archive
  2026-08-31, 2026-09-26, 2026-09-30). For Basheer's talk with Haroon,
  with the UAT re-filing (Plan vs Actuals Tracking plan, step 5).

- **CLAUDE.md line "Backlog holds only work outside the Traceability
  matrix" (proposed, not decided).**

- **Opportunity page, Documents tab: a refused delete shows no message
  (Basheer, 2026-12-26).** The × shows to everyone, but only the owner,
  General Manager or Admin can delete. When anyone else confirms, the pop-up
  closes, the file stays and nothing says why. Found by reading the code, not
  tried on Dev. Fix: hide × from those who can't delete, or show the server's
  message. `OpportunityDetailScreen.tsx` `DocumentsTab` (`deleteMutation` has
  no `onError`); `document/service.py` `delete_document`. Build & Test.

- **Bring the user manual and in-app `?` help up to date — manual done
  26 Dec (`97d2f36`); in-app help still to do (Basheer, 2026-10-01).** Plan
  approved 2026-10-01: `docs/User-Manual-And-Help-Catchup-Implementation-Plan.md`
  (current step: the plan's Status line). Include: editing an Opportunity
  now happens only on its own page (Edit on a customer or project opens
  it) — UAT hotfix 2026-10-03.

- **Move remaining Opportunity screens to the common filter (Basheer,
  2026-10-01).** The forecast-by-closing-period work builds one shared
  Opportunity filter (server function + screen filter bar) and connects
  only Insights, the Pipeline Report with its drill-down list, and Product
  Performance (lighter option). Still on their own filters: Sales Report,
  Stagnant Opportunities, Opportunities On Hold, Pipeline Kanban/List and the
  other drill-downs. Move each when it is next
  touched, or in one refactoring pass. Rule: Frontend standards §6.9,
  Backend standards "Filtering Standards".

- **Approve dialog focus warning (cosmetic).** Opening the target-plan
  Approve dialog leaves keyboard focus on the button behind it; Chrome
  logs an `aria-hidden` warning. No effect for users; tidy when the
  dialog is next touched.

- **UAT: fill in missing "date closed" on closed deals.** 37 deals closed
  before 2026-09-27 have no `closed_at` (30 Won, 7 Lost). All 37 fall in
  Jul–Sep 2026, so the Sales Report's This Month / This Quarter (no
  past-period filter yet) no longer show them anyway; what needs the
  dates is Plan vs Actuals Tracking for 2026-Q2. **Proposed date for each
  deal sent to Haroon 2026-10-01** for review
  (`C:\Backups\CabioUAT\data_consistency_reports\Closed-Deals-Close-Dates-2026-10-01.pdf`;
  `.xlsx` with an answer column, held in case he asks). Dates come from
  activity notes (22), date marked in Sales OS (9), rep's expected
  closing date (4); 2 have no information. Open with Haroon: commitment
  date or PO date (affects 5 deals), the 2 unknowns, and IQRAA Padne S50
  Elite (conflicting notes). **Haroon's answers received 2026-10-07**
  (scan: `C:\Backups\CabioUAT\data_consistency_reports\Close dates for 37 opportunities.pdf`):
  26 agree with the proposal, 10 changed, row 35 (S70I, Life Line Health
  Care Plus Falnir) struck out; 3 follow-up questions sent (rows 13+14
  dated before the demo, rows 17+18 month unclear, row 35 meaning).
  **All answered 2026-10-08:** rows 13+14 keep his dates (PO dates are
  right; demo dates unknown), row 17 = 4 Aug, row 18 = 2 Sep, row 35 is a
  duplicate of row 31 (handled in "Duplicate hospital and sale: Life
  Line Health Care, Mangalore"). **Next:** write the UAT fill-in plan for
  the other 36 (`closed_at` on UAT; fresh backup, own approval, Basheer
  runs it; with or before the Part 2 move). Detail: Progress-Archive
  2026-10-01, 2026-10-07 and 2026-10-08.

- **Report edge cases left by the zone tree — low priority, no screen
  affected (found in `/code-review`, 2026-09-27).** (1) The reporting
  endpoints' own `zone_id` filter matches the exact zone only
  (`Account.zone_id == zone_id` in `reporting/repository.py`), unlike the
  zone tree and the Opportunity list's drill, which include sub-zones; no
  screen sends it today. Make it subtree-aware if a screen ever filters a
  report by zone. (2) `sales_summary` inner-joins `OpportunityItem`, so a
  Won deal with no product lines would be missing from the Sales Report;
  can't happen today because Won requires products (Business-Rules), but
  worth an outer join if that rule ever loosens.

- **Demo-to-sale conversion report — not built, no design started.** PRD 4.2
  (Demo Management) asks for a report showing what share of demos actually
  convert to a sale. Found missing during the Phase 1 Delivery Scorecard
  walkthrough, 2026-09-14 (Signed Feature 6.1's own row in
  `docs/Signed-Requirements-to-PRD-Traceability.md`). Not blocked on a
  decision — a demo happened if `demo_start_date` is set, and win/loss is
  already tracked via `opportunity_status` — but not scoped or built yet.
  Its own plan, after Demo Qualification; it shows qualified and
  not-qualified demos side by side (Basheer, 2026-11-30;
  `docs/Demo-Qualification-Implementation-Plan.md` N8).

- **"Stuck in stage" (BR-OP-06 as reworded) — later, once reps log
  regularly (Basheer, 2026-10-11).** An Opportunity sitting in one stage
  longer than that stage's limit becomes Stalled; moving to a new stage or
  Won/Lost clears it, logging a call doesn't. Off for now so reps getting
  used to structured entry aren't flooded with flags. Before switching on:
  a record of stage moves (none today), the anti-gaming checks, and a
  scheduled job — all in the Weekly Follow-up plan's section 4. No date.

- **Count how often a deal's closing date is pushed back — idea, 2026-09-29
  (Basheer).** From Zoho practice: a deal whose Expected Closure Date keeps
  slipping ("pushed back 3 times") is often in more trouble than one that's
  simply overdue. Show the count on the deal and in the Weekly Follow-up
  Report. Needs a record of past closing dates (the audit trail may already
  hold it — check first). Not in Traceability; Phase 2 candidate unless
  Basheer pulls it in.

- **Codify the searchable-account-picker pattern in
  `Frontend-Implementation-Standards.md` — not yet written down.** Four
  separate account pickers (`LogActivityModal.tsx`, `QuickLeadModal.tsx`,
  `ProjectDirectoryScreen.tsx`, `MarketingLeadCreateModal.tsx`) all
  independently reinvented the same broken shape — preload up to
  `page_size: 100` accounts, no search — found and fixed 2026-09-08,
  committed `a4cf3d9` (full detail in `docs/Progress-Archive-2026-09.md`'s
  "2026-09-08 (later)" entry) once UAT's real hospital count passed 100. The fix (debounced
  server-side search via `Autocomplete`, per `Customer360Screen.tsx`'s
  existing parent-account picker) isn't written down anywhere as the
  required pattern for a new picker over any master-data list that can
  plausibly exceed ~50-100 rows (accounts today; watch Products/Projects
  too as those grow) — worth a short standards-doc note next time that
  doc is touched, so a 5th copy of the same bug doesn't get written.

- **Bulk-imported Leads with zero follow-up Activity — one rep, one
  batch, not yet raised.** Same check: Om Hiremath owns 15 of 56
  zero-Activity Opportunities, all identical "New USG Machine requirement"
  Leads created 2026-09-01/02 — reads like a bulk import or batch-entry
  session that never got individual follow-up logged, not 15 separate
  real gaps. Worth confirming with Om Hiremath whether these are genuine
  leads needing real follow-up or a data-entry exercise that should be
  pruned. **2026-10-11 UAT check:** Om has 17 Opportunities with no
  activity (14 from this batch, entered 1–2 Sep, plus 3 entered 1–11
  Sep). They are the rule 1 example (question 5) in
  `docs/Discussion-Next-Action-Driven-Activity-Logging-2026-10.md`.
- **Pipeline-driven reorder recommendation (Latheef Bhai's idea) — not
  decided, not scoped.** Raised 2026-09-08 via voice message to Basheer:
  each quarter's stock-purchasing decision (currently underway for EDAN
  and SonoScape) is heavy manual work — Musheer has to chase every rep for
  a closing-probability read on every open deal, per product, to figure
  out how many units of stock are actually spoken for before Haroon can
  set the reorder quantity. Latheef's proposal: auto-generate a first-pass
  order-quantity suggestion per product per quarter as `MOQ_threshold -
  (current_stock - expected_units_from_pipeline)`, using data already
  logged in the system, so Haroon/Musheer only need to review and
  fine-tune it (spot-checking high-probability/high-value lines) instead
  of building it from scratch by hand.
  **What already exists for this:** `opportunity.win_probability` and
  `opportunity_item.quantity`/`product_id` are already populated per deal
  — the pipeline-demand half of the formula is a query away, no schema
  change needed.
  **What's missing — the harder half:** no stock-on-hand data anywhere in
  `Physical-Schema.sql` (no `stock`/`warehouse` table, no quantity field
  on `product`), and no MOQ/minimum-quarterly-stock field per product
  either. Relevant prior scope call, from a different context (wholesale
  partner distribution) in `docs/Discussion-Strategic-Growth-Topics-
  2026-08.md`: *"Cabio only needs visibility into wholesale purchase
  orders and shipments — an ERP/inventory concern, not a CRM one."* Same
  boundary question applies here.
  **Open questions needing Basheer/Haroon/Latheef's call before any
  scoping starts:** (1) where does "current stock" come from — sync from
  an existing system (Tally?), a manually-maintained count inside Sales
  OS, or is a full inventory module actually wanted (much bigger than what
  was asked); (2) is "expected units" a probability-threshold count (only
  deals above X% count as "will close" — Latheef's own example reads this
  way) or a strict probability-weighted sum (Σ qty × win_probability%) —
  these give different numbers; (3) which opportunities count — filtered
  by `expected_closure_date` in the target quarter, and are WON-but-
  undelivered deals already excluded from "stock available" (already
  earmarked) or double-counted; (4) MOQ threshold source — flat per
  product, or varies by SBU/zone/quarter, and where does it live (new
  `product` column vs. a config table).
- **Standard quoting prices in the Product Catalogue — Area Manager suggestion
  relayed by Basheer 2026-09-11, not decided, not scoped.** A new-staff onboarding
  pain point: reps have to call their manager for pricing during a customer visit
  instead of finding it in the app themselves. Proposed for USG (ultrasound) models
  specifically, in two parts: (1) a standard quoting price for the usual 3-probe setup
  (2 probes for portable models); (2) which probes are compatible with each model, each
  priced individually (compatibility and price both vary model to model). **This needs
  Haroon's and Latheef Bhai's call, not something I can raise with them directly —
  logging it here so that conversation has a concrete write-up to work from.**
  **Feasibility, checked against the schema:** not a quick add. `product` has no price
  field of any kind today (checked `Physical-Schema.sql` — same gap already flagged for
  the Margin/cost question above, but this is a different concept: a customer-facing
  quoted price, not an internal cost). The probe side is more than one new column too —
  "which probes fit which model, each priced separately" is a many-to-many relationship
  (one USG model pairs with several probes, one probe may fit several models), closer
  to a new child table (something like `product_probe_price`: model product, probe
  product or name, price) than a field on `product` itself.
  **Part (2) decided 2026-11-26 (Basheer) — no compatibility table:** each
  machine-and-probe set is its own Model with its own price, and extra probes
  are Accessory products (BR-CAT-08). Part (1) is covered by the four price
  levels (BR-CAT-04).
  **Open policy question, not just an engineering one:** is this a single published
  list price, or does it need to vary by zone/discount tier the way deal pricing
  already can — and should every Sales Staff role see it, or does publishing an exact
  number risk reps anchoring customers to it and losing negotiation room? Needs
  Haroon/Latheef's decision before this is scoped.
  **Grew into a full Discussion Brief, 2026-09-11**, once relaying this to Latheef
  Bhai surfaced the real underlying process (a physical "Controlled Copy" rate sheet,
  four pricing tiers: Quoting/Staff/Manager/CEO) and a bundled ask to also add the
  still-missing product cost field. Open-policy question above is answered there.
  **The bundled cost-field ask is now resolved separately, 2026-09-14** — Haroon
  confirmed product cost can be added, visible strictly to Admin/GM (`Business-
  Rules.md`'s BR-CAT-04); this is the internal cost Cabio pays, distinct from the
  customer-facing quoting price this Discussion Brief is actually about, which
  stays open. Full write-up, industry comparison (Salesforce/Zoho/Dynamics),
  proposed data model, and open questions for Haroon/Latheef Bhai:
  `docs/Discussion-Pricing-Discount-Authority-2026-09.md`. **Parked for
  Phase 2 (Basheer, 2026-10-16)** — not a signed requirement; the paper
  supersedes this entry's framing. Product cost (BR-CAT-04) is built
  separately (on Dev). Now also tracked in `docs/Signed-Requirements-
  to-PRD-Traceability.md`'s "Pending — proposed, not yet built" list
  (added 2026-09-17), alongside the Lead Follow-up Comments paper above.
- **Order-stage deals closing with zero Activity logged — candidate soft-
  warning rule, not built.** Raised 2026-09-03 (Basheer, reviewing UAT
  data for pipeline-stage coaching guidance): of 96 real opportunities in
  UAT, every BR-OP-01 gate field (Demo Date, Expected Closure Date, PO
  Number, Order Value, Product items) checked out clean once `REPEAT_ORDER`
  cases were excluded (BR-OP-13 legitimately skips the demo/negotiation
  dates for those). The one genuine gap found: 4 of 19 Order-stage
  opportunities — all already **Won** (Mihras Hospital "Labour room
  product"; ST JOHNS HOSPITAL Kattappana "EDAN IX 12 MONITOR"; KIMS Alshifa
  Perinthalmanna "Transport Incubator" and "Oxymag Transport Ventilator")
  — have **zero Activity logged anywhere against the account**. The order
  itself is on record (PO number, value) but nothing documents the
  conversation that led there. All 4 are `REPEAT_ORDER`/`EXISTING_CUSTOMER`
  deals, so this isn't a BR-OP-13 violation — it's a separate, currently
  unenforced gap: Activity presence has no stage-gate check at all in
  `validate_stage_transition` (`app/domains/opportunity/validators.py`).
  **Candidate fix, same shape as BR-ACC-03's near-duplicate-hospital soft
  warning:** a non-blocking prompt (not a hard gate — legitimate
  phone-only repeat orders exist) when advancing to Order or Won with zero
  Activity on the account. A softer version (team coaching, not tooling)
  already went out as a WhatsApp best-practice note 2026-09-03. Needs
  Basheer's call on whether the coaching note is sufficient or this
  warrants an actual rule.

- **Activity-note data-quality nudge (Latheef Bhai's idea) — VERY LOW
  PRIORITY, not decided, not scoped.** Raised 2026-09-03 (phone call to
  Basheer): while reviewing the day's Activity entries, Latheef Bhai
  noticed a quality gap — some reps write generic notes ("Met the
  Manager") vs. specific ones ("Met the BME, Mr. X and Y", citing Vivek's
  entries as the standard). Proposed an Amazon-style "people who bought
  this also bought" prompt: when a rep's note looks generic, suggest what
  a more detailed entry usually includes, dismissible either way.
  Discussed at length, not built: a cheap heuristic (role-keyword present,
  no proper-noun nearby — e.g. "Manager"/"BME" with no name after it)
  could catch the specific example given, with zero LLM cost/latency/
  privacy exposure, but only that one pattern — it doesn't generalize to
  other vagueness ("Discussed pricing" with no product named) the way an
  LLM shown good/bad examples could. The general-purpose AI version would
  need an LLM and should be bundled with the same pending data-privacy
  decision already blocking Engagement History Generation
  (`docs/Engagement-History-Generation-Implementation-Plan.md` §6) rather
  than a second separate vendor/privacy call. If ever built: never block
  Save, bias toward under-firing over false positives, frame as a tip not
  a correction, give a personal opt-out, and never surface individual
  dismiss/accept counts to a manager (turns a tip into a surveillance
  signal). A lighter, already-shipped alternative exists today: sharing
  real good examples team-wide as positive/credited best-practice content
  — see the two WhatsApp notes sent 2026-09-03 (`docs/Progress-
  Archive-2026-09.md`'s "2026-09-03 (parallel thread)" entry) and the
  Order-stage-Activity entry above. Needs Basheer's call on whether this
  is worth scoping at all, or if the WhatsApp-coaching approach is
  sufficient going forward.

- **Urgent-notification infrastructure — retained 2026-09-02, now back in
  active use via Manager Note (2026-09-08/09).** The IndiaMART 4-hour-SLA
  urgent path (`URGENT_LEAD_SOURCE_NAMES` computing `is_urgent` in
  `notify_opportunity_assigned`) was retired 2026-09-02 as part of Lead
  Management — IndiaMART inquiries now go through the `marketing_lead`
  review queue first, so nothing needs to interrupt a rep the moment an
  Opportunity is assigned anymore. **Explicitly decided 2026-09-03: do NOT
  remove the underlying machinery** — `notification.is_urgent`,
  `NotificationRepository.list_urgent_unread`/`count_unread`'s urgent
  split, `GET /notifications/urgent-unread`, and the frontend's
  `UrgentNotificationDialog.tsx` (interrupting popup + 60s poll + dismiss/
  review flow) all stayed in place, unused but ready — and that bet paid
  off: `notify_manager_note_added` (2026-09-08) is the first caller since
  IndiaMART to pass a real `is_urgent` value, no new infrastructure
  needed, same shape the old IndiaMART logic had. See the comments on
  `notify_opportunity_assigned` and at the top of `UrgentNotificationDialog
  .tsx`.
  **Loose end found live 2026-09-03 while investigating this:** `is_urgent`
  is frozen on a `Notification` row at creation, not recalculated — a
  handful of pre-2026-09-02 IndiaMART test rows (all "aster medicity",
  actor Basheer K/Abdul Latheef P, Aug 25 and Aug 30) still carry
  `is_urgent = true` in the shared Dev DB. All but one are already read; one
  unread row (id `87636436-c484-4872-862b-3cd4201494e6`, recipient Shruthi,
  created 2026-08-30) still pops the dialog on her login. Not a recurring
  bug — confirmed no code path can create a new urgent row today — just
  stale pre-fix data. **Not yet cleaned up** — Basheer to pick: open it as
  Shruthi (Review marks it read, same as any assignment notification) or a
  one-time `UPDATE ... SET read_at = now()` on that row.

- **Lead follow-up comments — confirmed by Latheef Bhai, 2026-09-17,
  implementation plan written same day, not built yet.** Raised
  2026-09-17: once a rep opens a `marketing_lead` (assignment
  notification and read-tracking already exist), there's no way for them
  to report back what they did with it, or for anyone who can see the
  lead to nudge them for an update. Design: reuse the existing Activity
  Comment feature's shape as a two-way thread on `marketing_lead` instead
  of `Activity` — free text only, `marketing_lead` only (not extended to
  Opportunities at Lead stage), and posting rights are visibility-based
  (whoever can already see the lead per `marketing_lead_select`'s RLS
  policy — Admin/GM, the lead's SBU Manager, the assigned rep's Area
  Manager, the rep themself), not restricted to the Marketing User role.
  Explicitly does **not** push any status back to IndiaMART's own site —
  that stays Marketing's manual responsibility — and does **not** add a
  new alert channel (SMS/call/push). Full design:
  `docs/Lead-Followup-Comments-Implementation-Plan.md`; background:
  `docs/Discussion-Lead-Followup-Comments-2026-09.md`. Also logged in
  `docs/Signed-Requirements-to-PRD-Traceability.md`'s new "Pending —
  proposed, not yet built" list, alongside the Pricing/Discount-Authority
  paper below.

- **Tally accounting alignment (SBU/Territory Cost Centre tagging) — a
  recommendation relayed to Latheef Bhai, not a decision or a build item.**
  Raised 2026-09-02 (phone call to Basheer): marketing expenses aren't
  visible by SBU today. Full write-up:
  `docs/Discussion-Tally-SBU-Territory-Accounting-2026-09.md` (also
  published as a memo artifact for sharing). Core recommendation — set up
  "SBU" and "Territory" as two independent Cost Categories in Tally, make
  Cost Centre tagging mandatory on Marketing ledgers first — needs **zero
  Sales OS engineering work**; it's a Tally configuration change for the
  accounts team. The eventual payoff of actually connecting Tally to
  Sales OS (once that integration is scoped, not started) is a Marketing
  ROI-by-SBU report pairing Tally spend against Sales OS lead/revenue
  data — not something to build now. Nothing for this session to pick up
  unless/until Latheef Bhai wants the integration itself scoped.

- **Engagement History generation — parked until Phase 2 (Basheer,
  2026-10-26: not in the Phase 1 signed requirements); planned, not built, one open decision.**
  Superseded the earlier "Relationship Notes" plan (manual Activity type)
  2026-09-01: reps get zero new fields to fill in. Instead, a weekly batch
  job (plus an on-demand refresh) synthesizes a standing "where does this
  account stand" summary purely from Activity + Next Action data reps
  already enter, shown on a new Engagement History tab (Account/Opportunity
  360) and rolled up into a manager-dashboard Account Engagement Report.
  Validated by hand against real UAT data first (58 accounts) before
  committing to build. **Open:** which LLM/processing approach to use is a
  data-privacy decision for leadership, not an engineering call — options
  and a recommendation are laid out in the plan. Full design:
  `docs/Engagement-History-Generation-Implementation-Plan.md`.

- **UAT backup/disaster-recovery — offsite copy still open. Script
  verified working end to end 2026-09-10 (including the Docker shutdown
  path); runs daily via the SessionStart reminder under Basheer's
  supervision (automatic scheduled task dropped 2026-09-27 — it would
  reach UAT without asking first).** Raised 2026-09-04 (Latheef
  Bhai's autonomous-agent-data-loss article prompted the question).
  Free-tier Supabase has no automatic backups; first manual dump taken
  and verified 2026-09-05. `scripts/backup_uat.ps1` starts Docker
  Desktop itself if it isn't already running (polls up to 90s), runs
  `pg_dump --schema=public` via throwaway Docker `postgres:17`, keeps the 14
  newest dumps locally (`0b03a92`), then stops Docker Desktop again if the script was the
  one that started it. A real bug in that shutdown step (killed only
  the frontend, leaving `com.docker.*` backend processes alive to
  silently relaunch it) was found and fixed 2026-09-10, **committed
  `7931491`**, then re-verified live with a genuine cold start — zero
  Docker processes left running afterward. Google Drive mirror step is
  commented out for now (Google Drive for Desktop not installed);
  manual weekly external-disk copy stays as-is regardless. Full narrative:
  `docs/Progress-Archive-2026-09.md`'s 2026-09-04, 2026-09-05,
  2026-09-06 and 2026-09-10 entries.

  **2026-09-20 update:** restore side built and drill-verified —
  `scripts/restore_uat.ps1` (safe local-drill mode by default, real-target
  mode requires typed confirmation or explicit `-Force`) and
  `docs/UAT-Disaster-Recovery-Runbook.md`, committed `e8de3f6`. Two open
  gaps surfaced, not yet decided: (1) backups exist **only** on Basheer's
  laptop plus an irregular manual Google Drive copy — if the laptop is
  lost at the same time as UAT, the newest usable backup could be well
  older than the local ones (14 newest dumps kept); (2) no automated offsite copy
  exists yet (the Google Drive mirror step above is still disabled).

  **2026-10-12 update:** gap (1) closed — Basheer copies each day's dump
  to Google Drive by hand after the backup runs (caught up to 2026-10-12;
  rule in `docs/UAT-Disaster-Recovery-Runbook.md`). Gap (2) stays open,
  not scheduled: automating it needs Google Drive for Desktop installed,
  then the script's copy step re-enabled.

- **WON/LOST opportunities are not actually immutable — BR-OP-09 gap,
  found live 2026-09-05.** **Deliberately kept separate from the new Pricing/
  Discount-Authority work (Basheer, 2026-09-11) rather than bundled in** —
  revisit only if Cabio leadership specifically asks for it; see
  `docs/Discussion-Pricing-Discount-Authority-2026-09.md` §6.5. BR-OP-09 says
  historical WON/LOST records
  "remain immutable" and any administrative modification "must be
  captured in audit history," but today only the Status field itself is
  protected. Confirmed live: changed a product's price on an opportunity
  already marked WON with no error, no warning. Checked every layer —
  router, `OpportunityService.update_opportunity`/`add_item`/
  `replace_items` (`backend/app/domains/opportunity/service.py`), the
  `opportunity_item_via_opportunity` RLS policy, and the frontend's
  `ProductsTab` (`OpportunityDetailScreen.tsx`) — none of them check
  `current_is_terminal` for anything except an explicit `status_id`
  change. Stage and every other field (price, quantity, items, PO
  number, owner, etc.) go through unguarded — at the time this was found
  (2026-09-05), none of it was caught by the ADR-017 audit trail either,
  since that only covered the `opportunity` table's own scalar columns,
  not `opportunity_item`. **That specific gap is now closed:**
  `opportunity_item`/`split`/`stakeholder` audit coverage shipped
  2026-09-09 (`docs/Audit-Trail-Extension-Implementation-Plan.md`,
  Current task 0b) — an edit to a WON opportunity's items would now show
  up in the Audit Log. Doesn't fix BR-OP-09 itself (nothing blocks the
  edit from happening, it's just visible after the fact now) — the
  block-with-Admin/GM-override design below is still unbuilt.
  **Basheer's call:** don't just lock it down — a correction path is
  still needed for genuine data-entry mistakes made before marking a
  deal Won. Likely shape: block terminal-opportunity edits for the
  normal team, but leave an explicit Admin/GM-only override path (same
  "administrative modification" language BR-OP-09 already uses),
  captured by the audit trail (which can now actually capture it). Not
  scoped or built yet.
  **Open question, not resolved:** the bug was originally reported by
  Nishad (Area Manager), who said he couldn't edit an item's price on an
  opportunity **he owns** that's marked WON — Basheer (Admin) then tried
  the same edit and it worked. Since ownership alone should pass RLS
  regardless of role, and no role-based edit gate exists anywhere in the
  code (checked router, service, RLS, and frontend), Nishad's specific
  block is unexplained — no error message or repro captured yet. Needs a
  live retry with the actual error text/screenshot before concluding
  whether this is a second real bug or an unrelated UI issue.
  **Audit trail extension, discussed not decided:** extending the
  ADR-017 audit trigger to `opportunity_item` would help going forward,
  but `OpportunityRepository.replace_items` deletes and reinserts every
  line item on every save (not an in-place `UPDATE`), so it would log a
  full delete of every item on every save rather than a clean per-field
  diff like `opportunity`'s own trigger gives — noisier, but usable
  (DELETE `old_data` + timestamp is enough to tell "was this touched, and
  when"). A dedicated `won_at`/`closed_at` timestamp on `opportunity`
  would answer "was this edited after Won" more directly and doesn't
  depend on the audit trail — leaning toward doing both together rather
  than picking one. **Cannot be applied retroactively to UAT's existing
  history either way** — confirmed live: `opportunity_item.updated_at >
  created_at` returns zero rows on UAT today, but that's not a clean
  finding — it's a false negative caused by the delete-and-reinsert
  pattern above, not evidence that no post-close edits ever happened.
  **Partially addressed, 2026-09-15:** `Opportunity.closed_at` (migration
  `0043`) now exists, built for the Sales Report's period filtering, not
  for this question — but it's the same field discussed here, stamped
  once when a deal first goes Won/Lost. Comparing `opportunity_item.
  updated_at > opportunity.closed_at` would answer "was this edited after
  close" going forward from whenever `closed_at` started being populated.
  The audit-trail-extension half of this entry is still undecided, and
  existing pre-`0043` Won/Lost deals have `closed_at = NULL` so still
  can't be checked retroactively.

- **Shared Opportunity notes table — revisit only if needed (Basheer, 2026-10-03).**
  Notes are one column per event today (`loss_notes`, `gate_override_note`,
  `referred_by_note`, `full_payment_note`), which fits events that happen once.
  Revisit a shared notes table (type, text, who, when) if a repeating event needs
  its own note per occurrence — e.g. an Opportunity put On Hold several times
  (each hold overwrites the last reason today) or instalment payments.

- **Milestone 2 — Target Planning, Insights Dashboard/Reporting, Coverage Planning. All
  three fully scoped 2026-08-25, none started.** Sequencing decided the same session,
  superseding the original Target → Coverage → Reporting order from
  `implementation_plan.md`: Coverage Planning is new rep data-entry work that pays off
  only after adoption, while Reporting Batch 1 needs no new behavior from anyone and
  pays off immediately on data already flowing in — same "adoption before more
  features" reasoning that drove the 2-region weekly-deploy model
  (`docs/Deployment-Topology.md`). Decided rollout order:
  1. **Target Planning** — `docs/Target-Planning-Implementation-Plan.md`. Hard
     prerequisite for Coverage Planning (`BR-PL-03`'s FK — both replaced by
     Hospital-wise planning, 2026-09; see item 3). **All decisions resolved,
     backend built and verified 2026-09-16 — frontend screen still pending.**
     Reverses the original proposal on who sets a target: **everyone self-sets their
     own** (including Sales Staff, not manager-assigned as first proposed), but a
     target isn't final until approved — a real, single-hop approval step (the
     setter's own direct manager) resolved generically off the real reporting line
     (`user_profile.manager_id`), not hardcoded to today's role names, so an extra
     approval hop appears on its own if a currently-empty role tier (SBU Manager) is
     ever populated. SBU Target stays a computed rollup (not stored), annual stays a
     sum of quarters, no lock once Coverage Plans reference a Target Plan — all three
     matched the original proposal as-is. **No longer an RLS-only migration** — the
     approval decision adds three real columns (`status`/`approved_by`/`approved_at`)
     to `target_plan`, combined into one migration with the RLS enable (`0044`,
     applied to Dev). **4 follow-on questions from the approval design, all resolved
     2026-09-16 (Basheer):** (1) who approves the target of whoever sits at the very
     top of the chain (today: GM, `manager_id` is `NULL`) — **must be a different
     person, never GM approving themselves**; implemented as a general "nobody
     approves their own row" rule (RLS + service layer), not a GM-specific branch —
     in practice routes GM's own target to the separate Admin account; (2) does
     revising an already-approved target reset it back to pending, requiring
     re-approval — **yes**; (3) does a still-pending target count in anything that
     reads target data (e.g. a future Attainment % tile) — **yes, every row counts
     regardless of status**, reversing the original "`APPROVED` only" proposal; (4)
     PRD 6.5's product-category target split (found 2026-09-14, confirmed missing
     from the schema) — **deferred to Phase 2**, this pass ships the flat
     user/SBU/quarter design as originally scoped. Full detail and the as-built
     design: `docs/Target-Planning-Implementation-Plan.md`. **Fully built, code-
     reviewed, and manually E2E-verified live across every role, 2026-09-17 —
     `docs/Target-Planning-Manual-E2E-Test-Plan.md`. Traceability flipped to
     Done.** Frontend rebuilt mid-build once Basheer clarified GM personally sells
     across both SBUs, not just approves: "My Target" supports one target per SBU
     per person (grouped-row UI), not one target per person — collapses to the
     original single-target view for everyone else, since a regular rep only ever
     has one SBU today. An Annual view was added on request (Quarterly/Annual
     toggle, nested SBU→quarter rows). Two real gaps surfaced only by the live
     pass, both fixed same day: GM's own target (no `manager_id`) could never
     reach anyone's approval queue, including Admin's overlay-approval queue;
     Admin was incorrectly given a personal target by the same "no fixed SBU"
     logic that correctly applies to GM. Migration `0045` also corrected an RLS
     parenthesization bug (`target_plan_read`'s direct-reports clause wasn't
     actually scoped to the caller's own SBU) and added `decision_note` so an
     approver's rejection/approval reason is actually kept. **Committed
     `abaf8fa`/`4927502`/`f8213ee`.**
     - **Open item, not blocking:** `user_profile.sbu_id` is a single column, not
       a join table like `user_zone` — today only Admin/GM (who have none) can
       set a target in more than one SBU. If an *ordinary* rep is ever genuinely
       assigned to two SBUs, the same per-SBU screen logic extends cleanly, but
       the underlying `user_sbu` many-to-many relationship would need to be
       built first — it doesn't exist today.
     - **Deliberate, accepted gap:** the backend has a working `DELETE
       /planning/targets/{id}` (built in the original recovered session), but
       `docs/API-Catalog.md` explicitly says targets should never be deletable,
       only revised/rejected, and `target_plan` has no audit-trail coverage yet
       (`BR-AUD-01`) — a delete today would leave zero trace. Basheer's call,
       2026-09-17: leave the capability as unused dead code rather than remove
       it now; no UI button was ever wired to it.
  2. **Insights Dashboard / Reporting Batch 1** — `docs/Insights-Dashboard-Implementation-Plan.md`.
     Zero dependency on Target or Coverage Planning — split out from the PRD's much
     larger Reporting & Review Module (§5) to the target-independent subset: Pipeline
     Value, Weighted/Unweighted Forecast, Overdue Actions, Activity Levels, a read-only
     Stagnant Opportunities report. Explicitly **not** `BR-OP-06`'s real Stalled-status
     automation — no job scheduler exists in this codebase yet, so that stays a
     separate future item. **All 3 open decisions resolved 2026-08-25:** Pipeline
     Aging dropped from Batch 1 entirely (no stage-history table exists, and the only
     fallback — `opportunity.updated_at` — was judged too imprecise to ship); stagnant-
     deal threshold ships as a `threshold_days` query parameter defaulting to 180
     (`BR-OP-06`), with 90/~3-months (PRD §5.7) selectable as the alternate, rather
     than picking one; Overdue Actions tile is team-rollup only (Sales Staff don't get
     it — redundant with their own Reminders-on-Login bell — SBU Manager/Area
     Manager/Admin/GM see their team's count broken out per rep). **Product Performance
     Summary spec'd and added as the plan's 6th Batch 1 tile, 2026-09-11** (raised
     while discussing what to build after Target Planning) — `ProductPerformanceResponse`
     (Quantity Sold, Revenue, Average Selling Price, Opportunity Count, Won/Lost counts,
     grouped by Product/SBU) added to `docs/Insights-Dashboard-Implementation-Plan.md`'s
     Domain section. **Two gaps found while spec'ing it, one now resolved:** (1) the
     PRD's Margin metric couldn't be computed — no product cost field exists anywhere in
     `Physical-Schema.sql`, same category of gap as the missing stock-on-hand data
     blocking the reorder-recommendation item below; dropped from this tile's scope
     until a cost field exists. **Resolved 2026-09-14** — Haroon confirmed cost can be
     added, visible strictly to Admin/GM (`Business-Rules.md`'s BR-CAT-04), with Margin
     itself carrying the same restriction; still not built, so Margin stays out of this
     tile's scope until then. (Margin Report built, E2E done on Dev 27 Nov; the tile
     still has no margin.) (2) PRD grouping calls for Product/**Brand**/OEM/SBU, but
     the schema has no dedicated Brand field — only `product.oem_name` and
     `product.category_name` — so Brand grouping is dropped too pending a decision on
     whether `category_name` is meant to serve as Brand or a real field is needed.
     **Real gap still open, not a decision, an incompleteness in the plan itself:** 2 of
     the remaining Batch 1 item, High-Priority Deals, is still listed in the plan's
     scope table but has no `schemas.py`/`router.py` entry spec'd yet (Opportunities On
     Hold shipped since — Batch 1b, 2026-09-11); needs fleshing out before build covers
     the full stated scope. **High Priority's upstream gap is now resolved:** PRD §3.9
     just said "provide a High Priority flag" with no definition of how it's set —
     raised 2026-09-11, resolved 2026-09-14 (Haroon) — see the "Auto-computed High
     Priority flag" entry below and `Business-Rules.md`'s BR-OP-15 for the confirmed
     rule.
  3. **Replaced by Hospital-wise planning (2026-09)** — coverage is now part of
     the target plan; see `docs/Hospital-Wise-Target-Planning-Implementation-Plan.md`.
     The 2026-09-11 design below is kept for history only.
     **Coverage Planning** (also satisfies signed Feature *(untagged)*, PRD 6.1
     "Beat Planning" — confirmed field-for-field match, 2026-09-14: not two
     separate things, same build) — `docs/Coverage-Planning-Implementation-Plan.md`.
     **All 4 open decisions resolved 2026-09-11 (Basheer), nothing built yet.** Who
     authors a plan: **self-service, approved by the rep's own manager** — reverses
     the original "self-service + manager delegation" proposal; a manager's role here
     is approving, not authoring someone else's plan. Reuses Target Planning's exact
     approval mechanism (same generic manager-chain resolution, same `status`/
     `approved_by`/`approved_at` columns, added to `coverage_plan` this time — so
     Coverage Planning's migration is **no longer RLS-only either**, same correction
     as Target Planning's). Account selection: **restricted to the rep's own
     territory** — reverses the original "leave it open" proposal; this is a genuinely
     new precedent for the app (nothing else restricts Account choice by zone), and
     since `account` has no `sbu_id`, it's enforced zone-based, as a service-layer
     check when an entry is added, not an RLS policy. `coverage_frequency`: **not a
     hardcoded picklist as decided same-day — superseded hours later** by the new
     Reference Data Management Screen entry below, once that need was recognized as
     bigger than just this one field; ships as a real `coverage_frequency` reference
     table instead, editable through that new screen. The "approved Target Plan"
     wording gap is resolved by Target Planning's own decision — `BR-PL-03` now checks
     a literal `target_plan.status == 'APPROVED'`. Full detail:
     `docs/Coverage-Planning-Implementation-Plan.md`.
  4. **Reporting Batch 2** (attainment %, Pipeline Coverage Ratio, Beat Plan
     Compliance) — needs both Target and Coverage Planning data to exist, necessarily
     last. Not separately scoped yet — fast-follow once #1 and #3 have real data.

  **Referral Credit Part 2 (was competing for the same queue slot) shipped
  2026-08-27** — see that entry below. Target Planning is next in line for this
  track — all open decisions resolved 2026-09-11 (see #1 above), nothing built yet.

- **Reference Data Management Screen — spun out of Coverage Planning's
  `coverage_frequency` decision, fully decided 2026-09-11, not yet built.** While
  scoping Coverage Planning's "how often" dropdown, Basheer wanted Cabio staff to be
  able to add/rename entries in short fixed-choice lists themselves (Hold Reasons,
  Loss Reasons, Fast-Track Override Reasons, Lead Sources, Project Statuses,
  Coverage Frequency) without a code deploy — one small generic screen rather than
  six near-duplicate ones, config-driven off a registry. **All 3 decisions made same
  day:** Admin/GM only (matches Territory Map/User Directory/Audit Log's existing
  precedent); **Add and Rename only, deliberately no deactivate/reactivate** — a
  known, explicit limitation, not an oversight (retiring an option still only happens
  the old way, a direct data change); `coverage_frequency` gets a `display_order`
  field since a frequency list reads naturally top-to-bottom, unlike e.g. Loss
  Reasons. Deliberately excludes `opportunity_stage`/`opportunity_status` (their
  fields carry real behavioral weight — win-probability, terminal-status — a generic
  rename screen is the wrong tool), `zone` (already has Territory Map), and
  `sbu`/`product`/`role` (structural entities, not label lists). Also closes a real
  gap along the way: none of the six included tables are covered by the existing
  audit trail today, so a mistaken rename would otherwise be untraceable — this build
  extends the same ADR-017 trigger to all six. Full design:
  `docs/Reference-Data-Management-Screen-Implementation-Plan.md`.

- **Opportunity Support Attribution — parked for Phase 2 (Basheer,
  2026-10-16); not a signed requirement. Paper drafted 2026-09-12.** Raised on a
  leadership concall: today there's no way to record that someone other than the
  deal owner helped close a sale (a colleague running the demo, a service engineer
  doing the installation/training) when that person isn't a formal co-owner
  (`split`). Finance currently works this out by phoning the manager every
  quarter-end — the ask is a structured, manager-reviewed report to hand Finance
  instead, not to automate the incentive decision itself. **Proposed:** a new
  no-login `support_staff` reference list (name + Application/Service area) and a new
  `opportunity_support` record (who helped, what kind of support, a required note on
  what was actually done) that the deal owner logs and the owner's own manager must
  review — approving requires entering a suggested incentive %, rejecting excludes it
  from everything downstream. A quarterly report to Finance lists only the approved
  rows; Sales OS never computes or stores an actual payout figure, same Finance-owns
  Payment/Invoice boundary the PRD already draws. **Real gap found while drafting,
  needs a decision before this is scoped for build:** "GM gets automatic edit access
  to any entry" was assumed to piggyback on the existing manager-visibility pattern,
  but that pattern only ever checks one level up (`manager_id`) — if a GM sits two or
  more levels above a rep, today's mechanism would **not** actually reach them
  without new work (either confirm Cabio's real org chart makes every GM a direct
  `manager_id`, or build a new recursive up-the-chain RLS check). **Smaller open
  questions:** the exact fixed list of support types beyond Demo/Training/
  Installation; whether Finance gets an in-app screen or a periodic export; whether a
  rejected entry is visible to the rep who logged it; whether the rep can edit/
  withdraw an entry before their manager reviews it. Full write-up:
  `docs/Discussion-Opportunity-Support-Attribution-2026-09.md`.

- **Annual Development-Activity KPI — a real manager-set target, tracked against
  Sales Development Activities.** Decided with Haroon 2026-08-27
  (`docs/Discussion-Sales-Development-Activities-2026-08.md`): once Sales Development
  Activities exist, a manager should be able to set an annual target for a rep (e.g.
  "4 trainings this year") and see actual-vs-target attainment for it, the same idea
  as the revenue target in Target Planning but for a count of development activities
  instead of money.
  **Architecture decision, made 2026-08-27:** this does **not** get bolted onto the
  `target_plan` table (Target Planning, now built and E2E-verified, 2026-09-17). That
  table is revenue-only (a currency amount) and quarterly only, by design — forcing a
  count-based, annual metric into the same row would complicate the migration and
  produce a confusing half-currency/half-count table. Instead, this gets its **own
  table** later (something like `annual_kpi_target`: user, SBU, year, KPI type, target
  count), reusing the same manager/RLS scoping pattern Target Planning established.
  **Sequencing:** deliberately last in line — Target Planning's scoping pattern now
  exists to copy from; still needs Sales Development Activities (to have real logged
  activity counts to compare against) built first. Not yet scoped as a formal
  implementation plan; nothing implemented.

- **Activity log privacy hole — some entries are visible to everyone in the
  company, not just the rep's own manager chain. Confirmed live 2026-09-10
  with a real example, awaiting Haroon's decision on approach.** Surfaced
  2026-08-27 while scoping Sales Development Activities (`docs/Discussion-
  Sales-Development-Activities-2026-08.md`). Every activity a rep logs is
  supposed to be visible only to that rep and their reporting chain
  (manager, GM, etc.) — same as everything else in the app. But there's an
  existing bug in the database-level rule that enforces this
  (`activity_tier_visibility`): for any activity that isn't attached to a
  specific Opportunity, the rule doesn't restrict it at all — it's visible
  to every logged-in user, any role, any zone, because of an unconditional
  `opportunity_id IS NULL` clause in the policy's `OR` chain. The new Sales
  Development Activities (conferences, training, certifications) are
  designed to never be attached to an Opportunity or even an Account, so
  every single one of them will fall into this open bucket.
  **Confirmed live against Dev, 2026-09-10:** on Al Shifa Hospital's
  Activity tab, Shruthi (Area Manager, Bangalore, Imaging SBU, reports to
  Haroon) can see all 3 of Fahad's deal-less activities (Sales Staff,
  Mangalore, Imaging SBU, reports to Fazal) — no relationship between them
  at all in zone, SBU-tier, or reporting chain. Confirmed via direct query
  (`activity.opportunity_id IS NULL` on all 3 rows). Two screens are
  exposed today: the Account and Project activity tabs
  (`activity/repository.py`'s `list_by_account`/`list_by_project`), which
  rely solely on this RLS policy with no extra check of their own. The
  Daily Activity Report is *not* affected — it has its own separate
  hierarchy filter in application code (`_apply_daily_report_scope`,
  mirroring `TEAM_SCOPE_BUILDERS`), independent of this RLS rule.
  **Proposed fix, not yet built:** replace the `opportunity_id IS NULL`
  bypass with the same manager-chain check `_apply_daily_report_scope`
  already applies correctly, expressed as a database rule (not a
  per-screen check) so it automatically covers every current and future
  place that lists activities — consistent with this app's existing
  "RLS first" architecture principle, and with how the `opportunity_id`-
  linked branch of this same policy already works. **One open design
  question to resolve before building:** for `MANAGER_NOTE` specifically,
  `user_id` (who the note is about) and `created_by` (who wrote it) are
  different people — needs a decision on which one's chain should govern
  visibility for the fallback rule. **Basheer's call: discussing with
  Haroon before deciding how to build this** — not urgent (nothing
  customer-sensitive exposed in the confirmed example, but real internal
  manager-coaching and personal remarks were), not yet scoped or built.
  **Decided 2026-10-16 (Basheer):** for a Manager Note, visibility follows
  the rep the note is about (`user_id`), not the writer. Ready to scope.
  **Manager Note part built on Dev, 2026-11-21** (migration `0067`, applied to Dev; plan:
  `docs/Manager-Note-Privacy-Implementation-Plan.md`) — Manager Notes are now private to the rep,
  the writer and their managers; Dev E2E passed 23 Nov (26 of 27, 0 Fail); UAT gets it with the next full move. **Still open:** every other
  activity type with no Opportunity (visits, calls, ordinary notes, Sales Development Activities)
  stays visible to everyone — option A, recorded as decided, not built.

- **`sales-os-app/src/App.jsx` legacy `/prototype` route still says
  "Sales Manager."** Mock-data-only route, unaffected by the real Sales
  Manager Tier Collapse elsewhere in the app. Not yet decided whether the
  prototype route is worth touching at all — Basheer's call, pending.

- **Parent-account cycle guard — recursive-CTE optimization, not needed yet.**
  `AccountService._creates_cycle` (`backend/app/domains/account/service.py`)
  walks the ancestor chain with one DB round-trip per level; full reasoning
  and the CTE alternative are in that function's own docstring, not repeated
  here. Revisit only if a future milestone introduces deeper hierarchies.
- **Parent/Child account navigation — richer `initialData` instant-paint.**
  Surfaced during Milestone 1 "Parent Customer display" planning (2026-07-10,
  see `docs/Prototype-Production-Parity-Audit.md` §6). `Customer360Screen.tsx`'s
  `account.parent_account`/`account.child_accounts` are typed as a minimal
  `AccountRef {id, name}` — clicking a parent or child link still paints
  instantly from that (and reliably kicks off an immediate background
  refetch), but the *initial* paint only has a name, no
  zone/payer_behavior/counts, unlike Directory-list navigation which has
  all of that from its already-fetched row data.
  **Why it's cheap, if picked up later:** `account.zone` is a separate,
  non-self-referential relationship — always eager-joined regardless of nesting —
  so `parent_account.zone` is already in memory once `parent_account` loads; no
  extra query needed to expose it. For `child_accounts`, the `list_children()`
  repository query would just need `joinedload(Account.zone)` added to its
  options — one wider `SELECT`, not an extra round trip. Still 2 queries total for
  the whole account-detail endpoint, same as today.
  **What it'd take:** (1) backend — use `AccountListResponse` (zone, payer_behavior,
  parent_account_id) instead of the minimal `AccountRef` for `parent_account`/
  `child_accounts`, safe one level deep (no self-referential recursion risk since
  neither field nests a further `parent_account`); (2) frontend — `DemoApp.tsx`'s
  `selectedAccount` state (currently typed `{id, name}` only) needs widening to
  carry the richer object through `handleSelectAccount`, so it flows into
  `Customer360Screen`'s `initialAccount` prop → `useQuery`'s `initialData` the same
  way Directory-list navigation already works. Real cost is a slightly heavier
  payload on every account-detail fetch — negligible, and zero for the majority of
  accounts with no parent/children.
- **NPS field range enforcement + product dropdown label consistency (two-fix commit).**
  Surfaced during `Customer360Screen.tsx` Commit B E2E verification (2026-07-06).
  (1) NPS Score on Stakeholders. Standard NPS (Bain & Company): each person
  answers 0–10 (9–10 Promoter, 7–8 Passive, 0–6 Detractor); -100 to +100 is a
  group's figure (% Promoters − % Detractors), never one person's. The app
  takes -100 to 100 per contact (form limits, `stakeholder_schemas.py:13`,
  DB check `stakeholder_nps_score_check`) and Sentiment is picked by hand,
  separately, with "Neutral" for the standard "Passive".
  **UAT usage, read-only query 2026-10-26** (Plan & Chore, Basheer's
  request): 466 contacts at 404 of 701 hospitals. NPS Score set on 19
  (17 by Arun Adarsh, 2 by Fazal; values 20–90, used like a 0–100
  satisfaction mark — 50 is both Neutral and Promoter, 40 is Promoter).
  Sentiment set on 142 (Neutral 82, Promoter 56, Detractor 4), by 12
  people (Fahad 74). So Sentiment is in real use; the score barely is.
  Shown only on Customer 360 → Stakeholders; no report reads either.
  **Basheer's preference 2026-10-26:** keep Sentiment only; remove the
  NPS Score. **Decided 2026-11-07: remove it from the Stakeholders tab
  (Haroon via Basheer);** BR-ACC-01 and ADR-007 note the change. Still
  open: what
  happens to the 19 saved scores (hide them, or delete them with a
  database change), and "Neutral" vs "Passive" (signed requirement 5.2
  says "Promoter / Neutral / Detractor"). Once agreed: update BR-ACC-01,
  ADR-007, the New Stakeholder help (help plan section 7), the UAT User
  Manual (A2 "Add a contact", Part B Customer 360), physical-data-model,
  Business-Rule-Implementation-Matrix BR-ACC-01 and Regression-Test-Plan
  NPS lines.
  ~~(2) Opportunity item-picker renders `{p.name}` only; Installed Base dropdowns
  render `{p.name} — {p.model_number}`. One-line fix in `Customer360Screen.tsx`
  line ~928 (still present as of `1bc4678`).~~ — **INVESTIGATED AND DROPPED,
  2026-08-17: the premise doesn't hold against real data.** Checked both
  claims directly: no two products in the catalog share a `name` (zero
  duplicates, confirmed by query), so there's no actual disambiguation gap
  for a model-number suffix to close; and `name` is already, for ~27 of 29
  real products, a literal `"{oem_name} {model_number}"` concatenation
  (e.g. `EDAN` + `SE-1200 Express` = `EDAN SE-1200 Express`), so appending
  `— {model_number}` would mostly just repeat the model number a second
  time on the same line. Also confirmed the Installed Base dropdown does
  **not** currently show the model number either (only the read-only
  saved-asset summary row does) — the original "Installed Base already
  does this" half of the claim was itself inaccurate, likely stale since
  `Customer360Screen.tsx`'s MUI rewrite. One real product (`Siemens USG
  M/c`, model `P500`) has a name that doesn't surface its model number,
  but that's a single mislabeled row, not a systemic pattern worth a
  cross-cutting fix. Not picked up.
- **`OpportunityDetailScreen.tsx` — convert Products/Splits/Stakeholders inline edit
  forms to `FormModal` (desktop UX fix).** Surfaced during E2E verification 2026-07-06.
  On desktop (1920px) the inline edit mode for Products, Splits, and Stakeholders tabs
  renders as form fields floating inside the narrow content column — looks stranded and
  unfinished compared to the modal pattern used elsewhere. Not "free" to fold into an
  already-planned touch of the file — it's its own standalone future change.
- **Round 1 activity query optimization — never ported to the opportunity-scoped
  path.** `activity/service.py::list_by_account` sources its `total` from
  `account.activity_count` (no separate COUNT query); `list_by_opportunity` still
  does the old 3-round-trip pattern (`opportunity_exists` + `list` + a separate
  `count_by_opportunity`). Minor now that the backend concurrency fix removed the
  actual bottleneck, but a real, verified gap. Also: `ActivityRepository.count_by_account`
  is now dead code (only referenced in tests, never called in production) — confirmed
  via repo-wide grep. And `list_by_account`'s own `total`/`total_pages` response fields
  are a "lower bound" approximation (`offset + len(items)`), not an accurate count —
  works today only because `Customer360Screen.tsx` overrides it with `activity_count`;
  any other caller of that endpoint would get a wrong total. Low priority, not
  demo-blocking, but a real correctness gap in the API contract.
- **Input text size/weight on migrated `TextField`s.** Every pre-migration
  Tailwind file used a shared `inp` constant with `text-sm font-medium`
  (14px/500) on every text input. No migrated file's `TextField`s carry an
  explicit override — MUI default typography (~1rem/400) instead. Confirmed
  present in `QuickLeadModal.tsx`, `OpportunityDetailScreen.tsx`, and
  `Customer360Screen.tsx`. Basheer's call: fix once, holistically, in the
  theme (`src/theme/index.ts`'s `MuiOutlinedInput`/`MuiInputBase` override)
  rather than per-file. Grep `size="small"` across migrated files first.
- `statusColors.ts` — now in `docs/MUI-Good-Practice-Implementation-Plan.md`
  (D6, step 4). Original note: create as one pass after Tailwind migration; consolidates
  ~11 files; resolve emerald-50-vs-100 (and any other weight inconsistencies) at
  that time from complete view.
- **Type the shared frontend service functions properly.** `listUsers`
  (services/masterData.ts), `listAccounts`, `listOpportunities`,
  `updateOpportunity` (services/accounts.ts) — and likely their siblings —
  return `Promise<unknown>` instead of a typed shape, forcing callers to use
  `any[]`/local inline types. Cascades — consumed by Customer360Screen.tsx,
  CustomerDirectoryScreen.jsx, QuickLeadModal.tsx, LogActivityModal.tsx,
  OpportunityDetailScreen.tsx, OpportunityPipelineScreen.tsx,
  MarketingLeadCreateModal.tsx, TargetPlanningScreen.tsx (the last six carry
  a stopgap-type note pointing here; remove them once fixed).
  Deferred because it's a shared-service-layer change, not part of any
  single file's migration. Post-migration, medium priority.
- **Next Actions screen: show everything + search/filter bar (by account/hospital
  name, reminder text, overdue, completed), replacing the Pending/Completed
  toggle.** Raised by Basheer 2026-07-06 as an alternative to the include_completed
  bug fix; not adopted then (minimal fix chosen instead).
  Would need: backend query params on `/reminders` (`search`, `status:
  pending|completed|overdue|all`) built server-side to preserve pagination
  (reminders never get deleted — BR-ACT-04 mandates one per Activity, so the
  dataset grows indefinitely); `Reminder`/`Activity` already joins `Account`
  (`lazy="joined"`), so hospital-name search is cheap. Open question never
  resolved: what "name" should match — reminder_text, opportunity name, or a
  stakeholder/contact name (no such field exists on Reminder/Activity today —
  would need a new join if that's the intent). Frontend would replace
  `NextActionsScreen.tsx`'s `ToggleButtonGroup` with a search field + status
  filter. Not started.
- **Consolidate +LOG / +LEAD into context-sensitive global buttons — now
  PARTIALLY DONE, not fully.** Was: 3 independent `LogActivityModal` mounts
  (`DemoApp.tsx`, `Customer360Screen.tsx`, `OpportunityDetailScreen.tsx`).
  During the Project Details activity-logging build (`6075c80`, 2026-07-06),
  Project Detail was wired into `DemoApp.tsx`'s existing header `+Log` button
  instead of adding a 4th independent mount — `DemoApp.tsx` now has
  `selectedProject` state + `onSelectProject`/`openLogActivityRef` plumbing,
  proving the "lift state into DemoApp" approach works in practice.
  **Still remaining:** `Customer360Screen.tsx` and `OpportunityDetailScreen.tsx`
  still each have their own separate `LogActivityModal` mount, untouched —
  retrofitting those two onto the same header-button pattern is the rest of
  this item. Same rationale as before (duplication is what let the
  `.then()`-vs-`useQuery` defect go unnoticed). Sequence after the MUI
  migration backlog, or opportunistically if either file is touched again.
- **Extract a shared `BackButton` component.** The circular `IconButton` +
  `ArrowBackIcon` control (Frontend-Implementation-Standards.md §6.6 item 7)
  is inlined in `OpportunityDetailScreen.tsx` and will be needed unchanged in
  `Customer360Screen.tsx`, `ProductCatalogScreen.jsx`,
  `ProjectDirectoryScreen.jsx` when they migrate. Do as its own small refactor,
  or fold into the second of these files to migrate.
  **Low priority (Basheer, 2026-11-01):** the standard (§6.6 item 7) now
  stands without the shared component. Screens that still differ are
  listed under their screen in "Front-end standardisation fixes, by
  screen" (Parked initiatives above).
- **§6.7 enforcement gap** (Frontend-Implementation-Standards.md). No mechanical
  guard against hardcoded hex colors drifting back into per-component `sx`
  props (theme should be single source of truth). Post-demo, not blocking.
- **§9 enforcement gap** (Frontend-Implementation-Standards.md). §9's checkmarks
  are self-reported and have already drifted silently twice
  (`LogActivityModal.tsx`, `OpportunityDetailScreen.tsx` both mislabeled
  "React Query ✓" while still using manual `.then()`). Candidate guards: grep
  `.then(` in files listed "React Query ✓"; grep `: any`/`any[]` in files
  listed "TypeScript ✓". Post-demo, not blocking.
- **Inline "+ New Stakeholder" shortcut from the Opportunity Stakeholders tab.**
  `OpportunityDetailScreen.tsx`'s "Link Stakeholder" form only lists existing
  account-level `Stakeholder` records — no way to create one without leaving
  the opportunity. Not a data-model gap (Stakeholder is always account-scoped).
  Reuse `Customer360Screen.tsx`'s existing "New Stakeholder" `FormModal` field
  set/service call, then `addOpportunityStakeholder` to link it. Basheer's
  call: hold as deferred.
- **`brand` filtering on `ProductService.list_products` — not implemented.**
  If real brand filtering is ever needed, add it to
  `ProductService.list_products`/`ProductRepository.list_products` and add
  a genuine test for it then — not before.
- **Opportunity-Assignment Notifications — three pieces deliberately
  deferred, not built.** Built 2026-08-24 (`b772416`, plan in
  `docs/Opportunity-Assignment-Notifications-Implementation-Plan.md`):
  a header bell notifies a user when someone else assigns them an
  Opportunity, with an interrupting dialog for IndiaMART-sourced leads
  (4-hour buylead-credit SLA). Explicitly out of scope for that build:
  (1) notifying the *previous* owner when displaced by a reassignment;
  (2) a full notification history page beyond the header dropdown's
  recent list; (3) real push notifications (service worker + backend
  push sender) that would reach a recipient whose app/phone is fully
  closed — the shipped urgent dialog only helps if the app is already
  open when it polls. Also not wired: BR-OP-06's Stalled-opportunity
  notification, though the generic `notification` table this feature
  introduced is shaped to support it later without rework.
- **`pool_pre_ping` health-check round trip on every DB connection
  checkout — app-wide latency, deliberately not touched.** Surfaced
  2026-08-23 while root-causing the reminders-dialog latency
  (`docs/Progress-Archive-2026-08.md`'s 2026-08-23 entry). Adds ~60-100ms
  to every single API request. Removing it in favor of
  `pool_recycle`-based staleness handling (`backend/app/db/session.py`'s
  `engine`) would save that app-wide, but trades off some
  connection-error resilience — on a live shared dev DB, Basheer should
  make that call deliberately, not have it bundled into a quiet perf
  patch. Not started.
- **`sales-os-app` has a real `typescript`/`openapi-typescript` peer dependency
  conflict.** Surfaced 2026-08-02 deploying the UAT frontend to Render, which
  does a genuinely clean `npm install` — `package.json` declares
  `typescript@^6.0.3`, but `openapi-typescript@7.13.0` (dev-only, used solely
  by the `generate:types` script) peer-requires `typescript@^5.x`, so a clean
  `npm install` fails with `ERESOLVE`. Not caught locally because Basheer's
  local `node_modules` predates the `typescript` 6.x bump and was never
  reinstalled from scratch. Worked around for UAT with
  `npm install --legacy-peer-deps` in Render's Build Command — safe there
  specifically because `openapi-typescript` never runs during `vite build`,
  but the underlying mismatch is still real and will hit the same wall on
  any other clean install (a new dev machine, CI, Prod's frontend build).
  Real fix: either downgrade `typescript` to `^5.x` or wait for
  `openapi-typescript` to support the `6.x` peer range — not decided yet.
  2026-10-17: hit again on the `/build` worktree's first install (`npm
  install` and `npm ci` both fail with `ERESOLVE`); worked around with
  `npm ci --legacy-peer-deps`, safe there because `/build` never runs
  `generate:types`.
- **`npm audit` reports 9 vulnerabilities (1 low, 8 high)** in `sales-os-app`'s
  dependency tree, surfaced during the same 2026-08-02 UAT frontend deploy.
  2026-10-17: a clean `npm ci` in the `/build` worktree reported 15 (1 low,
  2 moderate, 12 high).
  Pre-existing, not introduced by that deploy. Needs a proper look (`npm
  audit` for detail, then `npm audit fix` or manual upgrades) — not done
  under Monday-deadline time pressure.
  **Libraries users run updated 2026-12-26 (`e79968b`):** 0 warnings in what
  users run. The warnings in build-only tools are still not looked at.
- **`restore_uat.ps1` real mode may not restore over an existing database
  (found 2026-12-26, move-plan review; from reading the script, not run).**
  It loads the backup without clearing the target (no `--clean`), so it is
  only sure to work into an empty database. Fix or write the steps before a
  restore is ever needed.
- **`sales-os-app`'s production JS bundle is 1.58 MB**, over Vite's 500 kB
  chunk-size warning threshold — flagged in the same 2026-08-02 UAT deploy
  log. Performance item (code-splitting via dynamic `import()`), not a
  correctness one. Candidate approach in the build's own warning: dynamic
  imports or `build.rolldownOptions.output.codeSplitting`.
- **Opportunity cloning: fill a Repeat Order Opportunity from the
  customer's last order — idea, not planned (2026-08-05).** Considered
  with the Fast-Track work and kept separate.

- **Account Manager concept — relationship ownership distinct from
  Opportunity ownership — not yet conceptualized.** Raised in leadership
  discussion, 2026-08-05. Idea: a named Account Manager owns the overall
  relationship with a customer (hospital), responsible for mining further
  business there, as distinct from whoever owns a given Opportunity at that
  account. Today `Account` has no owner concept at all — only Opportunities
  have an `owner_id`. **Basheer's explicit call: this needs to be
  conceptualized and presented to Haroon and Latheef Bhai before any
  implementation work starts** — not a build item yet, don't design ahead of
  that conversation.
  **Update 2026-08-06:** this isn't starting from a blank page — the PRD
  already specifies it. §6.3 "Account Manager Assignment" and §6.3A "Customer
  Ownership Management" call for an optional "Primary Account Manager" per
  customer account, explicitly noted to "coexist with product-category
  ownership" (a separate, also-unbuilt PRD concept). Full analysis in
  `docs/Discussion-Strategic-Growth-Topics-2026-08.md` §2 — worth bringing to
  the Haroon/Latheef conversation as a starting point.
  **Closed for now (Basheer, 2026-11-24):** optional in the signed scope,
  removed from the Phase 1 list. Reopen only if the leadership team asks.
- **New lines of business — geography expansion via joint venture partners —
  not yet conceptualized.** Raised in leadership discussion, 2026-08-05.
  Cabio is considering partnering with a third party to sell Cabio's
  products in a new geography as a joint venture. Open question: how would
  that kind of expansion be represented in the system — a new `Zone`, a
  different `SBU`, a distinct owning entity/tenant, or something else
  entirely — given the current model assumes Cabio is the single selling
  entity throughout. No design work started; likely the largest-scope item
  of the four raised in this meeting, worth scoping carefully before
  committing to a data-model direction.
