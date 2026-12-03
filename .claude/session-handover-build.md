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

## NEXT — Hand Over Work E2E, resume 4 Dec at S2 (wound up 3 Dec 18:55)
- Wind-up 3 Dec done: retro (11 corrections) and archive entry written;
  docs batch awaits Basheer's approval of the file list. Servers stay as is.
- **Marketing User Access E2E done 3 Dec: 25 of 25 Pass** (A as Basheer K, B as
  Marketing Test User, C as Haroon Sidheeq), on Dev after the merge to `main`
  (`e1d49d7`). Results in `docs/Marketing-User-Access-Manual-E2E-Test-Plan.md`;
  findings and the D9 decision (hospital and user lists readable in full:
  accepted, narrowing in the Backlog): Progress-Archive 3 Dec "Marketing User
  Access E2E: 25 of 25 Pass (Build & Test)". Left on Dev: lead #EA68C0 (now
  Discarded) and its comment.
- **Docs batch committed and pushed 3 Dec: `98797d4`** (E2E plan results, D9,
  BR-ORG-05 and Matrix, Backlog, the Activity Type and Reference Data plan
  lines, my archive entry, the 3 Dec retro, this note). Nothing of mine is
  owed. Still modified and not mine: `.claude/session-handover-plan.md`,
  `.claude/skills/progress-update/SKILL.md`, `.scratch/c_drive_advisor.py`,
  and Plan & Chore's 3 Dec archive entries (stage with
  `.claude/tools/stage_docs.py build`, never `plan`'s sections).
- **Hand Over Work E2E in progress (3 Dec, 22 steps; 0 run).** Pre-E2E
  review done, no defects. E2E plan reworded to the code's text, login =
  Haroon (GM); done: P1, P2, S1 Pass (Basheer renamed the receiver to
  "Test - Sales Rep", Sales Staff, Imaging, Mangalore, manager Fazal; plan
  renamed throughout and step 2 says 2 direct reports, both approved 3
  Dec). **Next:** S2 as Test - Sales Rep, S3 as Fazal (announce each
  save, wait for yes); then steps 1–22, Pass/Fail recorded at once,
  "Test run: N of 22".
  **Uncommitted, not staged:** D17/D18 fixes (`organization/service.py`,
  notification `repository/router/schemas`, 2 test files,
  `notificationDescribe.ts`, `api.ts`): ONE `fix:` commit at the end of the
  E2E (Basheer, 3 Dec), tests 1966 passed, tsc/ruff clean; re-run before
  committing. Docs (plan D17/D18, E2E plan) go in the docs batch.
- Server checks method: token read in-page from localStorage (`sb-…-auth-token`),
  never printed; requests to `/api/v1/…` from the test tab; a page frame
  (iframe) of fixed width reaches 390 px; reload `/demo` to restore the page.
- **Width rule decided 3 Dec: stays as is** (who measures depends on usage
  tokens); `cabio-e2e-testing` not edited. Whether to add "2026-12-03
  uat-backup" to `.claude/due-today-skipped`: still open (he said, 3 Dec,
  to ignore the UAT backup task in this session).
- Activity Type table is done (E2E 41 of 41, 2 Dec; docs batch `c943c84`).
- **Open questions for Basheer:** (1) process fix (dependency-based review
  trigger, "Reviewed up to" line, P120): waits for his go; show the plan
  first. (2) Google Meet agent: feasibility answered; what he wants it to do
  in a meeting is unanswered; offered a Backlog entry.
- Leave `scripts/uat_case_study_scan.py`, the Trim-CLAUDE-md plan (Plan &
  Chore's) and the Plan & Chore note alone.

**Other open:** (a) plan D11 wording (Plan & Chore's batch); (b) fix E2E plan
wording at 9b and step 21 (Annual Target plan).

## Parked
- Annual Target E2E section L (11 steps, three widths): re-read against the
  new screens; Tabs plan covers its L1–L3 (D11). Detail: Progress-Archive
  28–30 Oct. Dev test data left as found (Maquet ₹100 L; Medion ₹100 L).
