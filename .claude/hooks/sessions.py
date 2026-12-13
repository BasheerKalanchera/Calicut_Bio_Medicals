"""Who's running: live Plan & Chore sessions (UserPromptSubmit, SessionEnd).

docs/Parallel-Plan-and-Chore-Sessions-Implementation-Plan.md, step 1
(Basheer, 2026-12-07). Two Plan & Chore sessions ran at once on 7 Dec and both
edited the same handover note and the Explainer plan, each unaware of the other.

Each live Plan & Chore session has one file, `<main folder>/.claude/sessions/
<session_id>.json` (kind, slot, started, topic, claims, transcript). A file per
session means two hooks never write the same file at once. A session counts as
running until it ends (SessionEnd removes its file) or until its transcript has
had no new entry for 4 hours (a closed window or a crash); stale files are
removed whenever the list is read.

Step 2: each number has its own handover note — 1 keeps
`.claude/session-handover-plan.md`, 2 and up use `session-handover-plan-<n>.md`.
When /plan-and-chore is typed, this hook shows the note for the session's
number (reply-checklist.sh no longer does, so the number is known first); after
a context summary, session-start.sh asks `sessions.py note` for the path. A
session that starts as number 1 while no number 2 runs is told if note 2 still
has open lines: in one line if note 2 changed in the last 3 days, or with the
question whether to merge them if it has been unchanged for 3 days or more
(Basheer, 2026-12-07; the 3-day wait added 2026-12-10).

Numbers come from what Basheer types (Harness review, 13 Dec 2026): `./PC1`
starts or refreshes session 1 ("/plan-and-chore 1 …"), `./PC2` session 2
("/plan-and-chore 2 …"); no number means 1. Until then the first free number
was taken, and on 13 Dec Plan & Chore 2's entry was removed one second after it
registered (its transcript file did not exist yet), so session 1 took number 1
too and Plan & Chore 2 was shown session 1's note and chores. Now: an entry
whose transcript does not exist yet counts as just started (removed 4 hours
after it started); two live sessions with one number are told to ask Basheer;
a session whose number changes is told on its next message.

Hook use (reads the hook JSON on stdin; never blocks; fails silent):
  sessions.py hook   UserPromptSubmit: register this session on its first
                     message; on /plan-and-chore show its note; while another
                     Plan & Chore session is live, tell Claude its own number
                     and "Also running: ...".
                     SessionEnd: remove this session's file.
  sessions.py note   print the path of this session's note (hook JSON on stdin)
  sessions.py guard  PreToolUse plan lock (step 4; see "plan lock" below)
Command use (Claude, in its own session):
  sessions.py handover <docs/file> <to-slot>   move a claim, only when Basheer says so
  sessions.py topic <slot> <text>   set the topic shown to the other session
  sessions.py slot <old> <new>      renumber a live session by hand (cut-over)
  sessions.py drop-older <slot>     two live entries hold <slot>: remove all but the
                                    newest (only when Basheer says the older window is closed)
  sessions.py list                  print the live sessions
"""

import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inbox import STORED_RE, find_session, main_folder, session_of  # noqa: E402
from session_clock import NOT_TYPED, typed_text  # noqa: E402

KIND = "plan-and-chore"
IDLE = timedelta(hours=4)  # Basheer, 2026-12-07 (decision: longer than a lunch break, shorter than a day)
STALE = timedelta(days=3)  # Basheer, 2026-12-10: ask to merge note 2 only after 3 days unchanged
NOTE_BYTES = 9000  # same as reply-checklist.sh: hook output above ~10,000 characters is cut to a preview


def note_path(root: Path, slot) -> Path:
    name = "session-handover-plan.md" if slot in (None, 1) else f"session-handover-plan-{slot}.md"
    return root / ".claude" / name


def open_lines(path: Path) -> int:
    """Bullet lines in a note (its open items); 0 if there is no note."""
    try:
        return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.lstrip().startswith("- "))
    except OSError:
        return 0


