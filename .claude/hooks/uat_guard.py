"""UAT guard (PreToolUse: Bash, PowerShell, Chrome navigate). 2026-12-15.

Rule cut-down step 2 (docs/Rule-Cut-Down-Implementation-Plan.md, Basheer
14-15 Dec): "never touch UAT without asking Basheer first" was a written rule
and was broken three times (P47 8 Oct, P104 5 Nov, P119 1 Dec). This check
replaces the text.

Refuses an action that touches UAT unless Basheer's last typed message starts
with an approval word (yes, go ahead, ok, proceed...) AND Claude's reply just
before it names exactly what will be used: each script's file name, `.env.uat`
for a direct command, or the UAT web address. A yes to a reply that only
mentions UAT is not enough (Basheer, 15 Dec: "make it stricter").

Touches UAT:
- a shell command that names `.env.uat` (git commands are skipped, so a commit
  message may mention it);
- a shell command that runs a .py / .ps1 / .sh file whose text contains
  `.env.uat` (the backup script and the usage scripts read it from inside);
- a script whose file name has "uat" as a word (e.g. uat_piles_check.py, which
  imports another script that reads `.env.uat`);
- opening the UAT web address in Chrome (P104).
Files under .claude/hooks/ are never treated as UAT scripts (this guard and its
tests name `.env.uat` themselves).

Not caught (Basheer, 15 Dec): a UAT script running more than was described (P47).
Fails open: any error lets the action through. Refusals go to guard.log.
"""

import json
import os
import re
import sys
from datetime import datetime

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from session_clock import NOT_TYPED, typed_text  # noqa: E402

UAT_URL = "cabio-sales-os-uat"  # docs/Deployment-Topology.md (UAT frontend on Render)
ENV_RE = re.compile(r"\.env\.uat\b", re.I)
SCRIPT_RE = re.compile(r"""[^\s"'`<>|;&()]+\.(?:py|ps1|sh)\b""", re.I)
# A here-document: <<EOF / <<'EOF' / <<-EOF, its text, and the closing line.
HEREDOC_RE = re.compile(r"""<<-?\s*(['"]?)(\w+)\1[^\n]*\n.*?\n[ \t]*\2[ \t]*(?=\n|$)""", re.S)
UAT_NAME_RE = re.compile(r"(?:^|[_\-.])uat(?:[_\-.]|$)", re.I)
GIT_RE = re.compile(r"^\s*git\b")
SEGMENT_RE = re.compile(r"\|\||&&|[;|\n]")
READERS = {"cat", "head", "tail", "sed", "grep", "rg", "ls", "wc", "less", "more", "cp", "mv", "diff",
           "git", "echo", "printf", "type", "get-content", "select-string", "get-childitem", "stat",
           "tee"}


def drop_written_text(cmd: str) -> str:
    """Remove the text of a here-document that is only written to a file
    (`cat >> notes.md <<'EOF' ... EOF`): naming UAT there runs nothing (false
    alarm 15 Dec, archive entry). A here-document fed to python, psql, sh etc.
    is code that runs, so it is kept and checked."""
    def repl(m):
        line_start = cmd.rfind("\n", 0, m.start()) + 1
        before = SEGMENT_RE.split(cmd[line_start:m.start()])[-1].split()
        return "<<written-text" if before and before[0].lower() in READERS else m.group(0)
    return HEREDOC_RE.sub(repl, cmd)
YES_RE = re.compile(r"^\W*(yes|yeah|yep|ok|okay|go ahead|proceed|approved|sure|run it|do it|"
                    r"please do|please go ahead|carry on)\b", re.I)
STRIP_RE = re.compile(r"<(pasted_content|system-reminder)\b[^>]*>.*?</\1\b[^>]*>", re.I | re.S)

