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
- Plan decisions: if building shows a plan's shape must change, stop and
  ask (CLAUDE.md).
- Docs batches and chores — Plan & Chore.
- A plan Basheer has handed to `/build` (its note,
  `.claude/session-handover-build-parallel.md`) until it is merged.

## Small-fixes batch
Moved here word for word from CLAUDE.md "Commit approval" on 2026-12-14
(`docs/Rule-Cut-Down-Implementation-Plan.md`); also in the `build` skill.
- **Batch small code fixes:** small fixes found during a feature's code
  review or E2E (wording, labels, messages, comments — a few lines, no
  change to what is saved or how the app behaves) aren't committed one by
  one. They build up and go in one `fix:` commit at the end of that
  feature's E2E, or before a break or session restart. Full tests, type
  check and lint still run before that commit; the E2E runs on Dev with
  the fixes in place but uncommitted. Each batch still needs its own
  explicit approval. A fix that changes behaviour or data, and any feature
  build, stays its own commit. *(2026-10-14)*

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

## Starting a session and the handover note
Moved here word for word from CLAUDE.md "Session handoff" on 2026-11-29
(`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M1 and M2); the same text
is in all three session-start skills.
- **Starting a session:** Basheer types `/plan-and-chore`, `/build-and-test`
  or `/build`; add `restarted` only after a crash or a session that
  stopped without saving its note. A planned refresh (/exit at 2 hours
  or 25 messages) uses the plain command: the note is fresh, and
  `restarted` would read 30 old messages back in (Basheer, 2026-12-11).
  When recommending a refresh, say exactly that. Each skill
  says what that session does and leaves to the others. `/build` builds a
  plan in its own copy of the code (a git worktree) while Build & Test is
  testing, and merges once at the end. Each session has its own
  handover note — `.claude/session-handover-plan.md`,
  `.claude/session-handover-build.md` or
  `.claude/session-handover-build-parallel.md`; the hooks show it when the
  command is typed and again after a context summary. `/test` retired
  2026-11-27 (used once since 17 Oct). *(2026-10-16, 2026-10-17,
  2026-11-27)*
- Each handover note (split from `.claude/session-handover.md` 2026-10-16)
  is a handover note, not a log: the task actively in progress and its
  immediate next step, nothing else. Waiting-on-someone items go to
  Progress-Archive; unstarted work to Backlog. Once a thread resolves, its
  detail moves out. Update it as work advances, not only at session end —
  Basheer restarts sessions every 3–4 hours, so keep it current at every pause, including each checkpoint within a build.
  Before starting a step of an approved plan, read the plan, this note and the
  archive first. Before writing or trusting any claim in the note — commit
  status or otherwise — check it against git, the docs and the code; the note
  is a pointer, not proof. *(2026-10-06, 2026-10-07)* Hard limit 75 lines per note — a save-time guard warns above 75 and
  refuses a save above 100 unless it shortens the note; the SessionStart
  hook warns too. Prune at the next pause (at session start, before any
  other work). *(2026-09-24, 2026-10-19)*
- Write handover notes **after the fact** with real values (commit hashes, test
  counts) — never a placeholder to fill in later.

## Checkpoint commits
Moved here word for word from CLAUDE.md on 2026-11-29
(`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M6).
- On a long or largely unattended build (new domain, multi-file feature,
  migration + code pair), *propose* a commit at each safe, test-passing milestone
  (e.g. backend compiles and tests pass) — per "Commit approval", never run it
  unasked. Don't wait for the whole feature. *(2026-09-16)*
- A checkpoint commit needn't be feature-complete or trigger the Post-commit
  checklist — say plainly it's partial (e.g. "Part 1, frontend pending") and
  what stops working on Dev until the next step lands. *(2026-10-06)*

## Recovery
Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/last_session.py build <scratchpad>/last_session.txt`
(full scratchpad path), read the file, and tell Basheer in plain words
which session it was, when it stopped, and what was in progress or agreed
last — for an E2E, the last step recorded as Pass/Fail. Check that against
`git status`, `git log` and the test plan — the transcript is a pointer,
not proof. Ask before carrying on.
