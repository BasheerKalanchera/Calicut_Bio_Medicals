# Handover — Build & Test session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
keeps its own note: `.claude/session-handover-plan.md`. Only the Build & Test
session edits this note._

## Reminders
- api.ts guard is on (`5ca17aa`): a backend fix commit must carry the
  matching api.ts (`sh .githooks/check-api-types.sh --write` stages it).
- UAT code is at `0b36a75` since the 29 Nov move (`origin/uat`, checked 16:13;
  Basheer: move happened; database version not checked by this session). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").

## NEXT — Activity Type table: show the docs-batch commit, then retro
- Plan `docs/Activity-Type-Table-Implementation-Plan.md` (D1–D19); E2E plan
  `docs/Activity-Type-Table-Manual-E2E-Test-Plan.md`. Built here on `main`.
- Steps 1–3 and the review fixes are committed and pushed (`b40f01a`,
  `caa5f7e`, `4f8d17e`, `6790b32`, `39872d0`, docs `465a155`). 0070 on Dev.
- **E2E done 2 Dec: 41 of 41 have a Pass line** (P1–P4 and 37 numbered
  steps; P1–P4 written 2 Dec from the evidence, with notes). Results and
  findings: Progress-Archive 2 Dec "Build & Test — 2 Dec, Activity Type
  table E2E start". Plan and archive edits are **not committed yet**.
- Left on Dev (activities can't be deleted): C1 Conference/Expo, C2 Call and
  follow-up (due 9 Dec), two mistaken saves from A/B.
- **Step 4 (docs wording) written 2 Dec, approved "go ahead.", not committed**:
  Business-Rules, rule matrix, both data-model docs, API-Catalog,
  Exception-Report plan, this plan's status line. Extras beyond what he saw
  are listed in the archive entry; report them.
- Docs batch next: stage with `.claude/tools/stage_docs.py`; Business-Rules.md
  also holds Plan & Chore's uncommitted hunks, so stage only mine. Leave out
  CLAUDE.md, Backlog, discussion papers, Payment Terms, Pricing, Sweep log,
  Hand Over Work plan/E2E, `scripts/move_next_actions.py`,
  `.scratch/c_drive_advisor.py`. Check the last 3 commits for duplicate
  archive entries. Show file list and message to Basheer first.
- Retro for 2 Dec written at wind-up (15 corrections,
  `docs/Session-Retro-Build-and-Test.md`); goes in the docs batch.
- **Open questions for Basheer:** (1) the Plan & Chore mailbox message (Build
  & Test finishes Activity Type, then runs Marketing and Hand Over Work E2Es
  after `/build` merges): my suggestion is "after this E2E", not yet
  answered, and the archive line says "asked again". (2) Process fix
  (dependency-based review trigger, "Reviewed up to" line, P120): waits for
  his go; show the plan first. (3) Reference Data Add form refusing "Needs a
  next action" with "Outcome/Learning must be filled in" (asked 1 Dec;
  changes that screen's plan). (4) Add the D17 quiet-refresh gap (list loaded,
  later request fails while a form is open; only I1 covers it) to the plan's
  "Not tested on Dev" list: offered, not approved.
- **One-time width trial** (Basheer, 29 Nov) was run on this E2E's H1/H2:
  exact measurement in a page frame of 390/768/1280 px, no screenshots needed
  for the verdict, about 25 browser calls (estimate, not counted), not
  timed; a real window can't go below about 500 px. Report it to Basheer;
  don't edit `cabio-e2e-testing` until he decides.
- After `/build` merges (it asks him first): Marketing User Access E2E
  (`docs/Marketing-User-Access-Manual-E2E-Test-Plan.md`; UAT half of step 0
  needs his yes; fill its "not allowed" wording then), then Hand Over Work
  E2E (swap its quoted labels for the code's text; re-run its Dev check).
- Notification prompt "10 next actions due" is open in Haroon's session on
  the test tab; left alone.
- Google Meet agent question: feasibility answered; what he wants it to do in
  a meeting is unanswered; offered a Backlog entry.
- `b`/`bt`/`pc` no longer set `MSYS_NO_PATHCONV` (27 Nov); a session started
  before that still needs `env -u MSYS_NO_PATHCONV git commit`.
- Leave `scripts/uat_case_study_scan.py`, the Trim-CLAUDE-md plan (Plan &
  Chore's) and the Plan & Chore note alone.

**Other open:** (a) plan D11 wording (Plan & Chore's batch); (b) fix E2E plan
wording at 9b and step 21 (Annual Target plan).

## Parked
- Annual Target E2E section L (11 steps, three widths): re-read against the
  new screens; Tabs plan covers its L1–L3 (D11). Detail: Progress-Archive
  28–30 Oct. Dev test data left as found (Maquet ₹100 L; Medion ₹100 L).
- Other deferred items live in the Backlog.
