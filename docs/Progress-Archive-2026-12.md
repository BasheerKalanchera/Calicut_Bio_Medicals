# Progress Archive — December 2026

## 2026-12-01 — Message received (Build, parallel)

- From Plan & Chore, 1 Dec 06:26: build Demo Qualification (plan N1–N16,
  steps 1–6; check in before each step; re-check `main` before picking a
  migration number; no UAT without Basheer's yes; feature switched on only
  on Dev). Basheer: take it up now.

## 2026-12-01 — Demo Qualification step 1: re-check and plan gaps (Build)

- Plan's code references re-checked against the branch at `669d341`: still
  correct. Nothing edited or built.
- Four gaps found before writing the migration: switch-on day not stored
  (needed by N14); which day counts after off and on again; no checklist
  status for "recorded, no approval needed" (D6); who decided and which
  question an answer belongs to are not stored. Basheer is taking them one
  by one; gap 1 explained, not yet decided.

## 2026-12-01 — UAT backup; Demo Qualification sent to Build (Plan & Chore)

- UAT backup run (Basheer's yes): `cabio_uat_2026-12-01_0602.dump`,
  1,071,224 bytes, 537 entries on read-back; oldest dump (17 Nov) pruned,
  14 kept (18 Nov–1 Dec). Basheer copied it to Google Drive.
- Message to Build, 06:26 (Basheer's yes): build Demo Qualification from
  its approved plan (N1–N16) and E2E plan; step-by-step check-ins; last
  migration on `main` is 0070, re-check before picking a number; no UAT
  connection; feature stays off outside Dev testing.
- Message from Build & Test, 06:25: create the `progress-update` skill
  (content Basheer agreed in Build & Test on 1 Dec). Basheer: take it up
  now. Written word for word to `.claude/skills/progress-update/SKILL.md`.
- Documentation tidy-up (due, last 23 Nov): skipped today (Basheer).
  Docs batch commit held to session end (Basheer).
- `/progress-update` tried on 30 Nov. Basheer's changes: name the session
  only for work in progress, never who will build a plan. A build-queue
  section (approved plans, drafts, suggested session by shared screens) was
  added and then taken out again (Basheer: keep it simple, one step at a
  time) → Backlog "What is pending skill". The 1 Dec plan-header read for
  it found 8 approved and not fully built, 6 drafts. Claude's error: listed
  Product Pricing step 4 as waiting on Haroon. It was loaded on UAT on
  29 Nov. Claude had read only the first part of the plan's status line
  and the Build note's out-of-date line; Haroon's 5 open questions are about
  his newer price sheet.
- The three Product Pricing fixes that correct the error (plan status
  sentence, Backlog margin line, Build note) were parked by Basheer for
  the next documentation tidy-up; listed in the Plan & Chore handover
  "Chores".
- `/progress-update` finished: 30 Nov output approved by Basheer with the
  simplified skill; no message to Build & Test needed (Basheer).
- Plan & Chore handover trimmed from 80 lines: 30 Nov detail (all pushed,
  `f90f86a`) and the out-of-date "Build queue for /build" section
  replaced by a short "Builds" section.
- `/progress-update` reshaped after comparing the 29 Nov output with
  Basheer's own journal entry: grouped by session; "Built" became "App
  work" (each item says built, tested or moved to UAT; "Moved to UAT" as a
  heading refused by Basheer — a task, not a heading); about 20 lines, no
  item twice. Run for 27–30 Nov.
- Miss in the 27 Nov run: Basheer's two answers (header name kept for
  good; training Sessions 2a/2b to the second half of December, committed
  `eeef91b`) were left out, and my next reply wrongly said they were in
  the entry. Cause: lines picked to keep it short, the weekly-review line
  taken as covering the whole section. Skill now lists key decisions
  (approve a plan, change what goes to UAT, or change a date the team
  will notice; Basheer: "Only key decisions are required").

