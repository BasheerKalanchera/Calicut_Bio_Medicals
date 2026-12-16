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
- Target Plan Fixes E2E: 43 of 44 (only J left). Dev database at 0072 (16 Dec);
  Stage 1 needs 0073.
- **Not mine to build now:** Stage 2 ("left for you" line, D25) and Stage 3.
  D18–D23 are Basheer's to decide. Videos 14/14b wait for the last stage.
- **Steps 2-4 committed and pushed 16 Dec** (`b3eafc3` server, `47f2e49` Team
  Targets, `1350092` My Targets; `main` = `origin/main`). All partial; tsc,
  eslint, npm test (79) pass; nothing seen in a browser; 0073 not on Dev.
  Server: save takes `brand_amounts`, total = sum, all-zero refused, ₹0 rows not
  stored, unchanged re-save = no bell; bell types `PERSON_TARGET_SET/CHANGED/
  REMOVED`, entity `person_quarter_target`; Brand Target Tracking brands count
  only above ₹0. Screens: `TeamTargetsPanel.tsx`, `MyTargetsCard.tsx`.
- **Step 5 (bell) committed `cb3775c` and pushed 16 Dec:** `notificationDescribe.ts`
  (wording), `NotificationBell.tsx` (click, marks read), `TargetPlanningScreen.tsx`
  (opens My Targets on a new focus kind "target"), `DemoApp.tsx`,
  `types/targetPlanning.ts` (`TargetPlanFocus`). tsc, eslint, npm test (79) pass.
- **Step 6 (checks + review) done 16 Dec:** pytest 2012 passed, ruff, tsc,
  eslint, npm test (79) pass; high `/code-review` gave 7 nits, 2 fixed (₹0 brand
  ignored; GM card keeps SBU total) plus the "isn't split by brand yet" note
  on Change; the rest left as agreed. Committed `fa27125`, pushed.
- **Step 7 done 16 Dec:** 0073 applied to Dev, `alembic current` = `0073
  (head)`; `docs/Physical-Schema.sql` regenerated. The regen script now starts
  Docker Desktop if needed (that start path not yet seen running).
- **Next:** check in for the manual E2E (21 steps, load `cabio-e2e-testing`).
  Daily retro at wind-up.
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
