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

## NOW — Brand Targets per Person: Stage 2 done and pushed (`e468501`, 17 Dec)
- NEXT: Basheer's go to the Build session to merge Stage 3 (built on
  `worktree-build`, its note says so). Then Build & Test runs P6, P7 and
  steps 33–40; check in before starting.
- Asked, waiting: Basheer's yes to the Stage 2 paperwork commit (Status line
  in the plan, `e468501` on the test plan's Stage 2 "Built" line, Archive,
  this note).
- UAT: with the 19 Dec full move (0073, 0074 on Dev). Then UAT-User-Manual
  "Make your quarterly plan" step 3, "Customers" → "Split by Customers".
- Asked Basheer to glance at the pop-up on a real phone (not a condition).
- Dev DB session pool hit its 15-connection limit (16 Dec); watch for errors.
- No UAT connection without Basheer's yes.
- **Target Plan Fixes J**: don't offer until Stage 3's E2E is done (Brand
  Targets per Person D6: one clean-up after the last stage; Stage 3 uses the
  plans). Target Plan Fixes E2E: 43 of 44.
- D18–D23 are Basheer's to decide. Videos 14/14b wait for the last stage.
- Chrome: Claude's tab is signed in as Vivek (16 Dec).
