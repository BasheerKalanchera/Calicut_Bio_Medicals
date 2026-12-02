# Handover — Build session (parallel, `/build`)
_Only the task actively in progress and its immediate next step. Limit 75
lines (the startup hook warns above that). Finished threads and waiting
items go to Progress-Archive; unstarted work goes to Backlog. Plan & Chore
and Build & Test keep their own notes (`.claude/session-handover-plan.md`,
`.claude/session-handover-build.md`). Only the Build session edits this
note. While a `/build` worktree exists, the live copy is the one in it, on
the build branch, and reaches `main` at the merge (Basheer, 2026-10-17)._

## NEXT — Marketing User Access, then Hand-Over Work (Plan & Chore 2 Dec 16:29; Basheer 2 Dec: start with Marketing)
- Build in this order, check in before each step, **merge both to `main`
  together** at the end. Before merging ask Basheer: Build & Test's Activity
  Type table E2E is running on Dev; the merge must land between its runs.
  The E2E plans are Build & Test's after the merge; write nothing in them.
- **1. `docs/Marketing-User-Access-Implementation-Plan.md`** (Approved 30
  Nov, D1–D8). **Now (2 Dec):** `main` brought in (`5dc1389`), pushed.
  Step 0 done: Dev none; UAT one record (Oximag referral by a Marketing
  User), Basheer: leave it (option A). **Step 1 done: `f6cd622`, pushed**
  (server refuses a Marketing User as owner, split partner, next-action
  person, referring colleague, project owner; only a changed value is
  refused; 1885 passed, 10 skipped). **Step 2 done: `89f3a44`, pushed**
  (server "Marketing data only" check on each router group in `main.py`;
  open to a Marketing User: health, auth, marketing-leads, notifications,
  and GET accounts/products/users/master-data sbus + lead-sources; product
  detail page now refused; 1922 passed, 10 skipped). **Step 3 done:
  `4109f11`, pushed** (9 rep pickers use `listRepUsers`, keys
  `["users","reps",...]`; sign-in Activity Type load skipped for a Marketing
  User via `useActivityTypes(false, enabled)`; tsc clean, lint 0 errors).
  Known, told to Basheer: a Marketing User's always-mounted hidden screens
  still fire background calls the server now refuses (silent, no sign-out);
  not fixed, goes in the Backlog entry unless Basheer wants it fixed.
  **Step 4 review done** (`/code-review high 5dc1389..HEAD`: no bugs; 6
  nits; one fixed: **`f9b7329`, pushed**, Edit Opportunity keeps showing a
  saved Marketing User owner/referrer; the other five not needed or Backlog
  notes: three-copy role lookup helper, hidden-route guard, approver test).
  1922 passed, 10 skipped; ruff, tsc, lint clean. **Wind-up 2 Dec:** archive
  entry and 2 Dec retro written (uncommitted); Business-Rules rule, plan
  Status/"Built:" lines and Backlog entry shown to Basheer, waiting for his
  yes; then the one docs commit (shown first), then ask about the merge.
- **2. `docs/Hand-Over-Work-Implementation-Plan.md`** (Approved 2 Dec,
  D1–D13). Built on 1: its new endpoint must be in 1's shared router check
  and `/users` scope. Confirm at build that no migration is needed
  (`notification.type` has no allowed-values check). No UAT (D13). **The
  plan and its E2E plan were untracked in the main folder on 2 Dec, so they
  are not in this worktree:** Plan & Chore must commit them, then
  `git merge main` here.
- Demo Qualification (plan N1–N16) is parked, untouched: step 1 stopped at
  four plan gaps; gap 1 (A: one "on from" date; B: on/off + date + switch-on
  day) unanswered; gaps 2–4 not yet discussed (archive 1 Dec). Basheer has
  not said when it resumes.
- Plan & Chore's 2 Dec 08:06 message (stale "Haroon's pricing sheet" line):
  that line was only in the main folder's old copy of this note, not in this
  live copy; nothing to fix here. The mailbox file is in the main folder and
  the worktree refuses writes there, so Basheer empties it.
- **Not sent:** the Payment Terms message to Build & Test (Basheer yes, 30
  Nov). The worktree refuses the mailbox write. Text: Payment Terms is
  Build & Test's, after the Activity Type table, once Basheer says the
  leadership review is done (Marketing User Access moved to this session on
  2 Dec); re-check its 12 Nov code references. Basheer said no to stepping
  out of the worktree to send it (30 Nov); don't ask again.
- **Last migration number chosen by this session: 0069.** `main` has 0070
  (Build & Test, activity type table); re-check the next free number.
- Tests: main's interpreter from the worktree `backend/`; frontend
  `npx --prefix sales-os-app tsc --noEmit -p sales-os-app` and
  `npm --prefix sales-os-app run lint`.

## Carried over
- Still open from 1 Nov: check the "Me (default)" wording in Frontend
  standards and Process-Improvements (Backlog block "Found in MUI round 1
  steps 5–7").
