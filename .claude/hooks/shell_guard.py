"""Shell guard rail (PreToolUse, Bash + PowerShell tools). 2026-10-03.

Two repeat mistakes, each now refused instead of written up again
(CLAUDE.md: a repeat gets a structural fix):

1. Scripted edits to code files. A shell/python one-off that patched a
   source file turned the two characters `\\n` into a real line break
   (2026-09-27, 2026-10-01), breaking the code. Refuses a command that
   names a code file under backend/ or sales-os-app/ (.py .ts .tsx .js .jsx)
   together with a write: sed -i, perl -i, a `>`/`>>` redirect or `tee`
   into it, or python `write_text`/`open(..., "w"/"a")`. Use the Edit/Write
   tools instead. Docs, scratchpad files and git commands are unaffected.

2. "deal" in commit messages. CLAUDE.md says "Opportunity", never "deal"
   (2026-10-01); commit messages kept using it. Refuses `git commit` whose
   message (-m text, or the -F file) contains the word deal/deals.

3. Inline edit scripts (P77, 2026-10-19). Edit scripts typed into the
   command line (python heredocs, `python -c`) kept being used on docs,
   skills and hooks, and failed ("unexpected EOF", 6 times by 2026-10-19).
   Refuses inline python that writes a file (write_text, open(..., "w"/"a"),
   ...) and `sed -i` / `perl -i` on anything outside the Temp folder (the
   scratchpad lives there). A saved script file run with python is fine;
   so is printing and redirecting with `>`.

4. UTF-8 in isolated Python (P72, 2026-10-19). `python -I` ignores every
   PYTHON* variable, so the settings.json UTF-8 env block never reached
   those runs and printing ₹ or → failed. Adds `-X utf8` (which `-I` keeps)
   by rewriting the command rather than refusing it.

   Gap closed 2026-11-01 (weekly review): python named through a shell
   variable (`P=.../python.exe; $P -I -X utf8 - "$F" <<'EOF'`, 28 Oct
   archive edit) never showed the word "python", so it went through. Simple
   NAME=value assignments are now expanded before the check.

5. Docs batch before the code review (P102, 2026-11-01). Twice code went
   unreviewed while docs were committed (28 Oct late commits; 31 Oct docs
   batch before the review). On a `git commit` whose staged files are all
   under docs/ or .claude/, adds a reminder for Claude -- never a block:
   the docs batch goes in after the pre-E2E review of any code fix that
   deserves one ("Batch docs-only commits" in the plan-and-chore and build
   skills, 2026-10-31; moved from CLAUDE.md 2026-12-14). Whether
   a fix deserves a review is Claude's judgement, not the tool's.

6. Code review on multi-step builds (P102, 2026-12-05 weekly review).
   Later plan steps were built on unreviewed code (28 Oct, 31 Oct, 2 Dec).
   On a `git commit` with any staged file under backend/ or sales-os-app/,
   adds a reminder for Claude -- never a block: if a later step builds on
   this commit, propose /code-review before that step and record "Reviewed
   up to <commit>" in the plan's progress table. In practice only Build and
   Build & Test commit app code, so only they see it.
   Repaired 2026-12-21 (weekly review): since check 7 (14 Dec) files are
   staged in the same command as the commit, so before the command ran
   nothing was staged and checks 5 and 6 never fired (0 reminders on 16 Dec
   against 18 app-code commits). The files named by that command's
   `git add` / `stage_docs.py`, `commit -a` and `commit -- <paths>` now
   count too. Also reminds on `git merge <branch>` and `git push` when the
   commits they move touch app code (the 14 Dec slip was a merge).

7. Staging only with the commit (Process-Improvements review item 1,
   Basheer 2026-12-14). On 12 Dec Plan & Chore 2 staged its docs while
   showing Basheer the file list and message; Build & Test's commit took
   them in first. Refuses a command that stages (`git add`, `git stage`,
   `git update-index`, or `stage_docs.py` without `--dry-run`) unless the
   same command also runs `git commit`. So files are staged only after
   Basheer's yes, together with the commit. Only commands actually run
   count: text in heredocs, -m messages and here-strings is ignored.

Reads the hook JSON on stdin; prints a "deny" decision, an "updatedInput"
rewrite and/or "additionalContext" reminder, or nothing. Fails open: the sh wrapper lets the command through if
this script errors.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

CODE_FILE = r"(?:backend|sales-os-app)/[\w./-]*\.(?:py|tsx?|jsx?)\b"
CODE_RE = re.compile(CODE_FILE)
WRITE_RES = [
    re.compile(r"\bsed\b[^|;&\n]*\s-i"),
    re.compile(r"\bperl\b[^|;&\n]*\s-[a-z]*i"),
    re.compile(r">>?\s*['\"]?[^\s'\"]*" + CODE_FILE),
    re.compile(r"\btee\b[^|;&\n]*" + CODE_FILE),
    re.compile(r"\.write_text\(|\bopen\([^)]*,\s*['\"][wa]"),
    re.compile(r"\b(?:Set-Content|Out-File|Add-Content)\b", re.I),
]
COMMIT_RE = re.compile(r"\bgit\b(?:\s+-C\s+\S+)?\s+commit\b")
DEAL_RE = re.compile(r"\bdeals?\b", re.I)
FILE_FLAG_RE = re.compile(r"(?:-F|--file)[ =]['\"]?([^\s'\"-][^\s'\"]*)")
MSG_RE = re.compile(r"(?:-m|--message)[ =](\"(?:\\.|[^\"\\])*\"|'[^']*')")
HEREDOC_RE = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1[^\n]*\n(.*?)\n[ \t]*\2[ \t]*(?=\n|$)", re.S)
PY = r"\bpython(?:3(?:\.\d+)?)?(?:\.exe)?['\"]?"
INLINE_PY_RE = re.compile(PY + r"(?:\s+-[A-Za-z]+(?:\s+utf8)?)*?\s+(?:-c\b|-(?=\s|$)|<<)")
PY_WRITE_RE = re.compile(
    r"\.write_(?:text|bytes)\(|\bopen\([^)]*,\s*(?:mode\s*=\s*)?['\"][wax]"
    r"|\.open\(\s*(?:mode\s*=\s*)?['\"][wax]|\bshutil\.(?:copy\w*|move)\(|\bos\.(?:replace|rename)\(")
INPLACE_RE = re.compile(r"\b(?:sed|perl)\b[^|;&\n]*\s-[a-zA-Z]*i")
TEMP_RE = re.compile(r"AppData[\\/]+Local[\\/]+Temp|\$TEMP\b|\$env:TEMP\b", re.I)
# Only python run as a command: at the start of a line or after ; & | ( ,
# optionally behind VAR=value prefixes and a path. A mention inside a quoted
# argument (grep "python -I", a -m message) does not match.
ISOLATED_PY_RE = re.compile(
    r"(?m)((?:^|[;&|(])\s*(?:[A-Za-z_]\w*=\S*\s+)*['\"]?[^\s'\";&|()]*?" + PY
    + r"(?:\s+-[A-HJ-Za-z]+)*\s+-I)\b(?!\s+-X\s*utf8)")


def scripted_code_edit(cmd: str) -> bool:
    if not CODE_RE.search(cmd.replace("\\", "/")):
        return False
    norm = cmd.replace("\\", "/")
    return any(r.search(norm) for r in WRITE_RES)


def commit_says_deal(cmd: str, cwd: str) -> bool:
    """Checks only the message (-m text, heredoc, -F file), not file paths:
    committing e.g. Opportunity-Edit-Via-Deal-Page-Hotfix-Plan.md is fine."""
    if not COMMIT_RE.search(cmd):
        return False
    text = "\n".join(MSG_RE.findall(cmd) + [b for _, _, b in HEREDOC_RE.findall(cmd)])
    for name in FILE_FLAG_RE.findall(cmd):
        p = Path(name) if Path(name).is_absolute() else Path(cwd) / name
        if p.is_file():
            text += "\n" + p.read_text(encoding="utf-8", errors="replace")
    return bool(DEAL_RE.search(text))


ASSIGN_RE = re.compile(r"(?:^|[;&|\n])\s*([A-Za-z_]\w*)=(\"[^\"]*\"|'[^']*'|[^\s;&|]+)")


def expand_python_vars(cmd: str) -> str:
    """Replaces $NAME / ${NAME} with `python` when NAME=... names a python
    program in the same command (the 28 Oct gap)."""
    for name, value in ASSIGN_RE.findall(cmd):
        if re.search(PY, value.strip("\"'").replace("\\", "/").rsplit("/", 1)[-1]):
            cmd = re.sub(r"\$\{?" + name + r"\b\}?", "python", cmd)
    return cmd


def inline_edit_script(cmd: str) -> bool:
    if INLINE_PY_RE.search(expand_python_vars(cmd)) and PY_WRITE_RE.search(cmd):
        return True
    # Text only mentioned -- a heredoc body (e.g. `cat >> doc <<EOF`) or a
    # -m commit message -- is not a sed/perl command being run.
    run = MSG_RE.sub("", HEREDOC_RE.sub("", cmd))
    return bool(INPLACE_RE.search(run)) and not TEMP_RE.search(run)


HERESTRING_RE = re.compile(r"@(['\"])\r?\n.*?\r?\n\1@", re.S)
SEGMENT_SPLIT_RE = re.compile(r"[;&|()\n]")
GIT_SUB = r"^['\"]?[^\s'\"]*\bgit(?:\.exe)?['\"]?(?:\s+-C\s+(?:\"[^\"]+\"|'[^']+'|\S+))?\s+"
GIT_STAGE_RE = re.compile(GIT_SUB + r"(?:add|stage|update-index)\b")
GIT_COMMIT_SEG_RE = re.compile(GIT_SUB + r"commit\b")
# Python may be named by a shell variable (`$P`, `${PY}`): the 19 Dec slip, P122.
STAGE_DOCS_RE = re.compile(r"^(?:['\"]?(?:[^\s'\"]*python[^\s'\"]*|\$\{?\w+\}?)['\"]?(?:\s+-\S+(?:\s+utf8)?)*\s+)?['\"]?[^\s'\"]*stage_docs\.py\b")


def run_segments(cmd: str) -> list:
    """The commands actually run: heredoc bodies, -m messages and
    PowerShell here-strings removed, split at ; & | ( ) and line breaks."""
    run = MSG_RE.sub("", HEREDOC_RE.sub("", HERESTRING_RE.sub("", cmd)))
    return [s.strip() for s in SEGMENT_SPLIT_RE.split(run) if s.strip()]


def stages_without_commit(cmd: str) -> bool:
    segs = run_segments(expand_python_vars(cmd))
    stages = any(GIT_STAGE_RE.search(s) or (STAGE_DOCS_RE.search(s) and "--dry-run" not in s)
                 for s in segs)
    return stages and not any(GIT_COMMIT_SEG_RE.search(s) for s in segs)


GIT_C_RE = re.compile(r"\bgit\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)\s+commit\b")
DOCS_BATCH_NOTE = (
    "P102 reminder: this is a docs-only commit. Before it goes in, check whether any code fix "
    "since the last pre-E2E review deserves one; if so, the review and its fixes come first and "
    "the docs batch after (\"Batch docs-only commits\" in the plan-and-chore and build skills, "
    "2026-10-31). If you need to "
    "pause, say so to Basheer before committing.")


CODE_COMMIT_NOTE = (
    "P102 reminder: this commit includes app code. If a later step of the plan will build on it, "
    "propose /code-review on the commits since the last review before starting that next step, and "
    "write \"Reviewed up to <commit>\" in the plan's progress table. A single fix whose pre-E2E "
    "review is already due needs nothing extra.")


MOVE_NOTE = (
    "P102 reminder: this merge or push moves app code on. If any app-code commit in it has not "
    "had /code-review yet, say so to Basheer and propose the review before the next step "
    "(E2E, merge or docs batch).")


GIT_C_ANY_RE = re.compile(r"\bgit\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)")
CD_RE = re.compile(r"\bcd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|()]+)")
GIT_MERGE_SEG_RE = re.compile(GIT_SUB + r"merge\b")
GIT_PUSH_SEG_RE = re.compile(GIT_SUB + r"push\b")
ALL_FLAGS = {"-A", "--all", "-u", "--update"}


def git_dir(cmd: str, cwd: str) -> str:
    """Where the git commands run: `git -C <dir>`, else the first `cd <dir>`, else cwd."""
    m = GIT_C_ANY_RE.search(cmd) or CD_RE.search(cmd)
    return m.group(1).strip("\"'") if m else cwd


def git_lines(where: str, *args: str) -> list:
    try:
        out = subprocess.run(["git", "-C", where, *args],
                             capture_output=True, text=True, timeout=5, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [f.strip() for f in out.splitlines() if f.strip()]


def changed_files(where: str) -> list:
    """Every changed or new file (for `git add .`, `-A`, `-u`)."""
    return (git_lines(where, "diff", "--name-only", "HEAD")
            + git_lines(where, "ls-files", "--others", "--exclude-standard"))


def args_after(seg: str, m) -> list:
    return [a.strip("\"'").replace("\\", "/") for a in seg[m.end():].split()]


def committed_files(cmd: str, cwd: str) -> list:
    """Files this `git commit` will take in: already staged, plus those the
    same command stages (check 7 makes staging and commit one command since
    14 Dec, so before it runs nothing is staged yet; reminder fix, 21 Dec),
    plus `commit -a` changes and paths given after `--`."""
    segs = run_segments(cmd)
    if not any(GIT_COMMIT_SEG_RE.search(s) for s in segs):
        return []
    where = git_dir(cmd, cwd)
    files = git_lines(where, "diff", "--cached", "--name-only")
    for s in segs:
        if STAGE_DOCS_RE.search(s):
            paths = [a.replace("\\", "/") for a in s.split() if "/" in a.replace("\\", "/")
                     and "stage_docs.py" not in a and "python" not in a]
            files += paths or ["docs/"]
            continue
        m = GIT_STAGE_RE.search(s)
        if m:
            args = args_after(s, m)
            paths = [a for a in args if not a.startswith("-")]
            if not paths or "." in paths or ALL_FLAGS & set(args):
                files += changed_files(where)
            else:
                files += paths
            continue
        m = GIT_COMMIT_SEG_RE.search(s)
        if m:
            args = args_after(s, m)
            if any(a in ("-a", "--all") or re.fullmatch(r"-[a-zA-Z]*a[a-zA-Z]*", a) for a in args):
                files += git_lines(where, "diff", "--name-only")
            if "--" in args:
                files += args[args.index("--") + 1:]
    return files


def moving_files(cmd: str, cwd: str) -> list:
    """Files in the commits a `git merge <branch>` brings in or a `git push` sends."""
    files, where = [], None
    for s in run_segments(cmd):
        m = GIT_MERGE_SEG_RE.search(s) or GIT_PUSH_SEG_RE.search(s)
        if not m:
            continue
        where = where or git_dir(cmd, cwd)
        args = args_after(s, m)
        if GIT_MERGE_SEG_RE.search(s):
            refs = [a for a in args if not a.startswith("-")]
            if refs and "--abort" not in args:
                files += git_lines(where, "log", "HEAD.." + refs[0], "--name-only", "--format=")
        else:
            files += git_lines(where, "log", "@{u}..HEAD", "--name-only", "--format=")
    return files


def is_code(f: str) -> bool:
    return bool(re.search(r"(?:^|/)(?:backend|sales-os-app)/", f))


def docs_only_commit(staged: list) -> bool:
    return bool(staged) and all(re.search(r"(?:^|/)(?:docs|\.claude)/", f) for f in staged)


def code_commit(staged: list) -> bool:
    return any(is_code(f) for f in staged)


def add_utf8(cmd: str) -> str:
    """Adds -X utf8 to isolated python runs, leaving heredoc bodies (text
    being written, e.g. an archive entry that mentions `python -I`) as is."""
    out, pos = [], 0
    for m in HEREDOC_RE.finditer(cmd):
        body = m.start(3)
        out.append(ISOLATED_PY_RE.sub(r"\1 -X utf8", cmd[pos:body]))
        out.append(cmd[body:m.end(3)])
        pos = m.end(3)
    out.append(ISOLATED_PY_RE.sub(r"\1 -X utf8", cmd[pos:]))
    return "".join(out)


def main() -> None:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    tool_input = data.get("tool_input") or {}
    cmd = tool_input.get("command") or ""
    reason = None
    if inline_edit_script(cmd):
        reason = ("Blocked by the shell guard rail (P77): an edit script typed into the command line "
                  "(inline python that writes a file, or sed/perl -i outside the Temp folder). Use the "
                  "Edit or Write tool, or save the script as a file in the scratchpad with the Write tool "
                  "and run that file. Printing and redirecting with > is fine.")
    elif scripted_code_edit(cmd):
        reason = ("Blocked by the shell guard rail: this command writes to a code file from the shell "
                  "(scripted edits have broken code before, e.g. turning \\n into a line break). "
                  "Make the change with the Edit or Write tool instead.")
    elif commit_says_deal(cmd, data.get("cwd") or "."):
        reason = ("Blocked by the shell guard rail: the commit message says 'deal'. CLAUDE.md "
                  "terminology: say 'Opportunity'. Reword the message and commit again.")
    elif stages_without_commit(cmd):
        reason = ("Blocked by the shell guard rail (item 7, 14 Dec): this stages files without committing "
                  "them in the same command. Show Basheer the file list and commit message with nothing "
                  "staged (stage_docs.py --dry-run and git diff are fine); after his yes, stage and commit "
                  "in one command, e.g. `git add <files> && git commit -F <msg>`.")
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))
        return
    out = {"hookEventName": "PreToolUse"}
    fixed = add_utf8(cmd)
    if fixed != cmd:
        out["updatedInput"] = {**tool_input, "command": fixed}
    cwd = data.get("cwd") or "."
    staged = committed_files(cmd, cwd)
    notes = []
    if code_commit(staged):
        notes.append(CODE_COMMIT_NOTE)
    elif docs_only_commit(staged):
        notes.append(DOCS_BATCH_NOTE)
    if code_commit(moving_files(cmd, cwd)):
        notes.append(MOVE_NOTE)
    if notes:
        out["additionalContext"] = " ".join(notes)
    if len(out) > 1:
        print(json.dumps({"hookSpecificOutput": out}))


if __name__ == "__main__":
    main()
