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
  `docs/Brand-Targets-Per-Person-Manual-E2E-Test-Plan.md` (21 steps, 0 run).
  Both are Plan & Chore 2's files, uncommitted; I edited the bell and Remove
  lines, and section 6's total-only line (below). Building on `main`, no worktree.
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
- Target Plan Fixes E2E: 43 of 44 (only J left). Code `c055236`, docs `b9f49c8`
  and `fcadac9`, all pushed; `main` = `origin/main` at `fcadac9` (16 Dec).
  Dev database at 0072 (checked 16 Dec); Stage 1 needs 0073.
- **Not mine to build now:** Stage 2 ("left for you" line, D25) and Stage 3.
  D18–D23 are Basheer's to decide. Videos 14/14b wait for the last stage.
- **Step 2 (server) committed `b3eafc3` 16 Dec, NOT pushed (partial; 9 files
  incl. regenerated api.ts; frontend tsc not yet run, expected to fail until
  steps 3-4)** (352 planning/notification/
  persistence tests pass, ruff clean, new queries compile offline; nothing run
  against Dev). Files: planning `models/schemas/repository/service/router`,
  notification `service/repository`, `tests/domains/planning/test_annual_targets.py`.
  Save takes `brand_amounts`; total = sum; all-zero refused (my addition, text:
  "Enter an amount for at least one brand. To clear the target, use Remove.");
  ₹0 rows not stored; unchanged re-save = no bell, no set_by change; bell types
  `PERSON_TARGET_SET/CHANGED/REMOVED`, entity `person_quarter_target`. Brand
  Target Tracking brands count only above ₹0. The api.ts guard forces api.ts
  into this commit, so the frontend won't compile until steps 3-4 (partial).
- **Steps 2 and 3 pushed 16 Dec (`b3eafc3`, `47f2e49`; `main` = `origin/main`).**
  **Step 3 (Team Targets screen) committed `47f2e49`:** `TeamTargetsPanel.tsx`
  + `types/targetPlanning.ts` (per-brand boxes, worked-out total, D26 messages,
  D8 brand lines, D31 Remove question, "Not split by brand", Annual caption).
  tsc, eslint, npm test (79) pass. Not seen in a browser yet.
- **Step 4 (My Targets) built 16 Dec, NOT committed:** `MyTargetsCard.tsx` only
  (brand line under the total, quarter and annual; GM/Admin from the SBU's
  brands; "Not split by brand"). tsc, eslint, npm test (79) pass. No browser look yet.
- **Next:** Basheer's yes to commit step 4, then step 5 (bell wording and click).
  Daily retro at wind-up.
  This note's edit is uncommitted (goes in the next docs batch).
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
  My test tab is signed in as Arun Adarsh.
