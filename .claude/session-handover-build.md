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

## NOW — Brand year-start question built and pushed (18 Dec)
- Plan & Chore's small fix (D88) shipped: `3acc2e0`, then wording and red
  month `2929ed9`, both pushed. Brand Target Tracking "Set target" pop-up
  asks before a brand's first Save; title "Set/Revise target · brand · year
  starting <year>"; User Manual step 2 line added. Checked on Dev (Go back
  saved nothing; question's Save not pressed). `/code-review` medium on
  `3acc2e0`: 3 nits, none fixed. tsc, lint (0 errors), 118 tests pass.
- For Plan & Chore's docs batch: D88 "built" line (`3acc2e0`, `2929ed9`).
  The manual's year-start line is already in the pushed commits.
- Wound up 18 Dec (second session); retro addendum written (5 corrections
  for the day). Nothing left to build or test here.
- Next: UAT move Sun 20 Dec, on Basheer's go. No UAT connection without it.

## Done — My Work redesign E2E: all 41 steps passed (18 Dec)
- Built and merged by `/build` (`640ab2e`). Test plan:
  `docs/My-Work-Redesign-Manual-E2E-Test-Plan.md`; plan:
  `docs/My-Work-Redesign-Implementation-Plan.md`.
- All 41 steps passed on Dev, 18 Dec (D16 met); result in Progress-Archive
  2026-12. UAT move stays Sun 20 Dec, on Basheer's go.
- Committed and pushed `a2d1dd6` (18 Dec). Plan status line and Traceability
  row marked passed by Plan & Chore 1 (its docs batch, not yet committed).
- Wound up 18 Dec; retro written (3 corrections). Nothing left to test here.
- Next: UAT move Sun 20 Dec, on Basheer's go. Basheer's Chrome tab group for
  Claude is closed.

## Done — Brand Targets per Person: all three stages passed E2E (17 Dec)
- Stage 3's D40 fix pushed (`79f4ee9`). Stage 3 paperwork (plan, test plan,
  Archive, this note) committed and pushed (`62fbbde`, 17 Dec).
- Wound up 17 Dec; retro written. Nothing left to build or test here.
- Wind-up note and retro committed and pushed (`62e3f43`, 17 Dec).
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