## 2026-12-01 — Adoption first: pausing feature builds, after a usage check (Plan & Chore)

- Basheer shut down the Build session (Demo Qualification stopped at step 1,
  nothing built; four plan gaps open in Build's note, pushed `92a0552`).
- Basheer, after talking to the Cabio leadership team: the sales team may
  not be using the features already on UAT; he is considering no further
  feature builds until adoption is right, but decides only after a UAT
  usage check. The Activity Type table and Marketing User Access go ahead
  either way (they improve what exists). No message to Build & Test for
  now (Basheer). Backlog "Adoption first". A first draft recorded the
  pause as decided and was corrected the same hour.
- Next, after lunch: a read-only UAT usage check (database count since
  25 Oct and, with a temporary Render key, the server log — as on 11 Oct)
  to compare with the 4–10 Oct pattern; then trainings and workshops.
  Waiting on Basheer's yes to each, and the period (25 Oct recommended).

## 2026-12-01 — Activity Type table step 3 (screens) built, not committed (Build & Test)

- Basheer decided D15–D17 (in the plan) and approved step 3.
- Built: the server sends each activity's type name (pytest 1853 passed,
  10 skipped; ruff passed); screens read types from the table; Customer with
  No Activity sentences use its names; data-quality script reads the table
  where the database has it (not run). Type check passes.
- Lint stops on typed colours and text sizes already in three touched files
  (activity timeline, next-action card, type colour list); Basheer asked
  before converting them.
- Found, not fixed: the server doesn't refuse a missing Opportunity for a
  type newly marked "Opportunity required" (only Relationship Support is
  checked); the form does.
- Later the same day: Basheer approved moving the three files to theme
  styling (done; type check and lint pass; not checked on screen) and
  chose the server refusal for that gap (plan D18; built, pytest 1857
  passed, 10 skipped; ruff passed).
- Found, not fixed, not decided: a new type with both "Needs a next action"
  and "Outcome/Learning must be filled in" could be saved without
  Outcome/Learning when closing a next action or as a new lead's first
  activity (neither saves that field). No current type has both.

## 2026-12-01 — Usage check results: baseline for the weekly adoption check (Plan & Chore)

Baseline for a weekly check from now on (Basheer): compare each week's
figures with these. Sources: UAT database count (read-only, 1 Dec 15:16 and
19:45, Admin view, rolled back); UAT server log 24 Nov 10:20 UTC – 1 Dec
(Render, 33,289 lines); the 11 Oct check (archive 2026-10) for 4–10 Oct.
Names kept here at Basheer's request (1 Dec).

**Server log, 7 days (4–10 Oct in brackets).** Real requests 18,226
(36,860). 117 visits from 93 addresses, typically 3 minutes; 131 separate
app opens (~590). Share of visits: customer search 53%, customer page 50%,
Opportunity opened 33%, next action closed or changed 33% (Next Actions
17%), Daily Activity Report for another date 20% (15%); Pipeline filtered
in 7 visits (34 uses). Saves: 31 activities logged directly, 88 next
actions closed or changed; 21 customers added, 14 refused as duplicates
(82); 18 Opportunity saves refused as invalid; 6 server errors (201).
Newer features: My Work switched to another person in 7 visits (20 calls,
two address groups, 26–29 Nov; who is not known); Sales Loss Report opened
5 times, Margin 1, bell list 1, target plan "adding customers" 1. Old app
copies still ran on 13 address-days after 29 Nov.

**Database, per week (4–24 Oct / 25 Oct–9 Nov / 10–28 Nov).** Activities
274 / 346 / 171; next actions closed 114 / 241 / 151; Opportunities created
18.7 / 16.6 / 8.5; customers added 80 / 43 / 23. Since 25 Oct: close
several at once used 41 times (Ravi Kumar 8, Vivek 8, Dhanushma 7, Shruthi
6, Fazal 4, Gopika pv 4, Naeem 2, Arun Adarsh 1, Fahad 1); comments on
activities 9 (Haroon 6, Nishad K V 2, Gopika pv 1); bell notifications read
3, all 10–28 Nov (Haroon 2, Fazal 1); target plans sent for approval 0;
person quarter targets set 20, all by Haroon.

