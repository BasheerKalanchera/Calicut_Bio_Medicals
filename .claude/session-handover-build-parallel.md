# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — Demo Qualification, from 1 Dec (Basheer, 30 Nov)
- Plan `docs/Demo-Qualification-Implementation-Plan.md` (Approved 30 Nov,
  N1–N16); E2E plan `docs/Demo-Qualification-Manual-E2E-Test-Plan.md`.
  Checklist questions are placeholders until the final list (plan N1 lets
  them be typed in on screen).
- **Start:** bring `main` in; re-check the plan's code references (Build &
  Test is changing the same files); check in before step 1 (database).
- Nothing built yet. Branch at `caa5f7e` on 30 Nov, 20:37.
- Plan & Chore's note of 30 Nov mentions a message to Build, not received
  at wind-up; check the mailbox.
- **Last migration number chosen by this session: 0069.** 0070 is Build &
  Test's (`b40f01a`); re-check the next free number at step 1.
- Not ours: Activity Type table, Marketing User Access, then Payment Terms
  (all Build & Test; Payment Terms only after Basheer's leadership review —
  don't keep asking him about it).
- Tests: main's interpreter from the worktree `backend/`; frontend
  `npx --prefix sales-os-app tsc --noEmit -p sales-os-app` and
  `npm --prefix sales-os-app run lint`.

## Carried over
- Still open from 1 Nov: check the "Me (default)" wording in Frontend
  standards and Process-Improvements (Backlog block "Found in MUI round 1
  steps 5–7").
