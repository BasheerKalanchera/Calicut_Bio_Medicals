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

## NEXT — docs batch for 3 Dec, then Hand Over Work E2E (when built)
- **Marketing User Access E2E done 3 Dec: 25 of 25 Pass** (A as Basheer K, B as
  Marketing Test User, C as Haroon Sidheeq), on Dev after the merge to `main`
  (`e1d49d7`). Results in `docs/Marketing-User-Access-Manual-E2E-Test-Plan.md`;
  findings and the D9 decision (hospital and user lists readable in full:
  accepted, narrowing in the Backlog): Progress-Archive 3 Dec "Marketing User
  Access E2E: 25 of 25 Pass (Build & Test)". Left on Dev: lead #EA68C0 (now
  Discarded) and its comment.
- **Docs batch: shown to Basheer for approval 3 Dec; check `git status`.** If
  these are still modified it is not committed: the E2E plan, the Marketing
  plan (Status, D9), `Business-Rules.md` and the Matrix (BR-ORG-05), `Backlog.md`
  (narrow-the-lists entry; Marketing entry wording), the Activity Type E2E
  plan (D17 line), the Reference Data plan (needs-a-next-action refusal),
  Progress-Archive 3 Dec (my entry only), `Session-Retro-Build-and-Test.md`
  (3 Dec, 9 corrections), this note. Leave out Plan & Chore's: its handover
  note, `.claude/skills/progress-update/SKILL.md`, `.scratch/c_drive_advisor.py`,
  and the archive's UAT backup, /progress-update and Hand Over Work entries
  (stage the archive with `.claude/tools/stage_docs.py build`). Trailer:
  Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>.
- **Next E2E: Hand Over Work** once Build has built it (plan
  `docs/Hand-Over-Work-Implementation-Plan.md`, E2E plan
  `docs/Hand-Over-Work-E2E-Test-Plan.md`): swap its quoted labels for the
  code's text; re-run its Dev check (Fazal → Test - Sales Manager). Run
  by me in the test tab with Basheer signing in; ask before each save.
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
