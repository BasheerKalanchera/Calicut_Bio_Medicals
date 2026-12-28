#!/bin/sh
# P98 (2026-11-01, rules changed 2026-11-04 and 2026-12-28): on Basheer's
# messages, tell Claude the session's time worked and message count when a
# refresh is due; after a push with a feature or fix, remind of the paperwork.
# Rule and logic in session_clock.py. Never blocks: if it can't run, stay silent.
dir="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/.claude/hooks"
python "$dir/session_clock.py" 2>/dev/null
exit 0
