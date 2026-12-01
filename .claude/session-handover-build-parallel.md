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
- **Now (1 Dec):** `main` brought in (`669d341`, to `fc1e7f2`). Step 1
  (database) changes shown; Basheer is **discussing four plan gaps one by
  one before approving** step 1. None is in the plan yet.
  - Gap 1 explained, **waiting for the answer**: A (recommended) one "on
    from" date in place of on/off + turn-on date, past dates refused on
    screen; or B on/off + turn-on date + switch-on day. Would also reword
    ADR-038's "on/off state" and plan section 6.
  - Gap 2 next: off and on again — recommend the latest date counts.
  - Gap 3: new checklist status "Recorded, no approval needed" for
    Opportunities created at Clinical Evaluation or later (D6).
  - Gap 4: store who decided (apart from who was asked); link each answer
    to its question.
  - After all four: write them into the plan, then migration `0071` (free
    on 1 Dec at `fc1e7f2`; re-check, `main` has moved) and models. Plan's
    code references re-checked, still correct.
- Offered, not answered (1 Dec): a message to Plan & Chore for a permanent
  fix, as the worktree has twice refused a mailbox write.
- Plan & Chore's 1 Dec 06:26 message taken up (archive 1 Dec); Basheer
  emptied the mailbox (the worktree refused my write).
- Nothing built yet. Day's docs committed and pushed `1ff7ce5` (30 Nov,
  on `main` up to `caa5f7e`).
- **Not sent:** the Payment Terms message to Build & Test (Basheer yes, 30
  Nov 20:39). The worktree refused the write to the main folder's mailbox
  (`.claude/inbox/to-build-and-test.md`). Text: Payment Terms is Build &
  Test's, third after the Activity Type table and Marketing User Access,
  once Basheer says the leadership review is done; Demo Qualification
  (Build, from 1 Dec) shares its screens and server files; check this note
  for migration numbers; re-check its 12 Nov code references; E2E plan not
  written; its new status line reaches `main` only at Build's merge.
  Basheer said no to stepping out of the worktree to send it (30 Nov);
  don't ask again.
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
