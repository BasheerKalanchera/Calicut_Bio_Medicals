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
- Server-check method: token read in-page from localStorage, never printed; a
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page.

## NOW — Date Format Sweep (`docs/Date-Format-Sweep-Implementation-Plan.md`)
- **Steps 1–3 committed and pushed 12 Dec: `1c8c794`** (part-way checkpoint,
  37 files).
- **Reviewed up to `d08e39b`** (plan has no progress table, so noted here).
- **After the whole sweep:** Target Plan Fixes E2E (Plan & Chore 2, 12 Dec;
  detail in Progress-Archive 12 Dec).
- Decisions D1–D11 (D9: `_date`/`_at` lint rule + E2E visual date check;
  D10 no leading zero, box format `D MMM YYYY` / `D MMM YYYY hh:mm A`; D11 9th
  raw date, On Hold card `OpportunityDetailScreen.tsx:243`). E2E plan:
  `docs/Date-Format-Sweep-Manual-E2E-Test-Plan.md` (Plan & Chore 1's, don't commit).
- **Steps 1–4 and the first review's fixes are pushed** (`1c8c794`, `d08e39b`);
  post-commit checklist waits for the finished sweep. Step 5's browser check is
  folded into the manual E2E (Basheer, 12 Dec).
- Beyond the plan: Daily Activity Report box has no Clear (date is required).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).
- **Pre-E2E review done** (`146a091..d08e39b`). Checked: Audit Log change cards
  still show stored dates raw (`formatValue`, fix); "or clear it" wrong for a
  required date (`FormModal`, fix); old comment in `test/runner.test.tsx` (fix);
  date box vanishing when a part is deleted (narrow, nothing stored lost: offered
  to leave); year jumping to 1900s did not reproduce (2 throwaway tries).
  **Three fixes built (Basheer: "Make these 3 changes"), not committed:**
  tests 67/67, tsc clean, build ok. E2E steps added (11, 14, 19; Basheer
  "Yes").
- **Next (13 Dec): manual E2E, step 1 as Vivek** (2 of 29: P1, P2 Pass; P3
  with step 1). Fixes committed and pushed `804bf07`; 12 Dec retro written.
  The first try (`b31f125`) also took 9 docs Plan & Chore 2 had staged; with
  Basheer's yes, force-pushed as `804bf07` (fix) + `87c8008` (those docs).
- **Build's Target Plan Fixes is not merged:** I advised merging after this
  E2E, and that Basheer tell B to hold (not confirmed). Check `main` for the
  merge before step 1; if merged, `alembic upgrade head` must have run.

## Uncommitted docs (end-of-day docs batch, Basheer's approval first)
- Mine: e2e-testing skill bullet, Process-Rules-History entry, Backlog guidance
  entry, archive lines, this note.
- Not mine: the Plan & Chore and parallel-build notes, the Date Format and
  Target Plan Fixes plan and E2E files, `.scratch/*`.
