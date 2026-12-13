# Two Plan & Chore Sessions at Once — Implementation Plan

**Status:** Built, 2026-12-07 — steps 1–6: `7cbb8f4`, `f53b007`, `0264443`, `65c8775`, `919ee71`, `878c902` (approved the same day: the 10 decisions as recommended).
**Traceability rows:** none (how Claude works, not an app feature).
**Design / discussion:** chat 2026-12-07 (Plan & Chore); Progress-Archive
7 Dec, "Two sessions of the same kind clashing".

## Decisions

- Scope: two Plan & Chore sessions at once only; Build & Test and Build stay as they are for now — Basheer, 2026-12-07
- The 5 Nov archive-split item stays separate, not part of this plan — Basheer, 2026-12-07
- Full set: session numbers (own note, archive name, inbox), a who's-running list, file claims with a guard, due chores in session 1 only — Basheer, 2026-12-07
- A session's number is what Basheer types: `./PC1` starts or refreshes session 1, `./PC2` session 2 ("restarted" added after a crash); the old `./PC` starts nothing and says to use them. Two live sessions with one number are told to ask him; a session whose number changes is told on its next message; a session whose transcript file doesn't exist yet counts as just started — Basheer, 2026-12-13 (Harness review; `docs/Process-Improvements.md` "For the next review" item 3). Was: the lowest number not held by a live session (2026-12-07), which on 13 Dec gave both sessions number 1
- Its own plan, not part of the parked "Direct Hand-off Between Sessions" plan — Basheer, 2026-12-07
- Session 1 keeps today's note (`.claude/session-handover-plan.md`); session 2 gets `.claude/session-handover-plan-2.md` — Basheer, 2026-12-07 ("all as recommended")
- Archive headings carry the number for session 2 only: "(Plan & Chore 2)"; session 1 writes "(Plan & Chore)" as today — Basheer, 2026-12-07 ("all as recommended")
- A session counts as running until it ends with /exit, or after 4 hours with no message from Basheer (covers a closed window or crash) — Basheer, 2026-12-07 ("all as recommended")
- Leftover note: if session 2's note still has lines when no session 2 is running, the next `./PC2` picks it up (until 2026-12-13: the next session that started while session 1 ran); a session that starts when nobody is running is session 1 and is told session 2's note has open lines, and asks Basheer whether to merge them into the main note — Basheer, 2026-12-07 ("all as recommended"). Changed 2026-12-10 (Basheer): session 2 is used only on some days and may start mid-day, so session 1 asks to merge only when note 2 has not changed for 3 days or more; under 3 days it says in one line how many items note 2 has and when it last changed, and asks nothing
- Claims are automatic: the first session to edit a plan or other doc owns it until it ends; the other session is refused and told who owns it. Basheer can say "hand it over" to move a claim — Basheer, 2026-12-07 ("all as recommended")
- Never claimed (everyone appends, the staging tool keeps them apart): Progress-Archive, Backlog, Process-Improvements, the retro files, and a session's own handover note — Basheer, 2026-12-07 ("all as recommended")
- Due chores (UAT backup, data-quality check, tidy-up, Harness review) and the missed-retro check run in session 1 only — Basheer, 2026-12-07 ("all as recommended")
- The daily retro: written once at wind-up by whichever session winds up first, counting both sessions' messages (the counting tool already reads every Plan & Chore session of the day); the later one adds a short addendum, as today — Basheer, 2026-12-07 ("all as recommended")
- Messages from Build & Test and Build go to session 1's inbox, as today; session 2 has its own inbox only for messages addressed to "Plan & Chore 2" — Basheer, 2026-12-07 ("all as recommended")
- Cut-over: the session that continues this planning thread after the 7 Dec refresh is Plan & Chore 2; the explainer-videos session is Plan & Chore 1 — Basheer, 2026-12-07
- The plan lock also covers shell commands that write into a claimed file (`>` / `>>` redirects, `tee`), not only Claude's edit tool — Basheer, 2026-12-07 ("all as recommended")

## Figures and sources

- Clash today: both Plan & Chore sessions edited the same handover note and the Explainer plan, both uncommitted — `git status`, 7 Dec; Progress-Archive 7 Dec
- The staging tool knows three kinds only (plan, build, parallel), matched on heading words — `.claude/tools/stage_docs.py:25-28`
- Handover note named in 4 hooks/tools and 4 skills (session-start, reply-checklist, handover-after-commit; plan-and-chore, build, build-and-test, doc-integrity-sweep) — search of `.claude`, 7 Dec
- The handover size guard already covers any `session-handover-*.md` — `.claude/hooks/handover_length_guard.py:30`
- The message counter already reads every session of a kind for a day — `.claude/tools/day_messages.py:26-27`
- 4 hours idle — made-up limit: longer than a lunch break, shorter than a day
- 6 parts in the build order — counted in section 2

## 1. In plain terms

Today the setup assumes one Plan & Chore session at a time. With this
change you can open a second one and the two keep out of each other's way.

1. **Each session gets a number.** When you type `/plan-and-chore`, the
   session checks whether another Plan & Chore is already running. If not,
   it is session 1 and works exactly as today. If one is, it becomes
   session 2. You don't type anything different.
