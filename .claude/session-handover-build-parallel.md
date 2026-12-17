# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — Stage 3 merged; nothing to build
- Brand Targets per Person, Stage 3: on `main` (`0b5da3f`) and pushed, 17
  Dec, on Basheer's go. No migration. Records: the docs commit after it.
- Its E2E (P6, P7, steps 33–40) is Build & Test's, not started. Build & Test
  has not been told of the merge.
- UAT cutoff moved (Progress-Archive 16 Dec, Plan & Chore): 18 Dec or 20
  Dec, by the Kozhikode meeting date; the plan doesn't say this yet.
- Target Plan Fixes: merged 15 Dec, now Build & Test's.
- Open, not asked for: the "nothing passed on yet" line on Team Targets
  doesn't say "include it in your target plan".
- Year view `own_won_lakhs` has no backend test.
- UAT User Manual is updated at the UAT move, not now.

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
  `npm test`. `npm test` needed `npm ci --legacy-peer-deps` there (done).

## Carried over
- Still open from 1 Nov: check the "Me (default)" wording in Frontend
  standards and Process-Improvements (Backlog block "Found in MUI round 1
  steps 5–7").
