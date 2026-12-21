#!/usr/bin/env sh
# Due-today chore check, Plan & Chore only (moved from session-start.sh,
# 2026-12-04). Run by the plan-and-chore skill's first reply. Prints one
# "DUE TODAY:" line per chore that is due; prints nothing if none is.
# Run from the repo root (paths below are relative to it).

DQ_LOG=/c/Backups/CabioUAT/data_consistency_reports/data_quality_log.txt

# Skipped reminders: when Basheer skips a due-today item, Claude adds the line
# "YYYY-MM-DD <key>" to $SKIP; that reminder stays quiet for the rest of the
# day, so a restart doesn't ask again (Basheer, 2026-10-16). Keys: dq-check,
# uat-backup, doc-tidy-up, harness-review.
SKIP=.claude/due-today-skipped
TODAY=$(date +%Y-%m-%d)
skipped() { grep -q "^$TODAY $1" "$SKIP" 2>/dev/null; }
skip_note() { echo "If he skips it, add the line \"$TODAY $1\" to $SKIP so a restart doesn't ask again."; }

# 2. UAT data-quality check due (every alternate day, run under Basheer's
#    supervision; scripts/uat_data_quality_check.py appends to DQ_LOG).
#    Paused while .claude/dq-check-paused exists (reason inside; Basheer,
#    2026-11-09: until customer-level bulk next actions reach UAT, plus about
#    a week of reps using it).
if [ -f .claude/dq-check-paused ] || skipped dq-check; then
  :
elif [ -f "$DQ_LOG" ] && last=$(tail -n 1 "$DQ_LOG" | cut -c1-10) && [ -n "$last" ]; then
  days=$(( ( $(date +%s) - $(date -d "$last" +%s) ) / 86400 ))
  [ "$days" -ge 2 ] && echo "DUE TODAY: UAT data-quality check (last run $last, $days days ago). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. (UAT rule) $(skip_note dq-check)" && echo
else
  echo "DUE TODAY: UAT data-quality check (no recorded run yet). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. (UAT rule) $(skip_note dq-check)"
  echo
fi

# 2b. UAT backup due (daily, run under Basheer's supervision;
#     scripts/backup_uat.ps1 writes cabio_uat_YYYY-MM-DD.dump to BK_DIR).
#     Dated from the newest dump's filename, not backup_log.txt: a failed run
#     still writes a log line but produces no dump.
BK_DIR=/c/Backups/CabioUAT/DB_Backups
last=$(ls "$BK_DIR"/cabio_uat_*.dump 2>/dev/null | sed 's#.*/cabio_uat_\([0-9-]\{10\}\).*#\1#' | sort | tail -n 1)
if skipped uat-backup; then
  :
elif [ -n "$last" ]; then
  days=$(( ( $(date +%s) - $(date -d "$last" +%s) ) / 86400 ))
  [ "$days" -ge 1 ] && echo "DUE TODAY: UAT backup (newest dump $last, $days day(s) old). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. Not even a folder listing; another session may already be doing it. Name scripts/backup_uat.ps1 in that first question (e.g. \"May I read backup_uat.ps1 and list the backup folder?\"), or the UAT guard refuses the listing and he has to answer twice (16, 20, 21 Dec). If he says yes: list the backup folder, name every file the keep-newest-14 prune will delete, and ask again before running scripts/backup_uat.ps1 (UAT rule). After the run, end the report with the new dump's exact file name for Basheer to copy to Google Drive by hand (daily offsite copy, 2026-10-12). $(skip_note uat-backup)" && echo
else
  echo "DUE TODAY: UAT backup (none found in $BK_DIR). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. (UAT rule) $(skip_note uat-backup)"
  echo
fi

# 2c. Documentation tidy-up due (weekly, Basheer 2026-12-05; every alternate
#     day from 2026-10-07): counted from the last sweep on its own, not tied
#     to any other task (Basheer, 2026-10-15). See
#     .claude/skills/doc-integrity-sweep/SKILL.md "Frequency".
SWEEP_EVERY_DAYS=7
SWEEP_LOG=docs/Doc-Integrity-Sweep-Log.md
last=$(grep -E '^- [0-9]{4}-[0-9]{2}-[0-9]{2}' "$SWEEP_LOG" 2>/dev/null | tail -n 1 | cut -c3-12)
if skipped doc-tidy-up; then
  :
elif [ -n "$last" ]; then
  days=$(( ( $(date +%s) - $(date -d "$last" +%s) ) / 86400 ))
  [ "$days" -ge "$SWEEP_EVERY_DAYS" ] && echo "DUE TODAY: documentation tidy-up (last sweep $last, $days day(s) ago). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. Load the doc-integrity-sweep skill only after he says yes. $(skip_note doc-tidy-up)" && echo
else
  echo "DUE TODAY: documentation tidy-up (none recorded yet). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. Load the doc-integrity-sweep skill only after he says yes. $(skip_note doc-tidy-up)"
  echo
fi

# 2d. Harness Engineering review due weekly (Basheer, 2026-10-21; was every
#     other day from 2026-10-15, daily from 2026-10-08). Last review is the newest "- YYYY-MM-DD" line in
#     docs/Process-Improvements.md. Steps: harness-engineering skill.
PI_LOG=docs/Process-Improvements.md
last=$(grep -E '^- [0-9]{4}-[0-9]{2}-[0-9]{2}' "$PI_LOG" 2>/dev/null | tail -n 1 | cut -c3-12)
if [ -n "$last" ] && ! skipped harness-review; then
  days=$(( ( $(date +%s) - $(date -d "$last" +%s) ) / 86400 ))
  if [ "$days" -ge 7 ]; then
    echo "DUE TODAY: Harness Engineering review, weekly (last review $last, $days day(s) ago; $PI_LOG). Put it in the 'Due today' list in your first reply and wait for Basheer's answer; run nothing for it until he says yes. Load the harness-engineering skill only after he says yes. $(skip_note harness-review)" && echo
  fi
fi