2. **Each number has its own note and its own name in the archive.**
   Session 2 keeps a separate handover note and heads its archive entries
   "(Plan & Chore 2)". A docs batch from either session commits only its
   own entries, so one session never commits the other's unfinished work.
3. **Each session sees the other.** With every message, each session is
   told: "Also running: Plan & Chore 2, since 13:05, working on explainer
   videos (owns the Explainer plan)." No more guessing what "the other PC
   session" means.
4. **A plan belongs to the session that started editing it.** If session 1
   is editing the Explainer plan and session 2 tries to change it, the
   edit is stopped and session 2 tells you who owns it. You can say "hand
   it over". Shared files that every session adds to (archive, Backlog,
   retro files) are never locked.
5. **Chores happen once.** Only session 1 asks about the UAT backup,
   data-quality check, tidy-up and Harness review, so nothing runs twice.
6. **When a session ends,** its number, its "running" line and its plans
   are freed. If you close a window without `/exit`, they free themselves
   after 4 hours with no message.

Nothing in the app, Dev or UAT changes: this is only how Claude's sessions
work on this computer.

**Shell commands:** Claude sometimes adds lines to a file with a shell
command instead of its edit tool. The lock checks those too (decided 7 Dec),
so a claimed plan can't be changed either way.

### On a phone

No screen changes.

## 2. Build order

Each step is tested on throwaway files in the scratchpad first; tests run
before each commit. Until step 6 lands, both live sessions keep working as
today.

1. **Who's-running list.** A small tool records each live Plan & Chore
   session (start time, number, topic, owned files) and frees it at
   `/exit` or after 4 hours idle. The every-message hook shows "Also
   running: …". Checkpoint commit.
2. **Numbers and notes.** The start-up and after-summary hooks show
   session 2 its own note; the leftover-note check. Checkpoint commit.
3. **Archive and staging.** Session 2 writes "(Plan & Chore 2)"; the
   staging tool takes `plan` or `plan2` and keeps them apart, and refuses
   to stage a whole file owned by the other session. Checkpoint commit.
4. **Plan lock.** The edit guard refuses an edit to a file owned by the
   other live session, naming the owner. Checkpoint commit.
5. **Chores and inbox.** Chore check and missed-retro check in session 1
   only; session 2's inbox. Checkpoint commit.
6. **Skills and cut-over.** The plan-and-chore skill, session-messages,
   doc-integrity-sweep and harness-engineering reworded; CLAUDE.md
   "Parallel sessions" one line; the two live sessions numbered by hand.
   Final commit.

## 3. What could be affected

None in the app — the change is to Claude's hooks, tools and skills only.
Harness touchpoints, each checked before and after:
- Build & Test and Build start-up still show their own notes (hooks shared
  with Plan & Chore).
- The handover size guard and after-commit reminder still work on both
  Plan & Chore notes.
- The staging tool's existing 10 tests still pass for `build` and
  `parallel`.
- The mailbox's existing 10 tests still pass.

## 4. Not in this plan (with reasons)

- Two Build & Test or two Build sessions — Basheer, 7 Dec: Plan & Chore
  first. Build adds a second copy of the code, a bigger change.
- The 5 Nov split of the archive into separate files — Basheer, 7 Dec:
  kept separate.
- Sessions passing work to each other — the parked "Direct Hand-off
  Between Sessions" plan.

## 5. Business rules and records to update

- CLAUDE.md "Parallel sessions": one line pointing to the plan-and-chore
  skill.
- `docs/Process-Rules-History.md`: one entry (7 Dec).
- Handover note: drop the "Explainer videos: owned by the second Plan &
  Chore session" line once the lock does that job.

## 6. Technical addendum

- New `.claude/hooks/sessions.py` + tests: one JSON file per live session
  in `.claude/sessions/<session_id>.json` (kind, slot, started, topic,
  claimed files, transcript path) — a file per session avoids two hooks
  writing one file at once. Liveness: entry exists and transcript modified
  within 4 h. `claim`, `release`, `topic`, `slot`, `list` sub-commands.
  `.claude/sessions/` git-ignored.
- `reply-checklist.sh`: on `/plan-and-chore`, register and choose a slot;
  show `session-handover-plan.md` or `session-handover-plan-2.md`; every
  message, print "Also running" from `sessions.py list`.
- `session-start.sh` (after a summary): look up the slot by `session_id`.
- New SessionEnd hook: remove the session's entry and its claims.
- New PreToolUse guard on Edit/Write: refuse a path claimed by another live
  session; claim on first edit of `docs/**` except the never-claimed list.
- `stage_docs.py`: kinds `plan` (headings with "Plan & Chore" not followed
  by a number) and `plan2` ("Plan & Chore 2"); `--whole` refuses a file
  claimed by another live session. Tests added.
- `due_today.sh` and the skill's first-reply `day_messages.py --missing`:
  session 1 only.
- `inbox.py`: slot 2 reads `.claude/inbox/to-plan-and-chore-2.md`.
- `handover_after_commit.py`: name the slot's note.
- `day_messages.py`: no change (already counts all Plan & Chore sessions).
