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
- UAT code is at `676c2b0`, database 0074, since the 20 Dec move
  (Progress-Archive 2026-12, 20 Dec; `origin/uat` checked 26 Dec). UAT fixes
  ahead of a full promotion go by the hotfix-branch route
  (`docs/Deployment-Topology.md` "Fix to UAT ahead of a full promotion").
- Server-check method: token read in-page from localStorage, never printed; a
  390 px page frame (iframe) of `/demo`; reload `/demo` to restore the page
  (Chrome won't go below 500 px wide, so the frame is how 390 px is measured).
- `npm install` here needs `--legacy-peer-deps` (old TypeScript 5/6 conflict).

## NOW — UAT move, Sunday 27 Dec, app off 06:30-07:30 (wound up 26 Dec)
Plan: `docs/UAT-Promotion-2026-12-27-Plan.md` (reviewed and Approved; UAT
gets `e79968b`). Done 26 Dec: fresh-install check, trial run on the
06:23 backup, upload script for UAT (`f5c0702`), UAT dry run (six videos).
Left: Basheer sends the team the "off" message; then plan steps 1-9. Each UAT
step needs its own yes. Claude's step 2 reads `scripts/backup_uat.ps1` first.

After the move: records in plan section 5; iPhone step 15 before the team is
told (Play goes full screen, else drop `playsInline` there; a stalled
connection spins, left as is). Next week: User Manual "Training Videos"
section. Before UAT is ever restored: re-run video rule (Backlog).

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