def show_note(path: Path) -> str:
    try:
        raw = path.read_bytes()
    except OSError:
        return (f"Handover note for this session: {path} does not exist yet. Create it now, with the "
                "same heading and opening lines as .claude/session-handover-plan.md, and keep this "
                "session's items there.")
    text = raw.decode("utf-8", errors="replace")
    head = f"Handover note for this session ({path}):\n\n"
    if len(raw) > NOTE_BYTES:
        head = (f"NOTE TOO BIG FOR HOOK OUTPUT: {path} is {len(raw)} characters — read it in full now "
                "with the Read tool.\n\n") + head
    return head + text


def folder(root: Path) -> Path:
    return root / ".claude" / "sessions"


def read_all(root: Path, now=None):
    """Live entries (dicts with "id"), oldest first; removes stale files."""
    now = now or datetime.now().timestamp()
    live = []
    d = folder(root)
    if not d.is_dir():
        return live
    for path in sorted(d.glob("*.json")):
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            entry = None
        try:
            seen = os.path.getmtime(entry["transcript"])
        except (OSError, KeyError, TypeError):
            # No transcript file yet: a session that has just started (13 Dec 2026),
            # timed from when it registered.
            try:
                seen = datetime.fromisoformat(entry["started"]).timestamp()
            except (KeyError, TypeError, ValueError):
                seen = None
        if seen is None or now - seen > IDLE.total_seconds():
            try:
                path.unlink()
            except OSError:
                pass
            continue
        entry["id"] = path.stem
        live.append(entry)
    return sorted(live, key=lambda e: e.get("started", ""))


def write(root: Path, session_id: str, entry: dict) -> None:
    d = folder(root)
    d.mkdir(parents=True, exist_ok=True)
    data = {k: v for k, v in entry.items() if k != "id"}
    tmp = d / f"{session_id}.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, d / f"{session_id}.json")


TYPED_ARGS_RE = re.compile(r"^\s*(?:[A-Za-z]:/Program Files/Git)?/plan-and-chore\s+(\d+)\b")
STORED_ARGS_RE = re.compile(r"<command-args>\s*(\d+)\b")


def slot_from(text: str) -> int:
    """The number typed after /plan-and-chore (./PC1, ./PC2); 1 if none."""
    text = text or ""
    m = TYPED_ARGS_RE.match(text) or (STORED_RE.match(text) and STORED_ARGS_RE.search(text))
    n = int(m.group(1)) if m else 1
    return n if n >= 1 else 1


def typed_slot(transcript: str, prompt: str) -> int:
    """Number from the session's first typed message (the start command), else this prompt."""
    try:
        with open(transcript, encoding="utf-8") as fh:
            for line in fh:
                try:
                    text = typed_text(json.loads(line)).strip()
                except (ValueError, AttributeError):
                    continue
                if text and not text.startswith(NOT_TYPED):
                    return slot_from(text)
    except OSError:
        pass
    return slot_from(prompt)


def label(slot) -> str:
    return f"Plan & Chore {slot}"


def describe(entry: dict) -> str:
    started = entry.get("started", "")
    try:
        when = datetime.fromisoformat(started)
        since = f"since {when:%H:%M}" if when.date() == datetime.now().date() else f"since {when:%d %b %H:%M}"
    except ValueError:
        since = "start time unknown"
    topic = entry.get("topic") or "topic not set"
    claims = entry.get("claims") or []
    owns = f"; owns {', '.join(claims)}" if claims else ""
    return f"{label(entry.get('slot'))}, {since}, working on: {topic}{owns}"


