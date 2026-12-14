---
name: build
description: Start Cabio's parallel Build session — builds an approved plan in its own copy of the code (a git worktree) while Build & Test runs an E2E on Dev. Use when Basheer types /build or says this is the parallel Build session. "/build restarted" picks up where the last Build session stopped. Not /build-and-test.
---

# Build session (parallel)

Basheer runs up to three sessions: Plan & Chore (`/plan-and-chore`),
Build & Test (`/build-and-test`) and this one. This session builds a plan
while Build & Test is testing on Dev, without disturbing that testing.
Written 2026-10-17 (Basheer; decisions in the 2026-10-17 Progress-Archive
entry "Parallel Build session").

## Why its own copy of the code
The app on Dev runs from the main folder and reloads whenever a file there
changes (`uvicorn --reload`, Vite). So this session never edits code in the
main folder. It works in a git worktree, `.claude/worktrees/build`, on its
own branch, and the main code only gets its work at **one merge, at the end
of the build**, after Build & Test's E2E is done and Basheer says go
(Basheer, 2026-10-17).

## This session does
- Builds the approved plan named in its handover note, one step at a time
  (CLAUDE.md "Approved plans, step by step"), in the worktree.
- Automated tests, type check and lint in the worktree; checkpoint commits
  on its branch, each shown first (CLAUDE.md "Commit approval"); pushes the
  branch.
- Writes and tests a migration in the worktree, but **applies it to Dev
  only after the merge**. It records the migration number it last chose
  in its handover note (Basheer, 2026-10-17).
- **All its docs stay on the branch** until the merge, edited in the
  worktree copy (Basheer, 2026-10-17): its handover note, the plan's
  Status line and progress, Backlog, Progress-Archive, Process-Improvements,
  and the feature docs (Business-Rules, ADR, Traceability, user manual,
  in-app help). Its docs batches are commits on the branch, each shown
  first. Claude Code blocks a worktree session from editing files outside
  the worktree, and the other sessions don't need its progress before the
  merge.
- **Order of a build:** build the code → pre-E2E code review and its
  fixes → **one** docs batch for the whole build (plan progress, "Built:"
  lines, Progress-Archive, handover). Don't write a docs batch before the
  review; the review's fixes would need a second one. A checkpoint commit
  of code needs no docs batch. *(Basheer, 2026-10-31)*
- The merge, when Basheer says go: bring `main` into the branch, settle
  any text clashes in shared docs (Backlog, Progress-Archive,
  Process-Improvements — keep both sides' lines), re-run the tests and push
  the branch. Then step out to the main folder (`ExitWorktree` with
  `action: "keep"` — never "remove"), merge into `main` and push, apply
  any migration (CLAUDE.md "Migrations"), then `cabio-post-commit`.
- Its own daily retro at wind-up (`harness-engineering`), in the worktree's
  `docs/Session-Retro-Build.md`, on the branch.
- Keeps its own handover note, `.claude/session-handover-build-parallel.md`
  in the worktree, current; the hooks show it from there. Never edits the
  other two notes; anything for those sessions goes as a message
  (`session-messages` skill), shown to Basheer first.

## It leaves alone
- Code, config and migrations in the main folder; starting, stopping or
  restarting the servers; any write to the Dev database before the merge
  (a read-only Dev check a plan asks for is fine, announced first, with
  `cabio-db-and-scripting` loaded); UAT, as everywhere (CLAUDE.md).
- The browser and every E2E. The feature's E2E is run by Build & Test
  after the merge (Basheer, 2026-10-17). No second running copy of
  the app for now; revisit when the build reaches its first screen
  (Basheer, 2026-10-17).
- `npm run generate:types`: run it in the worktree; it builds from this
  copy's code, no server needed. The `api.ts` commit guard (on since
  2026-10-20) runs here too; fix a refusal with
  `sh C:/Users/Basheer/GitHub/Calicut_Bio_Medicals/.githooks/check-api-types.sh --write`.
  At merge, rebuild `api.ts` rather than merging it.
- Plan decisions: if building shows a plan's shape must change, stop and
  ask (CLAUDE.md).

## Docs and small-fixes batches
Moved here word for word from CLAUDE.md "Commit approval" on 2026-12-14
(`docs/Rule-Cut-Down-Implementation-Plan.md`); also in the `plan-and-chore`
and `build-and-test` skills.
- **Batch docs-only commits:** docs-only changes (handover, Backlog,
  Progress-Archive, plan tweaks) accumulate and are committed together once,
  at the end of the day — not at a task's end, a break or a session
  restart, and not one commit per edit *(2026-12-11)*. Feature/fix commits stay separate and
  first; the post-commit checklist may ride in the next docs batch. Each
  batch still needs its own explicit approval. *(2026-10-03)* For a build
  that has a pre-E2E review, the docs go in one batch after the review and
  its fixes, not before. *(2026-10-31)*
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
2. Move into the worktree: `EnterWorktree` with
   `path: .claude/worktrees/build` if `git worktree list` shows it,
   otherwise with `name: build` (branches from `origin/main`). Say which
   folder and branch you are on. If `main` has commits the branch
   doesn't, bring them in (`git merge main`) so the copy has the latest
   skills and hooks; say so first.
3. First use only: `npm install` in `sales-os-app/` of the worktree (a few
   minutes; say so before running it).
4. The every-message hook has shown this session's note (the worktree
   copy once it exists); check its claims
   against git (branch and `main`), and say in one or two lines what's
   next to build, which plan and step.
5. Run `<main folder>/backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/day_messages.py parallel --missing`
   from the worktree; if it lists a day, write that day's retro first
   (`harness-engineering`). It is not a Due today item.
6. Check in before starting it.

## Running tests in the worktree
- Backend: the main folder's interpreter,
  `<main folder>/backend/.venv/Scripts/python.exe -m pytest`, run from the
  worktree's `backend/`. The worktree has no `backend/.env`; tests use
  `backend/tests/conftest.py`'s local-database defaults, never Dev.
- Frontend: `npx tsc --noEmit` and `npm run lint` in the worktree's
  `sales-os-app/`.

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
Run `backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/last_session.py parallel <scratchpad>/last_session.txt`
(main folder; full scratchpad path), read the file, and tell Basheer in
plain words when that session stopped and what was in progress or agreed
last. Check that against the branch's `git log`, `git status` in the
worktree, and the plan — the transcript is a pointer, not proof. Ask before
carrying on.
