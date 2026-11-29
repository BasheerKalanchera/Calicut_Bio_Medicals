# Trim CLAUDE.md — Implementation Plan

**Status:** Done 2026-11-29 — `61894d3` (approved 2026-11-29, Basheer).
**Traceability rows:** none (how Claude works, not an app feature).
**Design / discussion:** Backlog "Trim CLAUDE.md by moving occasional rules into skills" (28 Nov); Progress-Archive 28 Nov "Claude Code setup check (`/doctor`); CLAUDE.md size analysis"; chat 2026-11-29.

## Decisions

Each move is word for word; nothing is deleted. CLAUDE.md keeps a one-line pointer where the rule used to be.

- M1. Handover-note rules (not a log, 75-line limit, update at every pause, check claims against git, write after the fact) → the three session-start skills (`plan-and-chore`, `build-and-test`, `build`); CLAUDE.md keeps "each session keeps its own handover note; rules in its start skill" — Basheer, 2026-11-29
- M2. "Starting a session" detail (which command does what, `/test` retired, worktree) → the three session-start skills; CLAUDE.md keeps the three command names — Basheer, 2026-11-29
- M3. Daily retro and Harness review schedule → `harness-engineering`; documentation tidy-up schedule → `doc-integrity-sweep`; UAT data-quality schedule and pause → `cabio-db-and-scripting`. CLAUDE.md keeps one line: "the SessionStart hook says when each is due; load its skill" — Basheer, 2026-11-29
- M4. "Surfacing hook reminders" (open with a Due today list) → `plan-and-chore` start skill only (Build and Build & Test already skip Due today items) — Basheer, 2026-11-29
- M5. Feature planning (9 rules) → a new skill `cabio-planning`, loaded before writing or changing any plan or asking Basheer to decide; CLAUDE.md keeps a pointer and "say so when a question turns into a feature decision" — Basheer, 2026-11-29
- M6. Checkpoint commits → `build` and `build-and-test` skills; CLAUDE.md keeps "propose a commit at each safe, test-passing milestone of a long build" — Basheer, 2026-11-29
- M7. "Republishing anything client-visible" → `cabio-post-commit`; "A requested retrospective" → `harness-engineering` — Basheer, 2026-11-29
- Stays in CLAUDE.md: Product, Architecture and its safety rules, Authoritative References, Documentation homes, Standing decisions, Parallel sessions, Commit approval, E2E and After-a-push pointers, the rest of Show before you act — Basheer, 2026-11-29
- The 53 date tags stay (they are how a rule is looked up in `docs/Process-Rules-History.md`; together 936 characters, about 5 %) — Basheer, 2026-11-29
- Hook messages that name a CLAUDE.md section are updated to name the new home in the same commit — Basheer, 2026-11-29

## Figures and sources

- CLAUDE.md today: 269 lines, 2,696 words, 18,349 characters — `wc`, 29 Nov
- Basheer's "4400" is about the token count: 4,380 tokens on 28 Nov — Backlog entry (28 Nov)
- Words per rule moved: handover note 167 + after the fact 22, starting a session 93, retro 85, tidy-up 36, data-quality check 67, surfacing 51, feature planning 249, checkpoint commits 100, republishing 16, retrospective 25 — `awk` word count per rule, 29 Nov
- About 780 words leave, about 1,900 stay (about 30 % smaller; roughly 13,000 characters, 3,100 tokens) — estimate from the counts above, not counted after a move
- 53 date tags, 936 characters — `grep`, 29 Nov
- Hooks naming a CLAUDE.md section: `handover_length_guard.py` (lines 3, 74), `session-start.sh` (line 105), `handover_after_commit.py` (line 9), `shell_guard.py` (lines 4, 14, 41, 130, 176), `reply-checklist.sh` (line 3) — `grep`, 29 Nov

## 1. In plain terms

Claude reads the whole rules file at the start of every session and after
every summary, so every rule in it competes for attention all the time.
About a third of it is rules for particular jobs: how to keep the handover
note, when the retro and tidy-up are due, how to write a plan, when to
propose checkpoint commits. Those rules move, word for word, into the
instructions for the job they belong to, which Claude opens when that job
starts. The rules file keeps the rules that apply all the time: safety, UAT,
commit approval, plain language, where each kind of fact lives.

Nothing is deleted. Where a rule left, the rules file keeps one line saying
where it went.

The risk: a rule that moved is out of view until its job's instructions are
opened. That's why each move goes to the instructions that open at the start
of that job (for example, the handover-note rules go into the session-start
instructions, which open at the start of every session).

### On a phone

No screen changes.

## 2. Build order

1. **One commit, shown first** with a before/after word count and a table
   of every moved rule and its new home: the moves M1–M7, the pointers in
   CLAUDE.md, the hook messages, one line in
   `docs/Process-Rules-History.md`, and the Backlog entry removed. Nothing
   in the app changes; Dev is unaffected. Open sessions pick it up at their
   next restart.
2. **Check** at the next start of each session type that the moved rules
   show (the start skill loads them).

## 3. What could be affected

None in the app. In Claude's setup: the 6 hook files listed under
"Figures and sources" quote section names; each is checked and updated.

## 4. Not in this plan (with reasons)

- Path-scoped rules (`.claude/rules/`) — they load only when Claude opens a
  matching file with its file tools, and most of the moved rules are about
  jobs, not files. Skills fit better.
- Rewording or shortening rules — this plan only moves them; rewording
  needs its own decisions.
- The user-level CLAUDE.md — Basheer edits it himself.

## 5. Business rules and records to update

None in the app. Records: CLAUDE.md, the skills named above,
`docs/Process-Rules-History.md`, Backlog (entry removed), Progress-Archive.

## 6. Technical addendum

- New skill: `.claude/skills/cabio-planning/SKILL.md` (description names
  "writing or changing an implementation plan, asking Basheer to decide").
- Changed: `CLAUDE.md`; `.claude/skills/{plan-and-chore,build-and-test,build,harness-engineering,doc-integrity-sweep,cabio-db-and-scripting,cabio-post-commit}/SKILL.md`;
  hook text in the files listed above.
- Check before the commit: every moved sentence appears once in its new
  home (script in the scratchpad compares the old CLAUDE.md lines with the
  new files).
