#!/bin/sh
# Retired-files check (2026-12-15, rule cut-down step 4, CLAUDE.md rule 28):
# refuse any save (Write/Edit/MultiEdit) to a retired doc. Only the file being
# saved counts; a save that merely mentions the retired file is fine. Add a
# file to the list below to retire it. Tests: test_retired_files_guard.py.
# A refusal is logged to guard.log and signalled by exit 2 + stderr.
input=$(cat)
path=$(printf '%s' "$input" | tr '\r\n' '  ' | sed -n 's/.*"file_path" *: *"\([^"]*\)".*/\1/p')
case "$path" in
  *Phase1-Completion-Sprint-Plan.md)
    reason="Retired-files check: docs/Phase1-Completion-Sprint-Plan.md was retired ~12 Sep 2026 and is kept for history only. The Phase 1 build order comes from the Partial / Not started rows in docs/Signed-Requirements-to-PRD-Traceability.md; work there instead." ;;
  *) exit 0 ;;
esac
dir="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/.claude/hooks"
printf '%s retired-files deny | %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$path" >> "$dir/guard.log" 2>/dev/null
printf '%s\n' "$reason" >&2
exit 2
