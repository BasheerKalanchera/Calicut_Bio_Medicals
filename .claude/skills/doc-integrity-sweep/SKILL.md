---
name: doc-integrity-sweep
description: Cabio documentation tidy-up (every alternate day). Load when the session-start hook says a doc-integrity sweep is due, or when Basheer asks for a documentation tidy-up, consistency sweep, or doc-sync check. Compares what the docs claim with what git shows, fixes gaps with one batch approval, and logs the result.
---

# Documentation tidy-up (every alternate day)

Why this exists: on 2026-09-24 one review turned up stale status claims,
unrecorded test results, a month-old wrong memory note, and ~40 broken "see
file X" pointers. Prose rules alone didn't prevent any of it. Plan:
`docs/Documentation-Integrity-Implementation-Plan.md`.

**Time box: about 20 minutes.** If it runs longer, stop, report what's done,
and log it as partial.

## Before starting

1. `git status`. If another session has uncommitted changes to a file you'd
   fix, leave that file alone and say so.
2. Read the last line of `docs/Doc-Integrity-Sweep-Log.md` for the date of
   the previous sweep. Everything below covers **changes since that date**.

## The eight checks

1. **Broken file pointers:** run `sh scripts/find_broken_doc_links.sh`. Fix
   the ones in (a) files changed since the last sweep and (b) today's
   rotating slice (check 5). Record the TOTAL in the log so the trend shows.
   Old plan docs pointing at files that were renamed later are expected
   until Part 2 labels historical docs; don't chase them all at once.
   Also check code notes:
   `grep -rnE 'TODO|FIXME' sales-os-app/src backend/app --include=*.ts --include=*.tsx --include=*.py`.
   Each note must name an open Backlog entry. If the work is done, remove the
   note; if it has no entry, add one or remove the note (ask Basheer which).
2. **Commits since the last sweep:** `git log --since=<last date> --oneline`.
   For each feature or fix, check that its home docs agree with git (see
   CLAUDE.md "Documentation homes"):
   - Traceability status
   - the test plan's status and results
   - the Backlog entry, closed or updated
   - no leftover "not yet committed / pending / in progress" claims about it
3. **Backlog items still marked open whose work has shipped:** search the
   Backlog for the feature names in check 2's commits.
4. **Handover notes against git:** every commit hash or "uncommitted" claim
   in `.claude/session-handover-plan.md` and `-build.md` is true right now.
5. **Rotating slice:** 1–2 project-type memory notes (oldest `modified`
   first) plus 3 living docs, not reviewed recently (use the log to see
   which were covered). For each statement of current status, check it
   against its home doc. Memory notes holding project status: propose
   deleting them or cutting them to a pointer.
6. **Plans approved with undecided choices:** run
   `python .claude/hooks/plan_decisions_guard.py --scan`. Any plan it lists
   says Approved while a Decisions line is still "proposed" — a needs-Basheer
   finding (he decides the item, or the Status goes back to Draft). This
   backs up the save-time guard rail, which only sees Claude's own
   Write/Edit saves.
7. **Plan Status lines against git:** list every `docs/*-Implementation-Plan.md`
   whose Status says Planned, Draft, Approved, "ready to build" or "not yet
   built". For each, look for a feature commit
   (`git log --oneline -i --grep=<feature name>`). If one exists, the Status is
   stale: change it to "Built — `hash` (date)" (add the passed E2E count if its
   test plan shows one), and add one line under it: "Build steps below are
   complete; kept as the original plan." Also tag, as "(superseded — now built,
   `hash`)", any other plan's claim that this feature is "not built". Leave the
   plan's reasoning untouched. A commit marked partial or "E2E pending" is not
   Built; say so in the Status. If git can't confirm either way, list it as a
   needs-Basheer finding. *(2026-10-04: 18 plans were found stale in one sweep.)*
8. **Questions waiting on people:** read the Backlog's "Waiting on people"
   list. Any line asked more than 14 days ago goes to Basheer as a
   needs-Basheer finding: "still open, or settled?". Settled → record the
   answer in its home doc and remove the line; still open → add today's
   date as "checked". Also: any paper or plan that says "awaiting",
   "pending" or "to confirm" with someone must have a line in the list; if
   it doesn't, add one. Answers given on a call change nothing in git, so
   checks 2–7 never see them. *(2026-10-16: 18 questions found marked
   open across a dozen docs, some months old.)*

## Reporting and fixing

- Show Basheer the findings in **plain language**, one line each: what's
  wrong and the proposed fix. Group them: fix now, or needs Basheer's
  decision.
- **Every fix is shown as an exact before → after table** (where, before,
  after) **before anything is changed**, so the approval covers text Basheer
  has actually seen. This includes memory notes, which git can't show later.
  *(2026-09-24: 8 fixes were applied after an outline-only approval.)*
- **One approval for the whole batch**, then apply the fixes. The commit
  follows the normal rule: show the file list and message, then wait for a
  separate yes. Fixes may ride along in the next commit if Basheer prefers.
- Never rewrite history: Progress-Archive, Process-Rules-History, and dated
  records stay as written. Fix the *pointers* in living docs instead.

## Log (always, even when nothing is found)

Append one line to `docs/Doc-Integrity-Sweep-Log.md`:

`- YYYY-MM-DD | found N | fixed N | deferred N | broken links TOTAL | slice: <what was covered> | <one-line summary>`

The session-start hook reads the date on the last line to decide when the
next sweep is due. A skipped log line means the reminder keeps firing.

## Frequency

Moved here word for word from CLAUDE.md on 2026-11-29
(`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M3):
- **Documentation tidy-up, every alternate day:** counted from the last
  tidy-up, not tied to any other task. When the SessionStart hook says
  it's due, load the `doc-integrity-sweep` skill and offer to run it.
  *(2026-09-24, 2026-10-07, 2026-10-15)*

Every alternate day (Basheer, 2026-10-07; was daily), counted from the
last sweep on its own (Basheer, 2026-10-15; was tied to the UAT
data-quality check, which is now paused). Set in
`.claude/hooks/session-start.sh` section 2c: due when `SWEEP_EVERY_DAYS`
(2) have passed since the last sweep-log line. Further cuts proposed, and **Basheer decides each change**:
- after 14 days, if the last 5 sweeps each found ≤1 real issue → every 3 days
- after 2 more quiet weeks → weekly
