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

## NOW — Brand Targets per Person: all three stages passed E2E (17 Dec)
- Stage 3's D40 fix pushed (`79f4ee9`). Stage 3 paperwork (plan, test plan,
  Archive, this note) edited; docs commit proposed, waiting for Basheer's yes.
- Next: nothing left to build or test here; J (below) may now be offered.
- UAT: with the 19 Dec full move (0073, 0074 on Dev). Then UAT-User-Manual
  "Make your quarterly plan" step 3, "Customers" → "Split by Customers".
- Asked Basheer to glance at the pop-up on a real phone (not a condition).
- Dev DB session pool hit its 15-connection limit (16 Dec); watch for errors.
- No UAT connection without Basheer's yes.
- **Clean-up now due** (Brand Targets per Person D6): one clean-up of the
  Jan–Mar 2027 test targets and plans on Dev, then videos 14 and 14b. It
  stands in for Target Plan Fixes J (E2E 43 of 44). Removes data: Basheer's
  yes first.
- D18–D23 are Basheer's to decide.
- Chrome: Claude's tab group closed (17 Dec).
