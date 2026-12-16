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

## NOW — Brand Targets per Person: Stage 1 done and pushed (16 Dec)
- Stage 1 E2E passed (22 of 22); pushed up to `4ec59aa`. 0073 on Dev; it goes
  to UAT with the 19 Dec full move.
- NEXT: Basheer's yes to the after-push docs commit (plan, test plan, Backlog,
  Progress-Archive, this note). Then ask who builds Stage 2 (approved; aim:
  E2E passed by 18 Dec), and check in before starting it.
- **Target Plan Fixes J is NOT to be run until Stage 2 is done** (Basheer, 16
  Dec): Stage 2's E2E needs the Dev plans (Critical Care Jan–Mar 2027). Target
  Plan Fixes E2E: 43 of 44.
- D18–D23 are Basheer's to decide. Videos 14/14b wait for the last stage.
- Daily retro at wind-up.
- Chrome: Basheer keeps Haroon in the normal window, others in a private one.
