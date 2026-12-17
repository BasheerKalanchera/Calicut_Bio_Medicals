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

## NOW — standing by for the My Work redesign E2E (17 Dec)
- Basheer is giving the build to the Build (`/build`) session; this session
  builds none of it (nothing was started here). Plan:
  `docs/My-Work-Redesign-Implementation-Plan.md`; E2E test plan:
  `docs/My-Work-Redesign-Manual-E2E-Test-Plan.md` (`0c60827`).
- At wind-up `/build` had steps 1 and 2 on `worktree-build` (`02b2566`,
  `50242ba`), not on `main`.
- Next: run that E2E on Dev once `/build` has merged. All steps and the
  code review must pass by Sat 19 Dec evening, or its commits come off
  `main`. The full UAT move is now Sun 20 Dec, Basheer's go Sat evening
  (D16; Plan & Chore 1's message, pasted by Basheer 17 Dec).

## Done — Brand Targets per Person: all three stages passed E2E (17 Dec)
- Stage 3's D40 fix pushed (`79f4ee9`). Stage 3 paperwork (plan, test plan,
  Archive, this note) committed and pushed (`62fbbde`, 17 Dec).
- Wound up 17 Dec; retro written. Nothing left to build or test here.
- To commit at end of day (Basheer, 17 Dec): this note and
  `docs/Session-Retro-Build-and-Test.md`.
- UAT: with the 20 Dec full move (0073, 0074 on Dev). Then UAT-User-Manual
  "Make your quarterly plan" step 3, "Customers" → "Split by Customers".
- Asked Basheer to glance at the pop-up on a real phone (not a condition).
- Dev DB session pool hit its 15-connection limit (16 Dec); watch for errors.
- No UAT connection without Basheer's yes.
- Dev Jan–Mar 2027 clean-up done 17 Dec (Target Plan Fixes J; that E2E is
  now 44 of 44). Docs pushed (`9cf10b3`). Videos 14/14b can be recorded.
  Basheer relays that to Plan & Chore 2 (17 Dec); nothing for us to send.
- Brand Targets plan section 5: Brand-Level plan decision 3 and Annual plan
  D33 marked replaced 17 Dec, pushed (`9d76f98`).
- Chrome: Claude's tab group closed (17 Dec).
