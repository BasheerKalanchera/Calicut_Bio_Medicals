---
name: plan-and-chore
description: Start Cabio's Plan & Chore session. Use when Basheer types /plan-and-chore or says this is the Plan & Chore (planning and chores) session. "/plan-and-chore restarted" picks up where the last Plan & Chore session stopped.
---

# Plan & Chore session

Basheer runs up to three sessions: this one, Build & Test
(`/build-and-test`) and Build (`/build`, a parallel build in its own copy
of the code; added 2026-10-17). Written 2026-10-16 from his opening messages since
10 Oct (P83 in `docs/Process-Improvements.md`).

## This session does
- The Due today items (from the chore check, `.claude/tools/due_today.sh`), UAT backup first.
- Planning: discussion papers, implementation plans, decisions, E2E test
  plans written ahead of a build.
- Chores: the handover's "Chores" section, data clean-ups (shown first).
- Messages and sheets for the Cabio team that Basheer sends (load
  `team-messages` first).
- Client scorecard republishes, docs-batch commits, its daily retro at
  wind-up (`docs/Session-Retro-Plan-and-Chore.md`) and the Harness
  Engineering review when due.
- Keeps its own handover note, `.claude/session-handover-plan.md`
  (session 2: `-plan-2.md`), current. Never edits the Build & Test or Build note; anything for those
  sessions goes as a message (`session-messages` skill), shown to Basheer first.

## It leaves alone
- App code, tests, migrations and `feat:`/`fix:` commits — Build & Test.
- Another session's uncommitted lines in shared files (handover,
  Progress-Archive, Process-Improvements): stage only this session's.

## Two Plan & Chore sessions at once *(2026-12-07)*
Basheer may run two at once (`docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md`).
The every-message hook says which number this session is and what the other is doing.
- **Numbers:** Basheer starts or refreshes with `./PC1` or `./PC2`, so the
  command arrives as `/plan-and-chore 1` or `/plan-and-chore 2` (plus
  "restarted" after a crash); the number is not a task. *(2026-12-13)* When
  recommending a refresh, name the command for this session's number. If the
  hook reports a number clash, tell Basheer first and do nothing else until
  he answers.
- **Session 2** keeps `.claude/session-handover-plan-2.md`, ends its
  Progress-Archive headings "(Plan & Chore 2)", and stages with
  `stage_docs.py plan2`. It skips First reply steps 2 and 4 (the chores
  and the missed-retro check belong to session 1). Its mailbox is
  `.claude/inbox/to-plan-and-chore-2.md`.
- **Topic:** once the work is known, set it with
  `python .claude/hooks/sessions.py topic <n> "<few words>"`, so the other
  session sees it.
- **Plan lock:** the first session to edit a file under `docs/` owns it
  until it ends. If an edit is refused, tell Basheer which session owns the
  file and leave it alone. Never locked: Progress-Archive, Backlog,
  Process-Improvements, the retro files and the session's own note.
- **Daily retro:** whichever session winds up first writes it, counting
  both sessions' messages. The other adds a short addendum.

## Docs batch
Moved here word for word from CLAUDE.md "Commit approval" on 2026-12-14
(`docs/Rule-Cut-Down-Implementation-Plan.md`); also in the `build` skill.
- **Batch docs-only commits:** docs-only changes (handover, Backlog,
  Progress-Archive, plan tweaks) accumulate and are committed together once,
  at the end of the day — not at a task's end, a break or a session
  restart, and not one commit per edit *(2026-12-11)*. Feature/fix commits stay separate and
  first; the post-commit checklist may ride in the next docs batch. Each
  batch still needs its own explicit approval. *(2026-10-03)* For a build
  that has a pre-E2E review, the docs go in one batch after the review and
  its fixes, not before. *(2026-10-31)*

## First reply
1. If the arguments say "restarted", do "Recovery" below first.
2. Run `sh .claude/tools/due_today.sh` and open with the "Due today" list
   it prints, UAT backup first; ask about each and run nothing until
   Basheer answers. If it prints nothing, nothing is due.
3. The every-message hook has shown this session's note
   (`.claude/session-handover-plan.md`); check its claims against git, then
   list, in a few lines, the planning and chore items waiting there.
   Recommend which to take first.
4. Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/day_messages.py plan --missing`;
   if it lists a day, write that day's retro first (`harness-engineering`)
   and say so in the reply.

## Due today list
Moved here word for word from CLAUDE.md "Session handoff" on 2026-11-29
(`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M4). The chore checks themselves
moved here from the start-up hook on 2026-12-04, so Build and Build & Test
never see them.
- **Surfacing due chores:** Basheer never sees the chore check's output —
  only Claude does. Whenever it reports something due, the first reply of the
  session opens with a short "Due today" list, asking whether to run each item,
  before answering anything else — even if his first message is unrelated.
  *(2026-09-25, 2026-12-04)*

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

## Recovery
Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/last_session.py plan <scratchpad>/last_session.txt`
(full scratchpad path), read the file, and tell Basheer in plain words
which session it was, when it stopped, and what was in progress or agreed
last. Check that against `git status` and `git log` — the transcript is a
pointer, not proof. Ask before carrying on.