REASON = (
    "UAT guard (rule cut-down step 2): this touches UAT, and Basheer's last message is not a yes "
    "to a question naming it. Stop. In plain words tell him exactly what will run on UAT (which "
    "script or query, read-only or not, what it reads or changes), write the name this check "
    "needs in that question: %s. Ask whether to run it, and wait for his yes. Then run only that."
)


def win_path(p: str) -> str:
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    return f"{m.group(1)}:/{m.group(2)}" if m else p


def script_touches_uat(path: str, cwd: str) -> bool:
    slashed = path.replace("\\", "/")
    if ".claude/hooks/" in slashed:
        return False
    if UAT_NAME_RE.search(os.path.splitext(os.path.basename(slashed))[0]):
        return True
    candidates = [win_path(slashed)]
    if not os.path.isabs(candidates[0]):
        candidates.append(os.path.join(cwd, candidates[0]))
    for c in candidates:
        full = os.path.abspath(c)
        if os.path.normcase(os.path.dirname(full)) == os.path.normcase(HERE):
            return False
        if os.path.isfile(full):
            try:
                with open(full, encoding="utf-8", errors="replace") as fh:
                    return bool(ENV_RE.search(fh.read()))
            except OSError:
                return False
    return False


def uat_names(data: dict) -> set:
    """What this action uses to reach UAT, as names Claude's question must contain:
    the UAT web address, `.env.uat`, or the file name of each script that reaches UAT.
    Empty = the action does not touch UAT."""
    tool = data.get("tool_name") or ""
    inp = data.get("tool_input") or {}
    if "claude-in-chrome" in tool:
        return {UAT_URL} if UAT_URL in str(inp.get("url") or "").lower() else set()
    cmd = drop_written_text(str(inp.get("command") or ""))
    names = set()
    if not cmd:
        return names
    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or "."
    if not GIT_RE.match(cmd) and ENV_RE.search(cmd):
        names.add(".env.uat")
    for segment in SEGMENT_RE.split(cmd):
        words = segment.split()
        if not words or words[0].lower() in READERS:
            continue  # reading or copying a script's text is not running it
        for m in SCRIPT_RE.finditer(segment):
            if script_touches_uat(m.group(0), cwd):
                names.add(os.path.basename(m.group(0).replace("\\", "/")))
    return names


def last_exchange(transcript: str):
    """(Basheer's last typed message, Claude's text since the typed message before it)."""
    typed, between, current = "", "", ""
    with open(transcript, encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            text = typed_text(entry).strip()
            if text and not text.startswith(NOT_TYPED):
                typed, between, current = text, current, ""
                continue
            if entry.get("type") == "assistant":
                for b in (entry.get("message") or {}).get("content") or []:
                    if isinstance(b, dict) and b.get("type") == "text":
                        current += "\n" + b.get("text", "")
    return typed, between


def approved(transcript: str, names: set) -> bool:
    """Basheer's last message is a yes, and Claude's reply before it named every
    UAT script/file/address this action uses (a yes to "build the UAT check?" is
    not a yes to running backup_uat.ps1 -- Basheer, 15 Dec)."""
    typed, before = last_exchange(transcript)
    typed = STRIP_RE.sub(" ", typed).strip()
    before = before.lower()
    return bool(YES_RE.match(typed)) and all(n.lower() in before for n in names)


def log(data: dict):
    inp = data.get("tool_input") or {}
    what = str(inp.get("command") or inp.get("url") or "").replace("\n", " ")[:300]
    try:
        with open(os.path.join(HERE, "guard.log"), "a", encoding="utf-8") as fh:
            fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} uat-guard deny | {what}\n")
    except OSError:
        pass


def main():
    data = json.loads(sys.stdin.read() or "{}")
    names = uat_names(data)
    if not names:
        return
    transcript = data.get("transcript_path") or ""
    if not transcript or not os.path.isfile(transcript):
        return  # fail open: nothing to check against
    if approved(transcript, names):
        return
    log(data)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": REASON % ", ".join(sorted(names)),
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
