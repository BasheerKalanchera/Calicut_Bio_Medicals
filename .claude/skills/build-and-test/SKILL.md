---
name: build-and-test
description: Start Cabio's Build & Test session. Use when Basheer types /build-and-test or says this is the Build & Test session. "/build-and-test restarted" picks up where the last Build & Test session stopped.
---

# Build & Test session

Basheer runs up to three sessions: this one, Plan & Chore
(`/plan-and-chore`) and Build (`/build`, added 2026-10-17). `/build`
builds a plan in its own copy of the code; its work reaches the main code
at one merge at the end, and this session runs that feature's E2E
afterwards. Written 2026-10-16 from his opening messages since
10 Oct (P83 in `docs/Process-Improvements.md`).

## This session does
- Builds approved plans, one step at a time, in the order the handover
  gives (CLAUDE.md "Approved plans, step by step").
- The pre-E2E review and manual E2E — load `cabio-e2e-testing` first.
- `feat:`/`fix:` commits, then `cabio-post-commit` after the push.
- Its own daily retro at wind-up (`harness-engineering`), in
  `docs/Session-Retro-Build-and-Test.md`.
- Keeps its own handover note, `.claude/session-handover-build.md`,
  current. Never edits the Plan & Chore note; anything for another session
  goes as a message (`session-messages` skill), shown to Basheer first.

## It leaves alone
- Due today items: skip them, don't list them (Basheer, 2026-10-13). This
  overrides CLAUDE.md "Surfacing hook reminders" for this session only.
- Plan decisions: if building shows a plan's shape must change, stop and
  ask (CLAUDE.md).
- Docs batches and chores — Plan & Chore.
- A plan Basheer has handed to `/build` (its note,
  `.claude/session-handover-build-parallel.md`) until it is merged.

## First reply
1. If the arguments say "restarted", do "Recovery" below first.
2. The every-message hook has shown this session's note
   (`.claude/session-handover-build.md`); check its claims against git, and
   say in one or two lines: what's next to build or test, which plan and
   step, and what that step stops working on Dev until the next one lands.
3. Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/day_messages.py build --missing`;
   if it lists a day, write that day's retro first (`harness-engineering`).
   It is not a Due today item.
4. Check in before starting it.

## Recovery
Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/last_session.py build <scratchpad>/last_session.txt`
(full scratchpad path), read the file, and tell Basheer in plain words
which session it was, when it stopped, and what was in progress or agreed
last — for an E2E, the last step recorded as Pass/Fail. Check that against
`git status`, `git log` and the test plan — the transcript is a pointer,
not proof. Ask before carrying on.