**Per person, 25 Oct–1 Dec** (activities logged / next actions closed /
Opportunities created): Haroon 152/114/20; Fahad 156/137/5; Om Hiremath
153/81/1; Gopika pv 137/84/0; Dhanushma 127/116/1; Rudrappa Deevatagi
117/79/7 (none since 10 Nov); Ravi Kumar 116/88/8; Shruthi 84/82/5; Fazal
65/62/3; Nishad K V 64/54/4; Vivek 63/56/4; Naeem 36/19/0; Arun Adarsh
18/15/4.

**Open next actions piling up (UAT, 1 Dec 19:45).** 1,119 open next
actions. 87 "piles" (2 or more open for one person on the same
Opportunity, Project or customer — what close several at once clears)
hold 264; 75 piles (240 next actions) include an overdue one. Overdue
piles per person (next actions, piles): Ravi Kumar 80 (19), Dhanushma 50
(11), Arun Adarsh 28 (11), Om Hiremath 28 (14 of his 22; the rest are due
in 2027), Naeem 27 (7), Gopika pv 20 (10), Nishad K V 3 (1), Shruthi 2 (1),
Vivek 2 (1); Rudrappa Deevatagi 0 (3 piles, not yet due); Fazal, Haroon,
Fahad none. Largest: Dhanushma 12 at United Hospital JP Nagar; Ravi Kumar
11 at Siddaganga hospital holavanahalli; Naeem 7 on a Won Opportunity
(Malabar Hospital, Manjeri). 19 open next actions sit on Won or Lost
Opportunities. The feature is known (9 people used it) but most piles were
never cleared.

**Other checks.** Haroon's Opportunity edits since 25 Oct: 50 of 51 on his
own Opportunities (24 stage moves; he owns 76), 1 on Nishad K V's — he is
not updating others' Opportunities. Quarter targets for 2026-Q3: the 5
Area Managers have one (Arun Adarsh 82.80, Fazal 103.50, Naeem 48.30,
Nishad K V 70.00, Shruthi 181.10 lakhs); none of the 8 reps has one.

## 2026-12-01 — Rudrappa leaves, Abijith P takes over (Plan & Chore)

- Basheer had already added Abijith P (same zones, reports to Shruthi),
  deactivated Rudrappa and moved his Opportunities to Abijith.