def on_prompt(data: dict, root: Path):
    session_id = str(data.get("session_id") or "")
    transcript = str(data.get("transcript_path") or "")
    if not session_id or not transcript:
        return show_note(note_path(root, 1)) if session_of(str(data.get("prompt") or "").strip()) == KIND else None
    entries = read_all(root)
    mine = next((e for e in entries if e["id"] == session_id), None)
    first = mine is None
    if first:
        if find_session(transcript, str(data.get("prompt") or "")) != KIND:
            return None
        slot = typed_slot(transcript, str(data.get("prompt") or ""))
        mine = {"kind": KIND, "slot": slot, "told": slot,
                "started": datetime.now().isoformat(timespec="seconds"),
                "topic": "", "claims": [], "transcript": transcript}
        write(root, session_id, mine)
        mine["id"] = session_id
    others = [e for e in entries if e["id"] != session_id]
    parts = []
    if mine.get("told", mine["slot"]) != mine["slot"]:
        parts.append(f"Your number changed: this session was {label(mine.get('told'))} and is now "
                     f"{label(mine['slot'])}. Its note is {note_path(root, mine['slot'])}. Tell Basheer "
                     "in one line at the top of this reply.")
        mine["told"] = mine["slot"]
        write(root, session_id, mine)
    twins = [e for e in others if e.get("slot") == mine["slot"]]
    if twins:
        parts.append(f"Number clash: {label(mine['slot'])} is also open in another window ("
                     + "; ".join(describe(e) for e in twins) + "). At the top of this reply, tell "
                     "Basheer and do nothing else until he answers. If he says that window is closed "
                     "(a crash or a refresh), run `python -I -X utf8 .claude/hooks/sessions.py "
                     f"drop-older {mine['slot']}`; if he opened this number twice by mistake, he closes "
                     "one window.")
    if others:
        lines = [f"Sessions (who's running): you are {label(mine['slot'])}."]
        lines += [f"Also running: {describe(e)}." for e in others]
        if not mine.get("topic"):
            lines.append(f"Your topic is not set: once the work is clear, run "
                         f"`python -I -X utf8 .claude/hooks/sessions.py topic {mine['slot']} \"<a few words>\"`.")
        if first:
            lines.append("Tell Basheer in one line which number this session is and what else is running.")
        parts.append(" ".join(lines))
    if first and mine["slot"] == 1 and not any(e.get("slot") == 2 for e in others):
        path = note_path(root, 2)
        left = open_lines(path)
        if left:
            changed = datetime.fromtimestamp(path.stat().st_mtime)
            if datetime.now() - changed >= STALE:
                parts.append(f"Leftover note: {path} has {left} open line(s), unchanged since "
                             f"{changed:%d %b}, and no Plan & Chore 2 is running. In this reply, tell "
                             "Basheer and ask whether to merge them into .claude/session-handover-plan.md "
                             "(then empty note 2) or leave them for the next Plan & Chore 2.")
            else:
                parts.append(f"Plan & Chore 2's note: {left} open line(s), last changed {changed:%d %b}. "
                             "Mention it to Basheer in one line; don't ask to merge (under 3 days old, "
                             "Basheer 2026-12-10).")
    if session_of(str(data.get("prompt") or "").strip()) == KIND:
        if mine["slot"] != 1:  # step 5: chores run once, in session 1 (Basheer, 2026-12-07)
            parts.append(f"You are {label(mine['slot'])}: skip the plan-and-chore skill's chore check "
                         "(due_today.sh: UAT backup, data-quality check, tidy-up, Harness review) and its "
                         "missed-retro check — Plan & Chore 1 does those. Your mailbox is "
                         f".claude/inbox/to-plan-and-chore-{mine['slot']}.md.")
        parts.append(show_note(note_path(root, mine["slot"])))
    return "\n\n".join(parts) or None


def note_for(data: dict, root: Path) -> Path:
    """This session's note: by its number if it is registered, else session 1's."""
    session_id = str(data.get("session_id") or "")
    mine = next((e for e in read_all(root) if e["id"] == session_id), None)
    return note_path(root, mine.get("slot") if mine else 1)


def on_end(data: dict, root: Path) -> None:
    session_id = str(data.get("session_id") or "")
    if session_id:
        try:
            (folder(root) / f"{session_id}.json").unlink()
        except OSError:
            pass


def hook() -> None:
    data, root = {}, None
    try:
        data = json.load(sys.stdin)
        root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or "."))
        if root is None:
            return
        event = data.get("hook_event_name")
        if event == "SessionEnd":
            on_end(data, root)
            return
        if event != "UserPromptSubmit":
            return
        message = on_prompt(data, root)
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        # The note must still show on /plan-and-chore if the list breaks: fall back to session 1's.
        try:
            message = (show_note(note_path(root, 1))
                       if root is not None and session_of(str(data.get("prompt") or "").strip()) == KIND else None)
        except (OSError, TypeError, AttributeError):
            return
    if message:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": message}}))


