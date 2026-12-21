---
name: cabio-db-and-scripting
description: Cabio Sales OS checklist for raw SQL against the Dev or UAT database (especially RLS-protected tables), writing, applying or committing any Alembic migration (especially one that deletes/retires/bulk-updates rows), analysing exported data for a migration or cutover, writing a one-off Python or PowerShell script, diagnosing a repeated failure, or explaining why a local git branch is behind its remote, or running the alternate-day UAT data-quality check. Load before any of these tasks.
---

# Cabio — database, migration, scripting and git checklist

Origins of each rule: `docs/Process-Rules-History.md` (grep the date tag).

## Raw SQL against RLS-protected tables *(2026-09-22)*
- Set **all three** session settings in the same transaction before querying:
  `app.current_user_id`, `app.current_role_id`, `app.current_sbu_id` — never
  just one or two.
- Verify with `SELECT cabio_app_role_name(), cabio_app_uid(), cabio_app_sbu_id()`
  — all three must return the expected value, not NULL — before trusting any
  result. A missing setting silently returns zero or too few rows, with no error.
- For full visibility, impersonate an Admin/GM user (their id and role id; the
  SBU setting then doesn't restrict them but set it anyway). To see what a
  tier-restricted user sees, use that user's own id/role/SBU.
- Run it read-only (`SET TRANSACTION READ ONLY`) unless a write was approved.
- UAT: ask Basheer first, even read-only; the question names the script or
  query, or the UAT guard (`.claude/hooks/uat_guard.py`, 15 Dec) refuses it.
- **UAT connects through Supabase's transaction pooler (port 6543; Dev uses
  5432).** Each transaction may land on a different server connection, so
  session-level settings (`SET`, `set_config(..., false)`, autocommit) can be
  missing for later statements, or linger for other clients. Run the whole
  script in **one** read-only transaction with transaction-local settings
  (`set_config(..., true)` / `SET LOCAL`), re-check them before writing any
  result, then roll back. Pattern: `scripts/uat_data_quality_check.py`.
  *(2026-10-01: a UAT run reported 28 rows, then an empty list for the same
  rows.)*

