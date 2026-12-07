#!/usr/bin/env sh
# SessionStart hook (wired in .claude/settings.json). Output is shown to
# Claude at the start of every session. Keep it short: Claude Code truncates
# large hook output to a ~2 KB preview.

# One handover note per session type (Basheer, 2026-10-16, P83). The
# every-message hook (reply-checklist.sh) shows the right one when
# /plan-and-chore or /build-and-test is typed; block 2 re-shows it after a
# context summary.
HP=.claude/session-handover-plan.md
HB=.claude/session-handover-build.md
# Parallel Build session (/build, 2026-10-17) keeps its note in its
# worktree (found via git's common dir); before that exists, the main copy.
MC=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)/../.claude
HBP=$MC/worktrees/build/.claude/session-handover-build-parallel.md
[ -f "$HBP" ] || HBP=$MC/session-handover-build-parallel.md
OLD=.claude/session-handover.md
INPUT=$(cat)

# Chore reminders (UAT backup, data-quality check, tidy-up, Harness review)
# moved to .claude/tools/due_today.sh on 2026-12-04; Plan & Chore runs it in
# its first reply, so Build & Test and Build never see them.

# 1. Old single handover note reappeared (e.g. a session started before the
#    2026-10-16 split wrote to it).
if [ -f "$OLD" ]; then
  echo "!!! WARNING: $OLD exists again. It was split into $HP and $HB on 2026-10-16. Move anything current into the matching note, delete $OLD, and tell Basheer. !!!"
  echo
fi

# 2. Handover size alarms. After a context summary ("source":"compact"),
#    re-show this session's note: the first /plan-and-chore,
#    /build-and-test or /build in the transcript says which; if none,
#    show all. On a fresh start nothing is shown yet (the command isn't typed).
#    (/test retired 2026-11-27.)
for f in "$HP" .claude/session-handover-plan-[0-9]*.md "$HB" "$HBP"; do
  [ -f "$f" ] || continue
  n=$(wc -l < "$f")
  if [ "$n" -gt 75 ]; then
    echo "!!! WARNING: $f is $n lines (limit 75). Before any other work, move finished threads to docs/Progress-Archive-<year>-<month>.md per the session-start skill's handover-note rules, and tell Basheer. !!!"
    echo
  fi
done
case "$INPUT" in *'"source":"compact"'*|*'"source": "compact"'*) ;; *) exit 0 ;; esac
tp=$(printf '%s' "$INPUT" | sed -n 's/.*"transcript_path": *"\([^"]*\)".*/\1/p' | sed 's#\\\\#/#g')
kind=$(grep -o -m1 -E 'command-name>/(plan-and-chore|build-and-test|build)<' "$tp" 2>/dev/null | head -n 1)
# Hook output above about 10,000 characters reaches Claude only as a preview
# (/doctor, 29 Nov 2026), so a big note gets a read-it-yourself line first.
# Bytes, not characters: a little early with symbols like "→", never late.
show_note() {
  [ -f "$1" ] || return 0
  c=$(wc -c < "$1")
  [ "$c" -gt 9000 ] && echo "NOTE TOO BIG FOR HOOK OUTPUT: $1 is $c characters — read it in full now with the Read tool." && echo
  cat "$1"
}
# Plan & Chore: the note for this session's number (sessions.py, 2026-12-07);
# session 1's note if that can't be found.
case "$kind" in
  *plan-and-chore\<) NP=$(printf '%s' "$INPUT" | python -I -X utf8 "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/sessions.py" note 2>/dev/null); show_note "${NP:-$HP}" ;;
  *build-and-test\<) show_note "$HB" ;;
  */build\<) show_note "$HBP" ;;
  *) echo "Session type unknown (no /plan-and-chore, /build-and-test or /build found); all three notes follow."; echo; show_note "$HP"; echo; show_note "$HB"; echo; show_note "$HBP" ;;
esac
