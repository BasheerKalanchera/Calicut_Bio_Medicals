#!/bin/sh
# Plan lock (PreToolUse, 2026-12-07, docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md
# step 4): a doc under docs/ belongs to the Plan & Chore session that edited it
# first; the other live Plan & Chore session is refused. Logic in sessions.py.
# Fast path: no live session on file, or nothing that could touch docs/, skips
# Python. Fails open: if the checker errors, the edit goes through.
root="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}"
ls "$root"/.claude/sessions/*.json >/dev/null 2>&1 || exit 0
input=$(cat)
case "$input" in
  *docs*) ;;
  *) exit 0 ;;
esac
out=$(printf '%s' "$input" | python -I -X utf8 "$root/.claude/hooks/sessions.py" guard 2>/dev/null) || exit 0
[ -n "$out" ] && printf '%s\n' "$out"
exit 0
