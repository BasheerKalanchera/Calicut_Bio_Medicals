#!/bin/sh
# Per-message reminder (UserPromptSubmit), 2026-10-14. Rules at the top of
# CLAUDE.md get buried in long sessions; this puts the most-repeated slips
# (Process-Improvements P1, P3) next to every message. Plain print, no
# Python, so it adds no noticeable delay. Keep it short or it gets skimmed.
cat <<'EOF'
Reply checklist (P1, P3): (1) Numbers and counts: count with a tool first, or say "estimate, not counted". (2) Every figure, name or example says where it came from (Dev query + date, file, Basheer, or made-up). Quarters: run scripts/quarter.py. (3) Before saying what code, a test or a screen does, read it. (4) Plain language first, then the technical part. (5) Asking to touch UAT: name the exact script and ask only that one question.
EOF
# Session start by command (Basheer, 2026-10-16, P83): show that session's
# handover note the moment /plan-and-chore or /build-and-test is typed.
# /build (parallel Build session, 2026-10-17) keeps its note in its
# worktree, .claude/worktrees/build (found via git's common dir, so this
# works from either folder); before the worktree exists, the main copy.
D=${CLAUDE_PROJECT_DIR:-.}/.claude
M=$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)/../.claude
N=$M/worktrees/build/.claude/session-handover-build-parallel.md
[ -f "$N" ] || N=$M/session-handover-build-parallel.md
# Git Bash used to turn "/plan-and-chore" into "C:/Program Files/Git/plan-and-chore"
# (every PC/BT/B start until 27 Nov 2026), so the note never showed: strip that
# prefix and the space after "prompt": before matching.
IN=$(cat | sed -e 's|"prompt": *"[A-Za-z]:/Program Files/Git/|"prompt":"/|' -e 's|"prompt": *"|"prompt":"|')
# Hook output above about 10,000 characters reaches Claude only as a preview
# (/doctor, 29 Nov 2026), so a big note gets a read-it-yourself line first.
# Bytes, not characters: a little early with symbols like "→", never late.
show_note() {
  [ -f "$1" ] || return 0
  c=$(wc -c < "$1")
  [ "$c" -gt 9000 ] && echo "NOTE TOO BIG FOR HOOK OUTPUT: $1 is $c characters — read it in full now with the Read tool." && echo
  cat "$1"
}
# /plan-and-chore's note is shown by sessions.py (2026-12-07): two Plan & Chore
# sessions can run at once and each number has its own note, so the number
# must be known first (docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md).
case "$IN" in
  *'"prompt":"/build-and-test'*) echo; show_note "$D/session-handover-build.md" ;;
  *'"prompt":"/build"'*|*'"prompt":"/build '*) echo; show_note "$N" ;;
esac
exit 0
