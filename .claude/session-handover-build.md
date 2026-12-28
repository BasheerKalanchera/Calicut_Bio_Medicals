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
- UAT code is at `cc15fab` (pushed 27 Dec), database 0077, since the 27 Dec move
  (Progress-Archive 2026-12, 27 Dec). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").
- Server-check method: token read in-page from localStorage, never printed; a
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page
  (Chrome won't go below 500 px wide, so the frame is how 390 px is measured).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — Help Pages (`docs/In-App-Help-Editor-Implementation-Plan.md`), step 1 (28 Dec)
- Step 1 applied to Dev (`alembic current` = 0078, 19 rows, rights only for
  `cabio_app`, schema regenerated). 2096 tests pass, 10 skipped, ruff clean.
  Committed and pushed: `9272503` (partial checkpoint).
- Step 2 (screens) built 28 Dec, committed and pushed `2e46fcd` (partial
  checkpoint): tsc clean, 130 tests pass, lint 0 errors. Not yet seen in a
  browser.
- Step 3 started: `/code-review` high on `9272503`+`2e46fcd` done; its five
  code findings and three follow-ups fixed (135 frontend, 2097 backend tests
  pass). `fix:` commit awaiting Basheer's yes. Note to Plan & Chore (docs
  still naming `helpContent.tsx`) shown with it.
- Next: restart Dev backend, then test plan sections A-E.
- Plan & Chore's uncommitted docs are not to be staged. Only steps 1-3, then
  Basheer's trial; no step 5; nothing to UAT.

## UAT move done 27 Dec (plan steps 1-7 and 9); iPhone check open
Plan: `docs/UAT-Promotion-2026-12-27-Plan.md`. Next: (1) a team member with an
iPhone plays a training video (step 8 / test step 15: full screen, else drop
`playsInline` there; a stalled connection spins, left as is). Basheer sent
the team WhatsApp message 27 Dec (archived); waiting for a reply.
(2) Records written, `038733c`, pushed. Next week: User
Manual "Training Videos" section. Before UAT is ever restored: re-run video
rule (Backlog).
**"Plan your quarter for Managers" video** (`cc15fab`): on UAT and checked by
Basheer 27 Dec; records committed and pushed (`5416e67`). Nothing more to do
on the video; only the iPhone check above is open. Wound up 27 Dec: retro and
this note pushed (`997b082`).

## Done — Brand year-start question built and pushed (18 Dec)
- Plan & Chore's small fix (D88) shipped: `3acc2e0`, then wording and red
  month `2929ed9`, both pushed. Brand Target Tracking "Set target" pop-up
  asks before a brand's first Save; title "Set/Revise target · brand · year
  starting <year>"; User Manual step 2 line added. Checked on Dev (Go back
  saved nothing; question's Save not pressed). `/code-review` medium on
  `3acc2e0`: 3 nits, none fixed. tsc, lint (0 errors), 118 tests pass.
- For Plan & Chore's docs batch: D88 "built" line (`3acc2e0`, `2929ed9`).
  The manual's year-start line is already in the pushed commits.
- Wound up 18 Dec (second session); retro addendum written (5 corrections
  for the day), committed and pushed (`bec482a`). Nothing left to build or
  test here.
- UAT move done 20 Dec. No UAT connection without Basheer's yes.

