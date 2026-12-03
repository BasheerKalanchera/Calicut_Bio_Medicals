# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — Hand-Over Work: User Manual and help text, then the merge question
- **Hand Over Work (`docs/Hand-Over-Work-Implementation-Plan.md`, D1–D16)
  is built and reviewed.** Step 1 (server) `a9ee5ea`, step 2 (screens)
  `588d30d`, review fix D `78e911f`, all pushed 3 Dec; backend 1965 passed,
  10 skipped, ruff, tsc, lint clean; not run in a browser. Review (7
  findings): A and C dropped, D fixed, B, F, G left alone (their wording
  is not written down anywhere; ask Basheer if he wants them in the
  Backlog), E is the schema apply after the merge.
- **Docs batch written 3 Dec in the worktree, awaiting Basheer's yes to
  commit:** plan Status and "Built:" lines, BR-ORG-04 and BR-ORG-05
  headings, matrix rows, Marketing plan Status and Backlog entry, direct-
  reports Backlog entry (decided: out of this build), Hand-Over E2E plan
  steps 9, 12 and new 18 (steps now 22), archive entry 3 Dec, this note.
- **Then:** User Manual and in-app help for the User Directory section,
  then ask Basheer about merge timing. Merge waits for Build & Test's
  Marketing User Access E2E on Dev.
- **At the merge:** bring `main` into the branch, rebuild `api.ts`
  (don't merge it), apply migration 0071 to Dev (untested against a DB so
  far), regenerate `Physical-Schema.sql`, record "applied to Dev,
  `alembic current` = …" in the commit or handover. Re-check the next free
  migration number (`main` had 0070 at 3 Dec).
- Marketing User Access is on `main` (`e1d49d7`); its E2E is Build &
  Test's. Not yet told Build & Test: Basheer tells it, or ask me to draft.
- Built choices worth knowing: open project = not AWARDED/LOST/CLOSED
  (BR-PROJ-01); a person's open next actions on others' open Opportunities
  and projects move too (D3, 3 Dec); the new endpoints are in the shared
  router check (`backend/app/api/dependencies.py`, `main.py`). No UAT (D13).
- Demo Qualification (plan N1–N16) is parked, untouched: step 1 stopped at
  four plan gaps; gap 1 (A: one "on from" date; B: on/off + date + switch-on
  day) unanswered; gaps 2–4 not yet discussed (archive 1 Dec). Basheer has
  not said when it resumes.
- **Not sent:** the Payment Terms message to Build & Test (Basheer yes, 30
  Nov). The worktree refuses the mailbox write. Text: Payment Terms is
  Build & Test's, once Basheer says the leadership review is done (Activity
  Type table and Marketing both done now); re-check its 12 Nov code
  references. Basheer said no to stepping out of the worktree to send it
  (30 Nov); don't ask again.
- **Last migration number chosen by this session: 0071** (`work_handover`).
- Tests: main's interpreter from the worktree `backend/`; frontend
  `npx --prefix sales-os-app tsc --noEmit -p sales-os-app` and
  `npm --prefix sales-os-app run lint`.

## Carried over
- Still open from 1 Nov: check the "Me (default)" wording in Frontend
  standards and Process-Improvements (Backlog block "Found in MUI round 1
  steps 5–7").