## Every migration — completion checklist *(2026-09-23)*
A migration isn't done when the file is written. Right after `alembic upgrade`
on Dev, before any other work:
- Regenerate `docs/Physical-Schema.sql` with `scripts/regen_physical_schema.ps1`
  (the script starts Docker Desktop if it isn't running) — never a raw `pg_dump --schema-only`. Check
  the diff is only the new migration's objects.
- Record the apply explicitly, with the real value: "applied to Dev,
  `alembic current` = `00NN (head)`" in the commit message or the handover
  note. Never leave a "not yet applied" note as the last word.
- Run the full backend `pytest` (not just the touched domain) before the
  migration/model commit, and put the pass count in its message — a new
  table or relationship changes the counts in `tests/test_persistence.py`.
  *(2026-10-06)*
- Commit the migration and the regenerated schema together, or the schema in
  the very next commit. A migration written but not yet applied goes in
  `.claude/session-handover-build.md` as an open item until it is.
- UAT is a separate apply with its own approval — record it separately.
- Any migration (not only one that drops tables): say upfront, in the
  plan's approval request, that Basheer will run `alembic upgrade head`
  himself, and give him the full-path `! …` command — the auto-mode
  classifier blocks Claude's own run of it on the shared Dev DB.
  *(2026-09-27, 2026-10-09: blocked again for a policy-only migration)*
  Copy this command exactly; never compose one from memory:
  `! cmd //c "cd /d C:\Users\Basheer\GitHub\Calicut_Bio_Medicals\backend && .venv\Scripts\alembic.exe upgrade head"`
  (`current` in place of `upgrade head` to check). Alembic must run from
  `backend/`: `alembic.ini` names its scripts folder relatively and
  `app/core/config.py` reads `.env` from the current folder, so a
  full-path `alembic.exe -c …` from elsewhere fails. `cmd //c` changes
  folder only inside that one command; the `!` prompt is Git Bash, which
  turns a single `/c` into a path and leaves cmd idle. Test any changed
  command with the same text Basheer will paste. *(2026-10-22: a
  hand-written command failed three times in one day)*

## Migrations that delete, retire or bulk-update rows *(2026-09-21)*
- Query `pg_constraint` for every table with a foreign key into the one being
  touched — never rely on a hand-assembled list of "tables I know reference this."

## Data analysis for a migration or cutover *(2026-09-21)*
- Before investing time in one environment's export, do a cheap check that the
  *target* environment (where it runs first) matches it. Never assume Dev
  mirrors UAT or vice versa.
- UAT's schema deliberately lags `main` (see Backlog "main → UAT promotion").
  If a table, column or feature looks missing on UAT, compare against
  `backend/alembic/versions/` before calling it a bug. *(2026-08-31)*

## Scripts
- Before writing a query or script, look up every table name, column name and
  allowed value in `docs/Physical-Schema.sql` — never guess. *(2026-10-06)*
- Throwaway scripts (one-off data matching, migration generators) go in the
  session scratchpad directory — never inside the repo (e.g. `.claude/scratch/`).
  Check the path before the first write. *(2026-09-21)*
- Exception: a script that was used to load data in Dev, for an approved
  plan, that needs to be run in UAT, is saved into the `scripts/` folder and
  committed the same day. It is not left in the scratchpad. It is removed only
  once the changes reach UAT. *(2026-11-27)*
- PowerShell 5.1: when capturing a native command's output with `2>&1` into a
  variable under `$ErrorActionPreference = "Stop"`, the first stderr line aborts
  the script before its own error checks run. Toggle to `"Continue"` around that
  call. *(2026-09-20)*
- On Basheer's machine, call `backend/.venv/Scripts/python.exe` directly; Git
  Bash venv activation mis-resolves PATH.
- Never cut off a query's or check script's output (`| head`, `| tail`). Save
  the full output to a file in the scratchpad, then read from the file — a
  discarded section means re-running against the database, and on UAT that's
  another approved connection. *(2026-09-24)*
- Text containing Windows paths (backslashes): change it with the Edit tool,
  never a script written through a Bash heredoc. Twice on 2026-09-27 the
  backslashes were collapsed on the way in, then read as escape codes: a
  script failed to run, and a `\b` became an invisible backspace in the
  handover note. After any scripted text edit, scan the changed file for
  control characters before staging. *(2026-09-27)*
- Never `cd` in a Bash command — the shell stays wherever it's left, which
  broke the project's hooks (relative paths) and a command Basheer ran.
  Use absolute paths, or run the tool with its full path. Commands given to
  Basheer to run (`! …`) use full paths too. *(2026-09-27)*
- After any scripted bulk edit (regex or search-and-replace across a
  file), search the diff for unintended matches before running tests —
  e.g. a pattern for `target_amount_lakhs=` also hit
  `vendor_target_amount_lakhs=`. *(2026-09-27)*

## UAT data-quality check (every alternate day)
Moved here word for word from CLAUDE.md on 2026-10-08. Still ask first, per
the UAT rule in CLAUDE.md.
- Moved word for word from CLAUDE.md on 2026-11-29
  (`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M3):
  **UAT data-quality check:** every alternate day, run by Claude under
  Basheer's supervision (still ask first, per the UAT rule). Steps in the `cabio-db-and-scripting` skill.
  **Paused** until the customer-level bulk next actions feature is on UAT
  and the reps have used it for about a week (Basheer, 2026-11-09; also
  paused 15 Oct–3 Nov) — reason in `.claude/dq-check-paused`.
  *(2026-09-24, 2026-10-15, 2026-11-09)*
- Run `scripts/uat_closure_date_report.py` with it (Expected Closure Dates and
  Lead-stage chance). *(2026-10-01)* Raw output stays in the session
  scratchpad; draft PDFs go in `C:\Backups\CabioUAT\data_consistency_reports\drafts\`
  (Basheer can't open the scratchpad), and only after he approves one does
  it move up into `C:\Backups\CabioUAT\data_consistency_reports\`.
  *(2026-10-01)* Both reports' summaries link to each section, and each
  section heading has a "Back to summary" link. *(2026-10-07)*
- Section 18 (look-alike hospitals): groups Basheer confirms as different places go
  into `scripts/uat_lookalike_hospitals_reviewed.json`, so they drop out of the
  open count. *(2026-10-09)* Since 2026-10-25 it lists look-alike pairs,
  not groups, and leaves out branches that name different places; the
  report shows the new pairs in full and the older ones at the end
  (Basheer). *(2026-10-25)*
- Section 19 (marketing leads waiting for a decision): the report gets a
  leads section from 1 Nov, laid out like the 25 Oct usage PDF
  (`Marketing-Leads-Usage-2026-10-25.pdf`) plus the waiting leads by name.
  *(2026-10-25)*

## Diagnosing failures
- When something fails repeatedly for an unclear reason, isolate the variable
  with a small, fast diagnostic before retrying the big, slow operation.
  *(2026-09-20)*
- Before claiming a capability is missing (a library, a tool), check what's
  actually available, including skills and tools outside the project's own
  runtime. *(2026-09-20)*

## Git branch behind its remote *(2026-09-21)*
- Pull the actual commit list and authorship for the gap immediately
  (`git log local..origin/branch`), and lead with the concrete cause, not a
  general explanation of how git branches work.