def command(args) -> int:
    root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()))
    if root is None:
        print("not inside the repo", file=sys.stderr)
        return 2
    entries = read_all(root)
    by_slot = {e.get("slot"): e for e in entries}
    if args[:1] == ["list"]:
        for e in entries:
            print(describe(e))
        if not entries:
            print("no live Plan & Chore session")
        return 0
    if args[:1] == ["topic"] and len(args) >= 3 and args[1].isdigit():
        e = by_slot.get(int(args[1]))
        if e is None:
            print(f"no live {label(args[1])}", file=sys.stderr)
            return 1
        e["topic"] = " ".join(args[2:]).strip()
        write(root, e["id"], e)
        print(describe(e))
        return 0
    if args[:1] == ["slot"] and len(args) == 3 and args[1].isdigit() and args[2].isdigit():
        old, new = int(args[1]), int(args[2])
        if old not in by_slot:
            print(f"no live {label(old)}", file=sys.stderr)
            return 1
        if new in by_slot or new < 1:
            print(f"{label(new)} is taken or not allowed", file=sys.stderr)
            return 1
        e = by_slot[old]
        e["slot"] = new
        write(root, e["id"], e)
        print(describe(e))
        return 0
    if args[:1] == ["drop-older"] and len(args) == 2 and args[1].isdigit():
        same = [e for e in entries if e.get("slot") == int(args[1])]  # oldest first
        if len(same) < 2:
            print(f"only one live {label(args[1])}: nothing to drop", file=sys.stderr)
            return 1
        for e in same[:-1]:
            try:
                (folder(root) / f"{e['id']}.json").unlink()
            except OSError:
                pass
        print(f"kept {describe(same[-1])}")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


# ---- Step 4: plan lock (Basheer, 2026-12-07) -------------------------------
# The first Plan & Chore session to edit a doc under docs/ owns it until it ends;
# the other live Plan & Chore session is refused, and told who owns it. Files
# every session appends to are never claimed. Shell writes (> / >> / tee, and
# PowerShell Set-Content / Add-Content / Out-File) count as edits; staging a
# claimed file whole (stage_docs.py --whole, git add <file>) is refused too.
NEVER_CLAIMED = re.compile(
    r"^docs/(?:Progress-Archive-[\w-]+|Backlog|Process-Improvements|Session-Retro-[\w-]+)\.md$", re.I)
REDIRECT_RE = re.compile(r"(?<![0-9&])>>?\s*(?!&)(['\"]?)([^\s'\";|&<>()]+)\1")
TEE_RE = re.compile(r"\btee\s+(?:-a\s+|--append\s+)?(['\"]?)([^\s'\";|&<>()]+)\1")
PS_WRITE_RE = re.compile(r"\b(?:Set-Content|Add-Content|Out-File)\b(?:\s+-(?:Path|FilePath|LiteralPath))?\s+"
                         r"(['\"]?)([^\s'\";|&<>()]+)\1", re.I)
WHOLE_RE = re.compile(r"stage_docs\.py\b.*?--whole\s+((?:(?!--)\S+\s*)+)")
GIT_ADD_RE = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?add\s+((?:[^;&|]\S*\s*)+)")


def repo_path(raw: str, cwd: str, root: Path):
    """Path relative to the main folder (posix), or None if outside it."""
    raw = raw.strip().strip("'\"")
    m = re.match(r"^/([a-zA-Z])/(.*)$", raw)  # Git Bash /c/Users/... form
    if m:
        raw = f"{m.group(1)}:/{m.group(2)}"
    p = Path(raw)
    if not p.is_absolute():
        p = Path(cwd or root) / p
    try:
        return Path(os.path.normpath(p)).relative_to(Path(os.path.normpath(root))).as_posix()
    except ValueError:
        try:
            return Path(os.path.normpath(p)).resolve().relative_to(root.resolve()).as_posix()
        except (ValueError, OSError):
            return None


