"""Basheer's typed messages for one day and one session type, for the daily retro
(Daily Retro plan, Basheer 2026-11-29). Read-only.

  day_messages.py plan|build|parallel YYYY-MM-DD OUT
      Writes every message Basheer typed that day (India time) in sessions of
      that type, oldest first, with time and session file. Pasted blocks are
      shown as "[pasted, N lines]": only his own words count as corrections.
  day_messages.py plan|build|parallel --missing [DAYS]
      Lists the days in the last DAYS (default 7, today left out) that had a
      session of that type but no "## <day> <Mon> <year>" heading in its retro
      file: retros the next session writes first.

The session type is the command that started it, as in last_session.py.
"""
import glob
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

sys.dont_write_bytecode = True
DIR = os.path.expanduser(r"~\.claude\projects\C--Users-Basheer-GitHub-Calicut-Bio-Medicals")
IST = timezone(timedelta(hours=5, minutes=30))
FIRST_DAY = date(2026, 11, 29)  # earlier retros are in Progress-Archive, never "missing"
CMD = re.compile(r"command-name>/(plan-and-chore|build-and-test|build)<")
CMD_KIND = {"plan-and-chore": "plan", "build-and-test": "build", "build": "parallel"}
RETRO = {"plan": "Session-Retro-Plan-and-Chore.md", "build": "Session-Retro-Build-and-Test.md",
         "parallel": "Session-Retro-Build.md"}
PASTE = re.compile(r"<pasted_content\b[^>]*>(.*?)</pasted_content\b[^>]*>", re.S | re.I)
COMMAND = re.compile(r"<command-name>(/[\w-]+)</command-name>\s*(?:<command-args>(.*?)</command-args>)?", re.S)
NOT_TYPED = ("<system-reminder>", "<local-command", "<task-notification>", "<bash-",
             "This session is being continued", "[Request interrupted")


def text(d):
    c = d.get("message", {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
    return ""


def typed(d):
    """Basheer's own message text, or None for tool results, reminders and the like."""
    if d.get("type") != "user" or d.get("isMeta") or d.get("isCompactSummary"):
        return None
    t = text(d).strip()
    if not t:
        return None
    m = COMMAND.search(t)
    if m:
        return f"{m.group(1)} {(m.group(2) or '').strip()}".strip()
    if t.startswith(NOT_TYPED):
        return None
    return PASTE.sub(lambda p: f"[pasted, {p.group(1).strip().count(chr(10)) + 1} lines]", t)


def local(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(IST)
    except (ValueError, AttributeError):
        return None


def sessions(kind, folder=DIR):
    """[(file name, [(local time, message)])] for every session of this type."""
    out = []
    for path in glob.glob(os.path.join(folder, "*.jsonl")) + glob.glob(os.path.join(folder + "--claude-worktrees-*", "*.jsonl")):
        msgs, first = [], None
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    t, when = typed(d), local(d.get("timestamp", ""))
                    if t is None or when is None:
                        continue
                    if first is None:
                        first = t
                    msgs.append((when, t))
        except OSError:
            continue
        m = CMD.search(f"command-name>{first.split()[0]}<") if first else None
        if m and CMD_KIND[m.group(1)] == kind:
            out.append((os.path.basename(path), msgs))
    return out


def heading(d: date) -> str:
    return f"## {d.day} {d:%b} {d.year}"


def retro_has(kind, d, root):
    want = heading(d)
    for docs in (os.path.join(root, "docs"), os.path.join(root, ".claude", "worktrees", "build", "docs")):
        try:
            with open(os.path.join(docs, RETRO[kind]), encoding="utf-8") as fh:
                if any(line.rstrip() == want or line.startswith(want + " ") for line in fh):
                    return True
        except OSError:
            pass
    return False


def main(argv=None, folder=DIR, root=None, today=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 2 or argv[0] not in RETRO:
        sys.exit(__doc__)
    kind, root = argv[0], root or os.getcwd()
    found = sessions(kind, folder)
    if argv[1] == "--missing":
        days = int(argv[2]) if len(argv) > 2 else 7
        today = today or datetime.now(IST).date()
        had = {w.date() for _, msgs in found for w, _ in msgs}
        missing = [today - timedelta(n) for n in range(days, 0, -1)
                   if today - timedelta(n) >= FIRST_DAY and today - timedelta(n) in had
                   and not retro_has(kind, today - timedelta(n), root)]
        print("\n".join(f"missing: {heading(d)[3:]}" for d in missing) or "no missing retros")
        return
    day, out = date.fromisoformat(argv[1]), argv[2]
    rows = sorted((w, name, t) for name, msgs in found for w, t in msgs if w.date() == day)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"{kind} sessions, {heading(day)[3:]}: {len({n for _, n, _ in rows})} session(s), "
                 f"{len(rows)} typed message(s)\n\n")
        for w, name, t in rows:
            fh.write(f"--- {w:%H:%M} {name[:8]}\n{t[:2000]}\n\n")
    print(f"written: {len(rows)} messages to {out}")


if __name__ == "__main__":
    main()
