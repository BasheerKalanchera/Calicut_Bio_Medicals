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
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page
  (Chrome won't go below 500 px wide, so the frame is how 390 px is measured).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — Brand Targets per Person, Stage 1: step 1 committed and pushed (16 Dec)
- **Approved by Basheer 16 Dec via Plan & Chore 2** (aim: E2E done today).
  Plan `docs/Brand-Targets-Per-Person-Implementation-Plan.md` (D1–D11, D26–D28,
  D31; Stage 1 in section 2; addendum in section 6). Test plan
  `docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md` (Stage 1 = sections
  A–G, 22 steps, 0 run). Plan & Chore 2 committed both in `3f23b9c` (all three
  stages approved): re-read them before the E2E. Building on `main`.
- **Build plan approved 16 Dec ("yes go ahead").** Step 1 committed `3c15371`
  and pushed (0073 table, `PersonQuarterTargetBrand`, counts in
  `test_persistence.py`; 0073 NOT applied to Dev; audit reader left alone).
  Steps (check in before each): (1) done; (2) server, below; (3) Team Targets
  screen; (4) My Targets screen; (5) bell wording/click + `api.ts`; (6) pytest,
  ruff, tsc, lint, npm test, high `/code-review`, test-plan labels vs built
  screens; (7) Basheer runs 0073 on Dev just before the merge (command in the
  `cabio-db-and-scripting` skill), then regenerate `docs/Physical-Schema.sql`,
  record "applied to Dev, `alembic current` = 0073". Each commit, the merge and
  the push need his own yes, shown first. Stage only my own files.
- **Decided 16 Dec (Basheer):** build on `main`, no worktree; no total-only
  save (section 6 rewritten); D31 Remove asks first; D28 removed-target bell
  "Haroon Sidheeq removed your target", no quarter, click opens current
  quarter (all in the plan and test plan).
- Bell fact: `notification` has no period or text column, so the quarter comes
  from a live look-up of the target (a removed target has none).
- **J is NOT to be run now (Basheer, 16 Dec):** Stage 2's E2E needs the Dev
  plans. Dev holds, Critical Care Jan–Mar 2027: Arun ₹60 L (plan Rejected
  ₹65 L), Nishad ₹40 L, Vivek ₹45 L, Haroon's G8 draft ₹10 L. Stage 1 uses them
  (older targets with no brand split). Don't offer J again until Stage 2 is done.
- Target Plan Fixes E2E: 43 of 44 (only J left).
- **Not mine to build now:** Stage 2 ("left for you" line, D25) and Stage 3.
  D18–D23 are Basheer's to decide. Videos 14/14b wait for the last stage.
- **All 7 build steps done, committed and pushed 16 Dec** (`b3eafc3` to
  `d095bd4`). 0073 applied to Dev, `alembic current` = `0073 (head)`, schema
  file regenerated. pytest 2012 passed.
- **Stage 1 E2E under way (16 Dec): steps 1, 2 passed (P2 too).** Step 3 Save
  gives "Internal Server Error": `PersonBrandAmountResponse`
  (`planning/schemas.py:549`) lacks `from_attributes`; nothing saved.
  **Fix made 16 Dec, uncommitted** (`schemas.py`, `test_annual_targets.py`):
  pytest 2013 passed, ruff clean, medium `/code-review` no findings, Dev
  backend reloaded. Basheer, 16 Dec: don't commit now, put it in the fix
  commit at the end of the E2E. Step 3 passed on rerun: steps 4–8, 17 passed:
  9 of 22 run and passed. Basheer at 17: the "why blocked" note
  moved above the list (all screens, approved; `TeamTargetsPanel.tsx`,
  uncommitted, fix batch); check it at step 16. At step 10 (passed) Basheer
  wanted ALL messages on the card above the list: done, uncommitted.
  **All 22 steps passed, 16 Dec.** Basheer: no change for Arun's 44.98; fix
  only if seen again (Backlog "Number boxes can change by accident").
  Basheer, 16 Dec: "commit + push". `fix:` server Save = `d064fd4`; `feat:`
  (D35, messages above list, docs) is the next commit. NEXT after the push:
  `cabio-post-commit`, then daily retro at wind-up.
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
