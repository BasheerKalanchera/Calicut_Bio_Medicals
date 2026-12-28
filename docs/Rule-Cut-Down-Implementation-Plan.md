# Rule Cut-Down — Implementation Plan

**Status:** In progress; rule 59 done 28 Dec 2026. Group A left: rule 40, at the
next weekly review (about 4 Jan).
Progress: `docs/Process-Improvements.md` "For the next review" item 2.
**Traceability rows:** none (harness work, not a product feature).
**Design / discussion:** `docs/Process-Improvements.md` "For the next
review" item 2 (13 Dec); Basheer 14 Dec: "There are too many written rules
today. But you can follow only some… Lets convert all of them into machine
checks. Once machine checks are in place, we can delete the rules."

## Decisions

- Scope of this round: CLAUDE.md's 59 bullets only; the skills (about 200 bullets) and Basheer's personal file (9) come after — proposed
- Groups: A (a machine check can fully enforce it: build the check, delete the text), B (a check can catch only part: build it, keep one line), C (no check possible: keep or delete on its own merits), Fact (something Claude can't know otherwise: keep), Pointer (already lives in a skill or a hook: delete from CLAUDE.md), Done (already enforced by a check: delete the text) — proposed
- A rule's text is deleted only after its check is built, tested and committed — not before — proposed
- Group A order: decided after Basheer approves the grouping, ranked by how often each rule was broken (counted from the retros), then by cost when broken — Basheer, 2026-12-14
- No new written rules come out of this work; each check's refusal message carries the "what to do instead" — Basheer, 2026-12-14
- Checks share four building blocks (section 1) rather than one script per rule — proposed
- No "read it first" check: opening a guide doesn't prove it was followed. Rules 21, 32, 47 deleted (each skill already says "load before…"); rule 17 deleted (the pre-E2E review already checks the frontend standards); rule 16: one line added to the pre-E2E review checklist, "check each changed backend file against the backend standards doc", then deleted — Basheer, 2026-12-14
- Rule 59 (after-push skill), split into three jobs — Basheer, 2026-12-14 ("handling too many things"):
  (A) 2-hour refresh: already automatic, nothing to build;
  (B) after-push paperwork: the existing after-push hook adds one sentence, "if this was a feature or fix, load `cabio-post-commit` and run its checklist";
  (C) scorecard never hand-edited: `.githooks/pre-commit` runs `scripts/generate_scorecard.py --check` when Traceability, `docs/Phase1-Delivery-Scorecard.md` or either `.scratch/phase1-scorecard*.html` is staged, and refuses the commit on a mismatch.
  Rule 59 deleted once B and C are committed — Basheer, 2026-12-14
- Build order: (1) step 3 deletions first (rules 21, 32, 47, 17; rule 16 line into the pre-E2E review checklist; no build); (2) UAT check, rule 13; (3) "deal" check widened to doc and code saves, rule 5; (4) small checks: rule 14 three settings on queries of protected tables, rule 15 schema file with every migration, rule 28 old sprint plan locked, rules 40/41 Basheer's yes before a commit (one line stays: the yes must be to this commit), rule 59 B and C. Check in before each step — Basheer, 2026-12-14
- Step (2), UAT check, wider than written: besides a command naming `.env.uat`, it looks inside any script file the command runs for `.env.uat`, and it also refuses opening the UAT web address in the browser (P104). A yes = Basheer's last typed message starts with an approval word and Claude's reply before it names exactly what will run (the script's file name, `.env.uat`, or the UAT web address); only mentioning UAT is not enough ("make it stricter", same day). Not caught: a UAT script running more than was described (P47) — Basheer, 2026-12-15
- Step (3), "deal" check on saves: a doc or code save is refused only when it adds the word (more uses than the text it replaces, or than the file had); the uses already in the files (182 lines in `App.jsx`, counted 15 Dec) don't block edits. File names containing it (e.g. `High-Priority-Deal-Flag-…md`) and the word in quotes (talking about the word itself) are allowed. Saves only, not Claude's chat replies — Basheer, 2026-12-15
- Rule 5 is shortened, not deleted, because chat is not checked: one line, "say "Opportunity", never "deal", in chat with Basheer (saves and commits are checked)" — Basheer, 2026-12-15
- Step (4), rule 28: its first half ("Phase 1 sequencing comes from Traceability's Partial/Not-started rows") was written nowhere else, so it moves word for word into the `cabio-planning` skill (description: "when deciding what Phase 1 work comes next"). The retired Sprint Plan gets a one-line "Retired" note at its top as its last edit, then a save check refuses edits to it. Rule 28 deleted — Basheer, 2026-12-15

## Figures and sources

- 59 bullets in CLAUDE.md — counted with `awk '/^- /'` on 14 Dec
- About 200 bullets across 14 skills; 9 in Basheer's personal file — counted with `grep -cE '^\s*- '` on 14 Dec (skill count includes some lists that are not rules, so "about")
- 21 hook commands wired today — counted from `.claude/settings.json` on 14 Dec
- Group tallies in section 1 — counted from the table below on 14 Dec
- Rule numbers 1–59 and line numbers (L7…L209) — CLAUDE.md as of commit `adca26a`

## 1. In plain terms

Today Claude is asked to remember 59 written rules on every message. Many
are missed, and each miss costs Basheer a correction. This plan sorts every
rule into one of six groups:

| Group | Meaning | What happens to the text | Count |
|---|---|---|---|
| A | A machine check can fully enforce it | Build the check, then delete the rule | 13 |
| B | A check can catch only part of it | Build the check, keep one short line | 11 |
| C | Needs judgement; no check can see it | Keep or delete on its own merits | 16 |
| Fact | Something Claude can't know otherwise (lakhs, April–March year) | Keep | 11 |
| Pointer | Already lives in a skill or a hook | Delete from CLAUDE.md | 6 |
| Done | Already enforced by an existing check | Delete the text | 2 |

If all of A, Pointer and Done go, and B shrinks to one line each, CLAUDE.md
drops from 59 bullets to about 38 (estimate, not counted line by line).

**What a check can and can't see.** A check sees what Claude does with its
tools (commands, file saves, commits) and, with one new piece, the text of
Claude's finished reply. It cannot see whether Claude understood something,
read something carefully, or judged well. That is why group C exists.

**Four building blocks the checks share:**
1. **"Read first" check** — refuses a save or command unless a given skill
   or document was opened earlier in the same session (e.g. no plan edit
   before the planning skill is loaded).
2. **"Basheer said yes" check** — refuses a commit or a UAT command unless
   Basheer's latest message is a yes and Claude's previous reply showed
   exactly what would run (the commit message, or the UAT command). No
   pop-up: the chat yes stays the approval.
3. **Reply check** — reads Claude's finished reply before Basheer sees it
   and sends it back for things a program can spot: "deal", a competitor
   used as an example, file names or code names in the opening paragraph,
   a missing status line when work is unsaved.
4. **Commit content check** — looks at what is about to be committed
   (e.g. a migration without the regenerated schema file).

Most group A rules are one of these four with a different setting.

### On a phone

No screen changes.

## 2. The 59 rules, grouped

Short wording; the full text is in CLAUDE.md at the line given.

| # | Line | Rule (short) | Group | Check, or why not |
|---|---|---|---|---|
| 1 | L7 | Sales OS, not a CRM | Fact | — |
| 2 | L8 | Pipeline Target → Coverage → Opportunity → Revenue | Fact | — |
| 3 | L9 | Won/Lost are statuses, not stages | Fact | — |
| 4 | L10 | Made-up examples use SonoScape, never a competitor | B | Reply check + save check flag Mindray/GE; can't tell "example" from "pointing out a competitor" |
| 5 | L13 | "Opportunity", never "deal" | A | Today commit messages only; extend to file saves and replies |
| 6 | L17 | Stack | Fact | — |
| 7 | L18 | MUI only, no Tailwind | Done | Lint already refuses; keep the one fact "MUI only" |
| 8 | L19 | SBUs | Fact | — |
| 9 | L20 | Zones | Fact | — |
| 10 | L21 | Fiscal year April–March | Fact | — |
| 11 | L22 | Amounts in INR Lakhs | Fact | — |
| 12 | L23 | Dev database is live and shared; no test writes without checking | B | Can flag scripts that write to Dev; can't judge "test data" |
| 13 | L28 | Never touch UAT without asking | A | "Basheer said yes" check on any command naming `.env.uat` |
| 14 | L31 | Raw SQL on RLS tables needs all three settings | A | Command/script check: SQL on an RLS table without the three settings is refused |
| 15 | L34 | Migration done only when applied, recorded, schema file regenerated | A | Commit content check: migration file without `Physical-Schema.sql` refused |
| 16 | L42 | Read Backend standards before backend changes | A | "Read first" check on saves under `backend/` |
| 17 | L44 | Read Frontend standards before a new screen | A | "Read first" check on saves under `sales-os-app/src` |
| 18 | L46 | Business-Rules is the authority | Fact | — |
| 19 | L48 | ADRs and Physical-Schema are authoritative | Fact | — |
| 20 | L50 | Scorecard process doc | Pointer | Already in `cabio-post-commit` |
| 21 | L51 | Load DB skill before queries, migrations, scripts | A | "Read first" check on migration saves and DB scripts |
| 22 | L55 | How sessions start | Pointer | In all three start skills |
| 23 | L58 | Jobs with a due date | Pointer | Chore check script + `plan-and-chore` skill |
| 24 | L65 | Documentation homes; TODO points to Backlog | B | Save check: a new TODO/FIXME must name a Backlog entry; the rest is judgement |
| 25 | L76 | When a fact changes, update every doc that says it | C | Needs understanding of what changed |
| 26 | L79 | Running commentary goes to the archive | C | Judgement |
| 27 | L82 | Backlog holds deferred ideas | Fact | — |
| 28 | L83 | Sequencing from Traceability; old sprint plan deprecated | A | Save check refuses edits to `Phase1-Completion-Sprint-Plan.md` |
| 29 | L86 | Standing decisions go into the authoritative doc | C | Judgement |
| 30 | L92 | New generated files go to the scratchpad | B | Save check flags new files at the repo top level; can't judge every case |
| 31 | L94 | Clean up Python cache after scripts | Done | `clean-pycache` hook |
| 32 | L99 | Load planning skill before a plan or a decision question | A | "Read first" check on plan saves (decision questions: not checkable) |
| 33 | L102 | Say so when a question becomes a decision | C | Judgement |
| 34 | L105 | Approved plans step by step, check in before each | C | Judgement |
| 35 | L109 | Second time a problem happens, build the fix | C | Judgement (this plan is an example) |
| 36 | L113 | `git status` before editing a file | B | Save check can show uncommitted changes by others; can't know who made them |
| 37 | L115 | Commit only your own lines of shared files | B | Check 7 (14 Dec) stops the sweep-in; line ownership is judgement |
| 38 | L121 | Write changed agreements where the other session looks | C | Judgement |
| 39 | L124 | Two Plan & Chore sessions | Pointer | In `plan-and-chore` skill |
| 40 | L128 | Every commit needs its own approval, shown first | A | "Basheer said yes" check on `git commit` |
| 41 | L132 | …applies to every commit | A | Same check as 40; merge |
| 42 | L134 | Docs-only commits batched at end of day | B | Commit check can refuse a docs-only commit before a set hour; "end of day" is Basheer's call |
| 43 | L142 | Small code fixes batched until E2E end | C | Judgement on "small" |
| 44 | L151 | Bare "yes" to either/or = plan-first option | C | Judgement |
| 45 | L156 | Checkpoint commits on long builds | Pointer | In `build` and `build-and-test` skills |
| 46 | L158 | Flag a routine command that runs far too long | B | Timing hook can flag slow tests/lint; "far too long" needs a baseline |
| 47 | L162 | Load E2E skill before test plans and E2E steps | A | "Read first" check on test-plan saves (E2E steps in the browser: not checkable) |
| 48 | L173 | Say what a read-only check will do before running it | C | Judgement (UAT part covered by 13) |
| 49 | L176 | Search docs and git before asking a factual question | C | Judgement |
| 50 | L178 | Read the code before describing it | C | Judgement (the per-message checklist reminds) |
| 51 | L186 | Say when what's built differs from what was approved | C | Judgement |
| 52 | L190 | End with one status line when work is pending | B | Reply check: unsaved changes and no status line → sent back; wording is judgement |
| 53 | L192 | Before a side topic, say what's left of the chore | C | Judgement |
| 54 | L195 | Name the screen first | C | Judgement |
| 55 | L198 | State a risk once | C | Judgement |
| 56 | L200 | Plain language first | B | Reply check: code names, file paths, backticks in the opening paragraph → sent back; plainness itself is judgement |
| 57 | L202 | Show scope and cost before expensive jobs | B | Check on high-level reviews and agent launches; "expensive" otherwise is judgement |
| 58 | L205 | Republishing and retrospectives | Pointer | In `cabio-post-commit` and `harness-engineering` |
| 59 | L209 | Load post-commit skill after a push | A | Reminder after a push already exists for the clock; extend: next action after a push is refused until the skill is loaded |

"Show before you act" opening paragraph (L166, not a bullet): C.

**Moving rules into skills (Basheer's question, 14 Dec).** The six Pointer
rules already live in skills; they only need deleting here. Candidates to
move (not just delete), proposed:
- 12, 14, 15 (Dev database, RLS settings, migrations) → `cabio-db-and-scripting`,
  leaving one Fact line each ("Dev is live and shared"; "UAT: ask first").
- 42, 43 (batching docs and small fixes) → the three session-start skills,
  where commits are proposed.
- 34, 45, 51 (step-by-step builds, checkpoints, differences) → `build` and
  `build-and-test`.
- 25, 26, 29 (documentation homes) stay: every session writes docs.

## 3. Build order

1. Basheer approves the grouping (this section 2), group by group.
2. Count how often each group A rule was broken (retros 29 Nov–13 Dec and
   Progress-Archive retros before that); Basheer sets the order.
3. Build the checks in that order, one commit each, with tests; delete the
   rule text in the same commit as its check.
4. Pointer and Done deletions, and the moves to skills: one commit.
5. Group B checks, then the one-line rewrites.
6. Group C: one sitting where Basheer decides keep or delete for each.

Nothing in the app changes; Dev and UAT are untouched throughout.

**Progress:**
- 14 Dec — step 4, deletions only (Basheer: "lowest hanging fruit"): the 6
  Pointer rules (20, 22, 23, 39, 45, 58) and 2 Done rules (7, 31) removed
  from CLAUDE.md; rule 7 kept as "Material UI is the only UI framework
  (ADR-031)". CLAUDE.md 59 → 52 bullets (counted). Moves to skills not
  started. Grouping of A, B and C not yet approved.
- 14 Dec — Group A breaks counted (source: `docs/Process-Improvements.md`
  rows plus a keyword search of the three retro files and the Oct–Dec
  archive retros; a keyword search can miss slips): rule 13 UAT without
  asking 3 (P47 8 Oct, P104 5 Nov, P119 1 Dec); rule 5 "deal" a few in
  October, commit messages already caught by the shell guard; rules 40/41
  one staging slip 12 Dec, now blocked by shell guard check 7; rules 14,
  15, 16, 17, 21, 28, 32, 47, 59 none recorded. Build order: Basheer to
  decide.
- 14 Dec — build step (1) done (Basheer: "Go ahead with step 3"): rules 21,
  32, 47 and 17 deleted from CLAUDE.md (the "E2E testing" heading went
  with rule 47, its only rule); "check each changed backend file against the
  backend standards doc" added to `.claude/skills/cabio-e2e-testing/SKILL.md`
  section 1. Rule 16 then deleted too (Basheer: "yes", 14 Dec). CLAUDE.md
  52 → 47 bullets (counted). Uncommitted, docs batch.
- 14 Dec — quick text-only cuts (Basheer: "Yes. Go ahead"): rule 27
  (Backlog) deleted, its "undecided product questions" folded into rule 24;
  rule 41 merged into rule 40 as one closing sentence. Rules 42 and 43 moved
  word for word: 42 → `plan-and-chore` and `build` skills, 43 →
  `build-and-test` and `build` skills. CLAUDE.md 47 → 43 bullets (counted).
  Rules 12, 14, 15 not moved: 14 and 15 go with their checks (step 4).
  `.claude/hooks/shell_guard.py` lines 41 and 169 still name CLAUDE.md
  "Batch docs-only commits" — pointer fixed 14 Dec (Basheer: "Yes. Go
  ahead"): both now name the `plan-and-chore` and `build` skills; message
  text only, 4 shell guard tests pass. Uncommitted, needs its own small
  commit.
- 15 Dec: step (2), UAT check, built (`.claude/hooks/uat_guard.py`, 11 tests
  pass) and rule 13 deleted from CLAUDE.md in the same commit; false-alarm fix
  `9936282` (text only written to a file ignored; 13 tests).
- 15 Dec: step (3) built: `.claude/hooks/word_guard.py` on doc and code saves
  (5 tests pass); rule 5 shortened to chat only, same commit. CLAUDE.md stays
  at 42 bullets.
- 15 Dec: step (4), rule 28 done: retired Sprint Plan marked and locked
  (`.claude/hooks/retired-files-guard.sh`, 2 tests pass), sequencing line moved
  to `cabio-planning`, rule deleted. CLAUDE.md 42 → 41 bullets. Next: step (4)
  continues — rules 14, 15, 40, 59 B and C.
- 15 Dec: paused; the rest of the list is for next week (Basheer). Where
  each of the 41 remaining rules stands: `docs/Process-Improvements.md`
  "For the next review" item 2, "Progress, 15 Dec 2026".
- 21 Dec: step (4) resumed. Rules 14 and 15 deleted without building checks
  (Basheer: "Yes. Go ahead"): compared line by line with
  `cabio-db-and-scripting` first; both rules' content is in the skill's "Raw
  SQL against RLS-protected tables" and "Every migration" sections, no break
  recorded. The skill's stale UAT pointer (to CLAUDE.md Safety) now names the
  UAT guard. CLAUDE.md 41 → 39 bullets (counted). Next: rules 40 and 59, then
  B and C.
- 21 Dec: rule 40 check built (Basheer: "Yes. Go ahead"):
  `.claude/hooks/commit_guard.py` refuses `git commit` unless Basheer's last
  message is a yes and Claude's reply before it shows the message's first
  line; 8 tests pass, shell and UAT guard tests still pass. Rule 40 shortened
  to the file-list line (the part no check reads). CLAUDE.md stays at 39
  bullets. Uncommitted. Next: rule 59.
- 21 Dec evening: the commit check refused two of Basheer's clear yeses; switched
  off and rule 40's full text restored (Basheer: "Yes"). Rule 40 open again,
  to be looked at 22 Dec, kept simple.
- 28 Dec: rule 59 done (Basheer: "yes"). B: after a push that includes a
  `feat:`/`fix:`, `.claude/hooks/session_clock.py` reminds Claude of the
  post-commit checklist. C: `.githooks/check-scorecard.sh`, run by
  `pre-commit`, refuses a commit whose staged scorecard files don't match the
  staged Traceability (5 tests). Differs from the 14 Dec decision: the time
  check after a push is taken out, because it already runs on Basheer's
  messages ("redundant now"). Rule 59 deleted, its content is in
  `cabio-post-commit`. CLAUDE.md 39 → 38 bullets (counted). Rule 40's check:
  decided at the next weekly review, about 4 Jan. Next: B and C groups.

## 4. What could be affected

None in the app — only Claude's harness. Within the harness, every check
can refuse an action in any of the three session types; each check's test
covers what it must allow as well as refuse, and every check fails open
(if it errors, the action goes through), like the existing guards.

## 5. Not in this plan (with reasons)

- The skills' ~200 bullets and Basheer's personal file — next round, same method.
- A pop-up approval — rejected by Basheer 14 Dec ("don't complicate the harness").

## 6. Business rules and records to update

`docs/Process-Improvements.md` "For the next review" item 2: link to this
plan. CLAUDE.md itself, step by step as checks land.

## 7. Technical addendum

- Building blocks: (1) "read first" — a PreToolUse check reading the
  session transcript (`transcript_path` in the hook input) for a Skill load
  or a Read of the named file; (2) "Basheer said yes" — same transcript: last
  user message approval-like, previous assistant message contains the
  command's message text / UAT command; (3) reply check — a Stop hook that
  reads the last assistant message and returns `decision: block` with the
  reason; (4) commit content — extend `shell_guard.py`'s `staged_files` to
  look at the files named in the same command.
- Each in its own file under `.claude/hooks/` with a `test_*.py`, wired in
  `.claude/settings.json`, logging to `guard.log` like the others.