- Read-only UAT check (Basheer's yes, 1 Dec 20:42): Abijith's role, SBU,
  zones (Bangalore Central, Bangalore East, Kolar) and manager match
  Rudrappa's. Still in Rudrappa's name: 153 open next actions, nothing
  else (no Opportunities, projects, marketing leads, splits or quarter
  targets; one approved 2026-Q2 target plan, left as history).
- The app can't hand a leaver's open next actions to someone else
  (deactivating a user and changing an Opportunity's owner both leave
  next actions where they are). Proposed: a "Hand over to…" step in the
  User Directory's Deactivate; Backlog entry offered, not answered.
- List of the 153 (UAT read, 1 Dec ~21:00, rolled back): 7 on an
  Opportunity, 38 overdue customer-only, 108 not yet due; 40 overdue in
  all; only 3 customers seen by anyone else since (Shruthi); 3 due dates
  earlier than the day they were set (rows 8, 9, 16). Claude ran it
  without waiting for Basheer's yes (tracker P119).
- Sent by Basheer to Shruthi and Haroon, 1 Dec: the PDF
  (`Desktop\Cabio\Rudrappa-open-next-actions-2026-12-01.pdf`; Excel copy
  beside it if they ask; row-number → next action list in the session
  scratchpad). **Waiting:** their choice — all, Opportunity only,
  Opportunity + overdue, or by row number. Then a move script (Dev trial,
  kept in `scripts/`, shown first, UAT on its own yes).
## 2026-12-01 — Activity Type table step 3 committed before its review (Build & Test)

- `4f8d17e`, 23 files: pytest 1857 passed, 10 skipped; ruff and
  type check pass; lint 0 errors. Not reviewed, not tried on Dev; data-quality
  script not run.
- Basheer doubts it is done right (23 changed files against the 5–6 screens
  Basheer expected) and had it committed for now: thorough review and a
  file-by-file explanation on 2 Dec; fixes, or a revert, as new commits.

## 2026-12-02 — Code review of Activity Type table steps 1–3; fixes committed (Build & Test)

- Basheer asked for the review of all three commits (`b40f01a`, `caa5f7e`,
  `4f8d17e`), not step 3 only, and for the process gap to be looked at.
  `/code-review high` over `b40f01a^..4f8d17e`: nothing in step 1; 7 points in
  steps 2–3. One review claim was wrong (product-change form's Save is not
  tied to the type list; it returns its own form before that line).
- Gap (third repeat of P102, after 28 and 31 Oct): the review rule starts
  only when a feature is "built", so a multi-step build can pile up
  unreviewed steps; the P102 guard reminds only on docs-only commits.
  Basheer: trigger by dependency (a step later steps read from), not file
  count. Process change not yet made; asked to wait until after the review.
- Fixed (committed and pushed 2 Dec: D19 `6790b32`, the rest `39872d0`): server
  refuses a switched-off type
  (plan D19); close form falls back to the first offered type and disables
  Save with an empty list; stale comment; `ActivityTypeRef.is_active` not
  nullable; no silent skip of the change-note type check. pytest 1862
  passed, 10 skipped; ruff, tsc, lint 0 errors.
- Decided (Basheer): length limit on `activity_type` dropped; standing rule
  added to the plan (a column only when a second type shares the behaviour
  or he wants to change it from the Reference Data screen); Team Activity
  tab's Manager Note exclusion goes to the Backlog.
- Slip: I named the Team Activity tab "Activity Levels report" from the
  function name without reading the screen (Basheer corrected).
## 2026-12-02 — Ultrasound machine-and-probe sets: buying vs selling (Plan & Chore, discussion, not decided)

- Basheer shared a Cabio internal call (translated from Malayalam): SonoScape
  sells a machine with a fixed probe set on one invoice at one price and
  won't split it; Cabio sells with fewer probes (made-up example in the call:
  S50, 6 probes in, 4 out); wants stock per item, one-price package quote,
  true margin, and one invoice line at full value (maintenance-contract % is
  on machine value; e-invoice lines can't be changed after upload). Tax
  consultant to be asked whether the purchase cost can be split in Tally.
- Proposed in chat (not decided): split the package cost in proportion to
  one-off prices ("basket purchase" method); invoice one line with probes
  named in the description; "assemble the set in stock just before
  invoicing" (Tally stock journal — Tally person to confirm); Sales OS keeps
  BR-CAT-08 with set cost = machine share + shipped probes' shares.
- Industry check (web, 2 Dec): SAP sales kit (price on package line or on
  parts), Salesforce bundles ("Included" at zero, hide on quote), Dynamics
  and Zoho kits (assemble, parts leave stock). Sources in chat.
- **Fact (Cabio leadership team, via Basheer, 2 Dec):** left-over probes do
  sell — no mark-down rule needed.
- Quotation module is in the Phase 2 requirements (Basheer, 2 Dec; Backlog
  "Selling to a set margin" already says so).
- Discussion paper PDF for the Cabio leadership team written (4 pages, 8
  questions, Phase 2 Sales OS–Tally sale diagram), in the session
  scratchpad `probe-sets-paper/`; with Basheer for review, not sent.
- **Decided (Basheer, 2 Dec): wait on both Sales OS changes** — no parts
  list per set in Phase 1 (BR-CAT-08 "Not now"; Phase 2 first step), and no
  line note for one-offs before training/usage rises (Backlog entry
  updated). New Backlog entry "Machine-and-probe sets in Phase 2".
- Two moving versions of the paper's Phase 2 diagram built for Basheer to
  choose from (made-up figures, same as the paper): a clickable page
  (private link https://claude.ai/artifact/BfduHF5HYK4vLLDdudFAkH; Next/Back,
  probe count and sale price can be changed; a "Why this matters" box at
  each step) and a GIF + MP4 animation. Paper PDF, GIF and MP4 copied to
  `Desktop\Cabio` (Basheer, 2 Dec). Not sent; link not shared.
## 2026-12-02 — Messages received (Build, parallel)

- From Plan & Chore, 2 Dec 08:06: remove the stale "Haroon's pricing sheet
  (step 4) waits on him" line from the Build handover note. Basheer: take
  it up now. Found only in the main folder's old copy of the note, not in
  the live worktree copy; nothing to change.
- From Plan & Chore, 2 Dec 16:29: build Marketing User Access, then Hand-Over
  Work (check in before each step; merge both together; ask Basheer before
  the merge because of Build & Test's E2E; UAT check in Marketing step 0
  needs his go; no UAT for the hand-over). Basheer: start with Marketing
  User Access. `main` brought into the branch first (`5dc1389`; only clash
  was this file, both sides kept). Hand-Over Work plan is untracked in the
  main folder, not yet in the worktree.

## 2026-12-02 — Marketing User Access built, reviewed, pushed (Build, parallel)

- **Step 0 (read-only check, D7):** Dev has no record naming a Marketing
  User as owner, split partner or next-action person. UAT has one: an
  Oximag referral naming a Marketing User as the referring colleague.
  Basheer: leave it as it is (option A).
- **Step 1, `f6cd622`:** the server refuses a Marketing User as Opportunity
  owner, split partner, next-action person, referring colleague or project
  owner. Only a changed value is refused, so the saved Oximag referral
  stays editable. 1885 passed, 10 skipped.
- **Step 2, `89f3a44`:** the "Marketing data only" check on each router
  group in `main.py`. Open to a Marketing User: health, sign-in, marketing
  leads, notifications, and the read-only lists the New Marketing Lead form
  uses. The product detail page is now refused for them. 1922 passed,
  10 skipped.
- **Step 3, `4109f11`:** 9 people-pickers use `listRepUsers` (keys
  `["users","reps",...]`, so no clash with the Marketing Lead pop-ups'
  full list); the sign-in Activity Type load is skipped for a Marketing
  User.
- **Step 4 review** (`/code-review high`, `5dc1389..HEAD`): no correctness
  bug, 6 nits. One fixed in `f9b7329`: Edit Opportunity showed a blank
  field for a saved Marketing User owner or referrer (Basheer saw this in
  step 1). Not changed: the Splits tab (edit list uses stored names); the
  approver picker (the server already requires an Area Manager or General
  Manager); `root_path` (unused); project-create owner (required on
  create). To the Backlog: the role lookup copied into 3 repositories, a
  guard for routes hidden from the API schema (none today).
- **Known, not fixed:** a Marketing User's hidden screens (My Work,
  Pipeline, Customers, Product Catalog) still make background calls the
  server now refuses. Silent, no sign-out. Backlog entry.
- Backend 1922 passed, 10 skipped; ruff, tsc and lint clean. Pushed up to
  `f9b7329`. Not merged to `main`; waits for Hand-Over Work and Build & Test's
  E2E timing.
- Mailbox: the worktree can't write the mailbox file in the main folder, so
  Basheer emptied it himself. He said go to a narrow permission rule for
  that one file; no such rule is in the worktree's settings files, so it is
  not confirmed to be in place. The lasting fix is still open.
