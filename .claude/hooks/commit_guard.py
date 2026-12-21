"""Commit guard (PreToolUse: Bash, PowerShell). 2026-12-21.

Rule cut-down step 4, rule 40 (docs/Rule-Cut-Down-Implementation-Plan.md,
Basheer 21 Dec: "Yes. Go ahead"): "every commit needs its own explicit
approval, shown first" was a written rule, broken 23 Sep (fbf631f, 36385f2:
committed off a "go ahead" to a plan that only mentioned committing). This
check replaces most of the text.

Refuses a `git commit` unless Basheer's last typed message starts with an
approval word (yes, go ahead, ok...) AND Claude's reply just before it shows
the commit message's first line. A yes to a plan that only mentions
committing is not enough, because the plan does not contain the message.

The message is read from a here-document, a PowerShell here-string, -m, or
-F <file>. If no message can be read (--amend --no-edit), only the yes is
required.

Not caught: a file list shown wrongly (that part stays as a CLAUDE.md line).
Fails open: any error lets the commit through. Refusals go to guard.log.
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shell_guard import (  # noqa: E402
    FILE_FLAG_RE, GIT_COMMIT_SEG_RE, HEREDOC_RE, HERESTRING_RE, MSG_RE,
    expand_python_vars, run_segments)
from uat_guard import STRIP_RE, YES_RE, last_exchange  # noqa: E402

HERESTRING_BODY_RE = re.compile(r"@(['\"])\r?\n(.*?)\r?\n\1@", re.S)
# Commit-only yes (Basheer 21 Dec: "Commit + push" was refused). The whole
# reply must be commit/push words, so "Commit message needs a change" is not a yes.
# The UAT guard's YES_RE is left as it is.
COMMIT_YES_RE = re.compile(
    r"^\W*(commit|push)(\s*(\+|&|,|and)?\s*(commit|push|it|now|please))*[\s.!]*$", re.I)

REASON = ("Commit refused by the commit guard (rule 40, 21 Dec): Basheer's last message must be a yes, "
          "and your reply just before it must show this commit's file list and full message%s. "
          "Show them as their own step, nothing staged, and wait for his yes to that.")


def norm(text: str) -> str:
    return " ".join(text.split()).lower()


def commits(cmd: str) -> bool:
    return any(GIT_COMMIT_SEG_RE.search(s) for s in run_segments(expand_python_vars(cmd)))


def subject(cmd: str, cwd: str) -> str:
    """First non-empty line of the commit message, or "" if none can be read."""
    texts = [b for _, _, b in HEREDOC_RE.findall(cmd)]
    texts += [b for _, b in HERESTRING_BODY_RE.findall(cmd)]
    for m in MSG_RE.findall(cmd):
        body = m[1:-1]
        if not body.lstrip().startswith("$("):
            texts.append(body)
    for name in FILE_FLAG_RE.findall(cmd):
        p = Path(name) if Path(name).is_absolute() else Path(cwd) / name
        if p.is_file():
            texts.append(p.read_text(encoding="utf-8", errors="replace"))
    for text in texts:
        for line in text.splitlines():
            if line.strip():
                return line.strip()
    return ""


def approved(transcript: str, first_line: str) -> bool:
    typed, before = last_exchange(transcript)
    typed = STRIP_RE.sub(" ", typed).strip()
    if not (YES_RE.match(typed) or COMMIT_YES_RE.match(typed)):
        return False
    return not first_line or norm(first_line) in norm(before)


def log(cmd: str):
    try:
        with open(os.path.join(HERE, "guard.log"), "a", encoding="utf-8") as fh:
            fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} commit-guard deny | "
                     f"{cmd.replace(chr(10), ' ')[:300]}\n")
    except OSError:
        pass


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if not commits(cmd):
        return
    transcript = data.get("transcript_path") or ""
    if not transcript or not os.path.isfile(transcript):
        return  # fail open: nothing to check against
    first_line = subject(cmd, data.get("cwd") or ".")
    if approved(transcript, first_line):
        return
    log(cmd)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": REASON % (f' (first line: "{first_line}")' if first_line else ""),
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
