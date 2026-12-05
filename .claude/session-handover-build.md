# Handover — Build & Test session
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
keeps its own note: `.claude/session-handover-plan.md`. Only the Build & Test
session edits this note._

## Reminders
- api.ts guard is on (`5ca17aa`): a backend fix commit must carry the
  matching api.ts (`sh .githooks/check-api-types.sh --write` stages it) —
  stage the backend files first, or it regenerates from HEAD and drops the
  new field (happened 5 Dec, caught before the commit).
- UAT code is at `0b36a75` since the 29 Nov move (`origin/uat`, checked 16:13;
  Basheer: move happened; database version not checked by this session). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").

## NEXT — Hand Over Work: docs batch, then wind-up (5 Dec)
- **Pushed 5 Dec, on main:** `c2bb9e6` (D18 wording + D19 rule) and
  `433fd1f` (D17 bell, red-box clear, Audit Log lines). Dev backend runs the
  D19 code (started 08:01). Pre-step review: pytest 1971, ruff, tsc, lint
  clean; 5 nits, none fixed (reasons in the archive, 5 Dec).
- **E2E:** 22 of 22 Pass; E1+E2 (D19 retest, 6 checks) Pass by Basheer 5 Dec;
  E3 optional. Scorecard `--check` OK. No Traceability row (plan says none).
- **Left on Dev:** Vivek holds 1 stray overdue next action (Aster DM, 09
  Sept); extra hand-over rows 03:38 pm (Fazal→Vivek), 04:13 pm (Vivek→Fazal).
- **Docs batch pushed 5 Dec: `9e23779`** (plans, BR-ORG-04 + its matrix row,
  archive 3–5 Dec, 4 Dec retro, Backlog entry for Plan & Chore to review the
  rule matrix). Hand Over Work is finished on my side.
- **Wind-up 5 Dec (16:36).** Nothing in progress; no code or test is
  half-done; Dev backend and frontend were running. The 5 Dec retro is
  written (4 corrections) in `docs/Session-Retro-Build-and-Test.md`; it and
  this note are uncommitted, waiting for his approval of a docs batch.
- **Next session:** nothing queued to build. Backlog "people
  changes SOP" can now be written — Plan & Chore's call. Staging tip:
  `stage_docs.py`'s `--backlog` took no file path; `git add` of a wholly-mine
  file worked.
- Browser tab 631303403 on localhost:5173/demo, signed in as Haroon.
- Not mine, still modified: the Plan & Chore and parallel-build notes,
  `.claude/due-today-skipped`, `docs/Process-Improvements.md`, `.scratch/*`
  (5 untracked), Plan & Chore's archive entries (never stage `plan`'s).
- Server checks method: token read in-page from localStorage (`sb-…-auth-token`),
  never printed; requests to `/api/v1/…` from the test tab; a page frame
  (iframe) of fixed width reaches 390 px; reload `/demo` to restore the page.
- **Width rule decided 3 Dec: stays as is** (who measures depends on usage
  tokens); `cabio-e2e-testing` not edited. The UAT backup skip question is
  closed: due-today chores are Plan & Chore's only since `4647a29` (P120),
  so this session never sees them.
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
