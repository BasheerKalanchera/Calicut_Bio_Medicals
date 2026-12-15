#!/bin/sh
# Word check (2026-12-15, rule cut-down step 3): refuse a doc or code save that
# adds the word "deal" (say "Opportunity"). See word_guard.py, which logs each
# refusal to guard.log. Fast path: a save whose text never has the word skips
# Python. Fails open. A refusal is signalled by exit 2 + stderr.
input=$(cat)
case "$input" in
  *[Dd][Ee][Aa][Ll]*) ;;
  *) exit 0 ;;
esac
dir="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/.claude/hooks"
out=$(printf '%s' "$input" | python -I -X utf8 "$dir/word_guard.py" 2>/dev/null) || exit 0
[ -z "$out" ] && exit 0
printf '%s\n' "$out" | sed -n 's/.*"permissionDecisionReason": *"\(.*\)".*/\1/p' | sed 's/\\"/"/g' >&2
exit 2
