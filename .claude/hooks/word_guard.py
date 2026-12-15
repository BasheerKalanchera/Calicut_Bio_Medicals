"""Word check on saves (PreToolUse: Write, Edit, MultiEdit). 2026-12-15.

Rule cut-down step 3 (docs/Rule-Cut-Down-Implementation-Plan.md): CLAUDE.md's
"say Opportunity, never deal" was a written rule; commit messages were already
checked by shell_guard.py. This check covers doc and code saves and replaces
the rule text.

Refuses a save only when it ADDS the word: the new text uses it more often than
the text it replaces (Edit), or than the file had before (Write). The many uses
already in the files don't block edits (Basheer, 15 Dec). Not counted:
- file names and paths that contain it (High-Priority-Deal-Flag-...md);
- the word in quotes ("deal", 'deal', `deal`) -- talking about the word itself;
- files under .claude/hooks/ (the checks and their tests name it).
Chat replies are not checked (Basheer, 15 Dec: saves only).
Fails open: any error lets the save through. Refusals go to guard.log.
"""

import json
import os
import re
import sys
from datetime import datetime

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

WORD_RE = re.compile(r"\bdeals?\b", re.I)
# A path or file name: a word joined to its neighbours by - _ / . (no spaces).
PATH_RE = re.compile(r"[\w.\-/\\]*\w[\-_/\\.]\w[\w.\-/\\]*")
QUOTED_RE = re.compile(r"""(["'`“‘])\s*deals?\s*(["'`”’])""", re.I)

REASON = (
    "Word check (rule cut-down step 3): this save adds the word "
    "'%s'. Say \"Opportunity\" (or \"Opportunities\") instead, in code, comments and docs. "
    "File names that contain the word, and the word in quotes when talking about the word "
    "itself, are fine."
)


def count(text: str) -> int:
    text = QUOTED_RE.sub(" ", text or "")
    text = PATH_RE.sub(lambda m: "" if WORD_RE.search(m.group(0).replace("-", " ").replace("_", " ")) else m.group(0), text)
    return len(WORD_RE.findall(text))


def first_word(text: str) -> str:
    m = WORD_RE.search(QUOTED_RE.sub(" ", text or ""))
    return m.group(0) if m else "deal"


def adds_word(data: dict):
    """The new text that adds the word, or None."""
    inp = data.get("tool_input") or {}
    path = str(inp.get("file_path") or "").replace("\\", "/")
    if "/.claude/hooks/" in path or path.startswith(".claude/hooks/"):
        return None
    tool = data.get("tool_name") or ""
    if tool == "Write":
        new = inp.get("content") or ""
        old = ""
        if os.path.isfile(inp.get("file_path") or ""):
            with open(inp["file_path"], encoding="utf-8", errors="replace") as fh:
                old = fh.read()
        return new if count(new) > count(old) else None
    pairs = inp.get("edits") if tool == "MultiEdit" else [inp]
    for e in pairs or []:
        new, old = e.get("new_string") or "", e.get("old_string") or ""
        if count(new) > count(old):
            return new
    return None


def log(data: dict):
    path = str((data.get("tool_input") or {}).get("file_path") or "")
    try:
        with open(os.path.join(HERE, "guard.log"), "a", encoding="utf-8") as fh:
            fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} word-guard deny | {path}\n")
    except OSError:
        pass


def main():
    data = json.loads(sys.stdin.read() or "{}")
    text = adds_word(data)
    if text is None:
        return
    log(data)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": REASON % first_word(text),
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
