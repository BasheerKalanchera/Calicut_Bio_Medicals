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
has open lines, to ask Basheer whether to merge them (Basheer, 2026-12-07).

Hook use (reads the hook JSON on stdin; never blocks; fails silent):
  sessions.py hook   UserPromptSubmit: register this session on its first
                     message; on /plan-and-chore show its note; while another
                     Plan & Chore session is live, tell Claude its own number
                     and "Also running: ...".
                     SessionEnd: remove this session's file.
  sessions.py note   print the path of this session's note (hook JSON on stdin)
Command use (Claude, in its own session):
  sessions.py topic <slot> <text>   set the topic shown to the other session
  sessions.py slot <old> <new>      renumber a live session by hand (cut-over)
  sessions.py list                  print the live sessions
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inbox import find_session, main_folder, session_of  # noqa: E402

KIND = "plan-and-chore"
IDLE = timedelta(hours=4)  # Basheer, 2026-12-07 (decision: longer than a lunch break, shorter than a day)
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
            seen = os.path.getmtime(entry["transcript"])
        except (OSError, ValueError, KeyError, TypeError):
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


def free_slot(entries) -> int:
    held = {e.get("slot") for e in entries}
    n = 1
    while n in held:
        n += 1
    return n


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
        mine = {"kind": KIND, "slot": free_slot(entries),
                "started": datetime.now().isoformat(timespec="seconds"),
                "topic": "", "claims": [], "transcript": transcript}
        write(root, session_id, mine)
        mine["id"] = session_id
    others = [e for e in entries if e["id"] != session_id]
    parts = []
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
        left = open_lines(note_path(root, 2))
        if left:
            parts.append(f"Leftover note: {note_path(root, 2)} has {left} open line(s) and no Plan & Chore 2 "
                         "is running. In this reply, tell Basheer and ask whether to merge them into "
                         ".claude/session-handover-plan.md (then empty note 2) or leave them for the next "
                         "Plan & Chore 2.")
    if session_of(str(data.get("prompt") or "").strip()) == KIND:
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
    print(__doc__, file=sys.stderr)
    return 2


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
    else:
        sys.exit(command(sys.argv[1:]))
