# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — My Work redesign: built and reviewed; merge on Basheer's go
- `02b2566`, `50242ba`, `0e1e258` pushed to `origin/worktree-build`; reviewed
  up to `0e1e258`. 2044 server tests passed, 10 skipped; 118 screen tests
  passed; type check clean; lint 0 errors. Not seen in a browser. No migration.
- Docs batch `a2bf6ad` pushed 17 Dec. Merge under way (Basheer's go, 17 Dec):
  `main` brought in as `eb79b7a`, pushed, all tests passed again; the two
  Backlog entries closed. Next: merge to `main`, push, `cabio-post-commit`.
- At the merge: bring `main` in (it has newer Backlog and Progress-Archive
  text: keep both sides), close the two My Work Backlog entries, re-run tests,
  push, merge to `main`, then `cabio-post-commit`. Build & Test runs the E2E.
- E2E all passed by Sat 19 Dec evening, or it misses the Sun 20 Dec UAT move
  (D16).
- "Behind plan" and BR-OP-20 wording for Business-Rules: Basheer's to decide.
- Don't merge without Basheer's go; no E2E, no UAT.
- Brand Targets per Person: done, nothing left here.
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