def claimable(rel) -> bool:
    return bool(rel) and rel.lower().startswith("docs/") and not NEVER_CLAIMED.match(rel)


def shell_targets(command: str):
    """(files written, files staged whole) named in a shell command."""
    written = [m.group(2) for rx in (REDIRECT_RE, TEE_RE, PS_WRITE_RE) for m in rx.finditer(command)]
    staged = []
    for rx in (WHOLE_RE, GIT_ADD_RE):
        for m in rx.finditer(command):
            staged += [a for a in m.group(1).split() if not a.startswith("-")]
    return [w for w in written if w != "/dev/null" and not w.startswith("$")], staged


def owner_of(rel: str, entries, me: str):
    for e in entries:
        if e["id"] != me and any(c.lower() == rel.lower() for c in e.get("claims") or []):
            return e
    return None


def deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))


def refusal(rel: str, owner: dict, mine: dict, doing: str) -> str:
    return (f"Plan lock: {rel} belongs to {describe(owner)}. This session ({label(mine['slot'])}) may not "
            f"{doing} it. Tell Basheer which session owns it and what you wanted to change. Only if he "
            f"says to hand it over, run `python -I -X utf8 .claude/hooks/sessions.py handover {rel} "
            f"{mine['slot']}` and try again.")


def guard() -> None:
    """PreToolUse on Write/Edit/MultiEdit and Bash/PowerShell. Fails open."""
    try:
        data = json.load(sys.stdin)
        root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or "."))
        if root is None:
            return
        entries = read_all(root)
        me = str(data.get("session_id") or "")
        mine = next((e for e in entries if e["id"] == me), None)
        if mine is None:
            return  # not a live Plan & Chore session: no lock
        tool = data.get("tool_name")
        tin = data.get("tool_input") or {}
        cwd = str(data.get("cwd") or root)
        if tool in ("Write", "Edit", "MultiEdit"):
            written, staged = [str(tin.get("file_path") or "")], []
        elif tool in ("Bash", "PowerShell"):
            written, staged = shell_targets(str(tin.get("command") or ""))
        else:
            return
        for raw, doing in [(w, "change") for w in written] + [(s, "stage") for s in staged]:
            rel = repo_path(raw, cwd, root)
            if not claimable(rel):
                continue
            owner = owner_of(rel, entries, me)
            if owner:
                deny(refusal(rel, owner, mine, doing))
                return
        new = [r for r in (repo_path(w, cwd, root) for w in written) if claimable(r)
               and not any(c.lower() == r.lower() for c in mine.get("claims") or [])]
        if new:
            mine["claims"] = (mine.get("claims") or []) + new
            write(root, me, mine)
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return


def handover(args) -> int:
    root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()))
    if root is None or len(args) != 2 or not args[1].isdigit():
        print("usage: sessions.py handover <docs/file> <to-slot>", file=sys.stderr)
        return 2
    rel, to = repo_path(args[0], os.getcwd(), root), int(args[1])
    entries = read_all(root)
    target = next((e for e in entries if e.get("slot") == to), None)
    if target is None or not claimable(rel):
        print(f"no live {label(to)}, or {args[0]} is not a lockable doc", file=sys.stderr)
        return 1
    for e in entries:
        kept = [c for c in e.get("claims") or [] if c.lower() != rel.lower()]
        if e is target:
            kept.append(rel)
        if kept != (e.get("claims") or []):
            e["claims"] = kept
            write(root, e["id"], e)
    print(f"{rel} now belongs to {label(to)}")
    return 0


def note() -> None:
    """Print this session's note path (for session-start.sh); session 1's if anything fails."""
    root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()))
    if root is None:
        return
    try:
        path = note_for(json.load(sys.stdin), root)
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        path = note_path(root, 1)
    print(path.as_posix())


if __name__ == "__main__":
    if sys.argv[1:2] == ["hook"]:
        hook()
    elif sys.argv[1:2] == ["note"]:
        note()
    elif sys.argv[1:2] == ["guard"]:
        guard()
    elif sys.argv[1:2] == ["handover"]:
        sys.exit(handover(sys.argv[2:]))
    else:
        sys.exit(command(sys.argv[1:]))
