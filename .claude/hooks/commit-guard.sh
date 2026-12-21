#!/bin/sh
# Commit guard (2026-12-21, rule cut-down step 4, rule 40): refuse a git commit
# unless Basheer just said yes to a reply that showed its message. See
# commit_guard.py, which logs each refusal to guard.log. Fails open: if the
# checker errors, the commit goes through. A refusal is signalled by exit 2 + stderr.
dir="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/.claude/hooks"
out=$(python -I -X utf8 "$dir/commit_guard.py" 2>/dev/null) || exit 0
[ -z "$out" ] && exit 0
printf '%s\n' "$out" | sed -n 's/.*"permissionDecisionReason": *"\(.*\)".*/\1/p' >&2
exit 2
