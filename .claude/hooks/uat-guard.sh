#!/bin/sh
# UAT guard (2026-12-15, rule cut-down step 2): refuse anything that touches
# UAT unless Basheer just said yes to a UAT question. See uat_guard.py, which
# logs each refusal to guard.log. Fails open: if the checker errors, the
# action goes through. A refusal is signalled by exit 2 + stderr.
dir="${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}/.claude/hooks"
out=$(python -I -X utf8 "$dir/uat_guard.py" 2>/dev/null) || exit 0
[ -z "$out" ] && exit 0
printf '%s\n' "$out" | sed -n 's/.*"permissionDecisionReason": *"\(.*\)".*/\1/p' >&2
exit 2
