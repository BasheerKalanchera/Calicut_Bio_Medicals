# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT (15 Dec, first thing) — merge to `main`
- Basheer (13 Dec): Build & Test is running the Date Format Sweep E2E; he
  will say when to merge. No code left to fix. Merge per the `build` skill.
- 14 Dec: `main` up to `c7a43aa` brought in (`13d9f4a`, pushed); the date
  fix's two target screens merged clean; tsc clean, lint 0 errors, `npm test`
  70. Server tests not re-run (no server code came in). Bring `main` in again
  if it has moved.
- 14 Dec: BT's two points and the steps 1–3 review fixed and pushed
  (`b40767c`; tsc clean, lint 0 errors, `npm test` 70; not tried on screen,
  `b40767c` itself not reviewed: Build & Test reviews it after the merge,
  before the E2E, Basheer 14 Dec; noted on the plan's "Reviewed up to" line).
- 14 Dec wound up: docs batch `75069bb` committed and pushed (retro,
  archive, plan, Backlog). Basheer: merge first thing on 15 Dec.
- Open, not asked for: the "nothing passed on yet" line on Team Targets
  doesn't say "include it in your target plan".

## Where the build stands
- Plan `docs/Target-Plan-Fixes-Implementation-Plan.md` (Approved 12 Dec):
  steps 1–5 built (`af2af2b`, `5e24b0c`, `e5c4fef`); review fixes and B (D13)
  in `c031968`; Team Targets wording `473bc89`. All pushed, `main` merged in up to `730dd22`.
- At `c031968`: server tests 1986 passed, 10 skipped; ruff, tsc clean; lint
  0 errors; `npm test` 67. Not tried on screen.
- `npm test` needed `npm ci --legacy-peer-deps` in the worktree (done).
- Migration 0072 written, NOT applied to Dev. After the merge Basheer runs
  `alembic upgrade head` FIRST, then regenerate `docs/Physical-Schema.sql`
  (needs Docker). Merge prep: rebuild `api.ts`, don't merge it.
- Year view `own_won_lakhs` has no backend test.
- UAT User Manual is updated at the UAT move, not now.
- Mailbox `to-build.md`: both 12 Dec messages done and filed. **Don't mention
  them to Basheer again** (13 Dec). The hook repeats them until the file is
  emptied; a worktree session can't, so empty it at the merge if Plan & Chore
  hasn't.

## Waiting / not to start
- **Demo Qualification (N1–N16) not built.** Plan & Chore replanned it 5
  Dec (569d110, N17–N22; I haven't read it). Don't start without Basheer.
- **Not sent:** the Payment Terms message to Build & Test (Basheer yes, 30
  Nov): Payment Terms is Build & Test's once Basheer says the leadership
  review is done (Activity Type table and Marketing done now); re-check its
  12 Nov code references. Basheer said no to stepping out of the worktree to
  send it (30 Nov); don't ask again.

## Working notes
- The worktree `.claude/worktrees/build` (branch `worktree-build`) is kept;
  at the next `/build`, merge `main` into the branch first.
- Tests: main's interpreter from the worktree `backend/`; frontend, from
  `sales-os-app/` (in brackets): `npx tsc --noEmit -p .`, `npm run lint`,
  `npm test`.

## Carried over
- Still open from 1 Nov: check the "Me (default)" wording in Frontend
  standards and Process-Improvements (Backlog block "Found in MUI round 1
  steps 5–7").
