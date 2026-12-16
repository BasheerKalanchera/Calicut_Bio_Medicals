# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — Brand Targets per Person, Stage 2: built; merge to `main` and apply 0074 on Basheer's go
- Step 7 (documents) is in the docs commit that carries this note.
- Then: ask for the go to merge (order in the `/build` skill), apply 0074 on
  Dev, `cabio-post-commit`, and tell Build & Test its E2E is P3–P5, steps 20–32.
- Due 17 Dec; its E2E must pass by the evening of 18 Dec (message from Plan &
  Chore 2, 16 Dec). Stage 2 only; Basheer decides Stage 3 separately.
- Steps approved 16 Dec: (1) 0074 + model, **done** `8b51713`, pushed
  (branch); 0074 not on Dev; (2) server + `api.ts`, **done** `33968df`,
  pushed (branch); (3) plan form for a rep and the General Manager, **done**
  `b3ab0b3`, pushed (branch); (4) manager's two splits, **done** `bf92693`,
  pushed (branch); (5) approver's view + Team Plans brand lines, **done**
  `c9663c9`, pushed (branch); (6) checks + high `/code-review` + fixes,
  **done** `9f3952c`, pushed (branch), frontend tests 108 passed, pytest 2020
  passed, 10 skipped; (7) documents. `main` merged in: `5ed8abd`, pushed,
  pytest 2021 passed, 10 skipped.
- Step 5 choices told to Basheer (commit approved, not discussed): brand lines
  show two decimals (the total line above shows one); quarter view only.
- The form's rules are in `sales-os-app/src/utils/brandPlan.ts`.
- Step 4 choices told to Basheer (commit approved, not discussed): "My Team"
  rows show no target; "Whole plan by brand" says "₹X below target" in
  warning colour; Save/Submit before targets load is refused with a message.
- Step 3 choices told to Basheer (commit approved, not discussed): Admin gets
  nothing filled in; GM gets no row for a brand with nothing left; a removed
  targeted brand is warned about below the list.
- Stage 1's E2E passed (16 Dec). Don't merge to `main` or apply 0074 until
  Basheer says go. Don't remove plans on Dev (test plan P4 needs his yes).
- At the merge: the main folder has an older unsaved copy of this note;
  discard it there before merging.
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
