"""Session clock: when to recommend a refresh (UserPromptSubmit), and the
after-push paperwork reminder (PostToolUse).

P98 (Harness Engineering review, 2026-11-01): the checkpoint was called on a
guess twice -- 24 Oct ("several hours" at ~1 hour and 19 messages; Basheer: "We
just restarted. How long has the session run?") and 26 Oct ("has the session
too long already?"). So the figures are read from the session's own transcript.

Rule (Basheer, 2026-11-04), after a session ran 7 h 42 min unchecked because
nothing checked it before its first push, and three sessions were told to
pause on idle time alone:
- On Basheer's message: from message 25, every 5 messages, recommend a refresh
  if time worked is over 2 hours. Otherwise say nothing.
- After a `git push`: no time check (Basheer, 2026-12-28: "redundant now", his
  messages already carry it). Instead, if the pushed commits include a feat: or
  fix:, remind Claude of the post-commit checklist (was CLAUDE.md "After a push").

Time worked adds up only the gaps of under 10 minutes between transcript
entries, so a window left open and idle doesn't count. A restarted session has
a new transcript, so the clock starts again there. Counts as Basheer's
messages: user entries that are typed text -- not tool results, skill text
(isMeta), interruptions, background-task notices or the context-summary note.
Retro reminder (Basheer, 2026-11-29): on a wind-up message, ask for today's
retro in this session type's retro file, or an addendum if today's heading is
already there.

Reads the hook JSON on stdin; prints the facts as additional context, or
nothing. Never blocks; fails silent.
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True

PUSH_RE = re.compile(r"\bgit\b(?:\s+-C\s+\S+)?\s+push\b")
FAILED_RE = re.compile(r"\b(?:rejected|fatal:|error: failed to push)", re.I)
# "bcd3eec..997b082  main -> main" in the push's output; a fetch says "-> origin/main".
RANGE_RE = re.compile(r"\b([0-9a-f]{7,40})\.{2,3}([0-9a-f]{7,40})\s+\S+\s+->\s+(?!origin/)")
FEATURE_RE = re.compile(r"(?:feat|fix)(?:\([^)]*\))?!?:")
NOT_TYPED = ("[Request interrupted", "This session is being continued", "<task-notification>")
HOURS, FIRST_CHECK, EVERY = 2, 25, 5  # Basheer, 2026-11-04
IDLE = timedelta(minutes=10)  # Basheer, 2026-11-27 (was 30: time in a parallel session counted here)
WHAT_TO_DO = (
    "Open this reply by recommending a refresh, with these figures: finish the current step, "
    "save this session's handover note, start nothing new, and ask Basheer to type /exit. "
    "No retro at a refresh: it is written once a day, at wind-up. If he says to carry on, carry on."
)
# One retro per day per session type, at wind-up (docs/Daily-Retro-Implementation-Plan.md,
# Basheer 2026-11-29). Only his own typed words count: pasted blocks are cut out first, and a
# message that mentions the retro is about the retro, not a wind-up (P117: on 28 Nov "docs
# batch" in a paste and "session refresh" in a question both fired it).
END_RE = re.compile(r"\bwind(?:ing)? up\b|\bcall it a day\b|\bend (?:the|this) session\b", re.I)
PASTE_RE = re.compile(r"<pasted_content\b[^>]*>.*?</pasted_content\b[^>]*>", re.I | re.S)
ABOUT_RETRO = re.compile(r"\bretro", re.I)
RETRO_FILES = {
    "plan-and-chore": "Session-Retro-Plan-and-Chore.md",
    "build-and-test": "Session-Retro-Build-and-Test.md",
    "build": "Session-Retro-Build.md",
}
RETRO_FIRST = (
    "Session retro: Basheer is winding up for the day. Before anything else in this reply, write "
    "today's retro for this session type under the heading \"{heading}\" in docs/{name}, counting "
    "the corrections across all of today's sessions of this type (harness-engineering skill), so "
    "it goes into the docs batch."
)
RETRO_ADDENDUM = (
    "Session retro: today's retro for this session type is already in docs/{name}. Before anything "
    "else in this reply, add a short addendum under \"{heading}\" with the corrections since it "
    "(or \"no further corrections\")."
)


def typed_text(entry: dict) -> str:
    if entry.get("type") != "user" or entry.get("isMeta"):
        return ""
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return ""
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def session_facts(path: str):
    """(minutes worked, Basheer's message count, his last message), or None."""
    previous, worked, count, last = None, timedelta(), 0, ""
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            stamp = entry.get("timestamp")
            if stamp:
                when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                if previous is not None and timedelta() < when - previous < IDLE:
                    worked += when - previous
                previous = when
            text = typed_text(entry).strip()
            if text and not text.startswith(NOT_TYPED):
                count += 1
                last = text
    if previous is None:
        return None
    since_last = datetime.now(previous.tzinfo) - previous
    if timedelta() < since_last < IDLE:
        worked += since_last
    return int(worked.total_seconds() // 60), count, last


def today_heading(now=None) -> str:
    d = now or datetime.now()
    return f"## {d.day} {d:%b} {d.year}"


def retro_files(data: dict):
    """(file name, places to look) for this session type's retro file, or (None, [])."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from inbox import find_session, main_folder  # inbox imports this module, so import here

    session = find_session(data.get("transcript_path") or "", str(data.get("prompt") or ""))
    root = main_folder(Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or "."))
    if session not in RETRO_FILES or root is None:
        return None, []
    name = RETRO_FILES[session]
    # /build writes its retro on its branch, in the worktree's copy of docs/.
    return name, [root / "docs" / name, root / ".claude" / "worktrees" / "build" / "docs" / name]


def retro_written_today(paths) -> bool:
    heading = today_heading()
    for path in paths:
        try:
            lines = Path(path).read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        if any(line.rstrip() == heading or line.startswith(heading + " ") for line in lines):
            return True
    return False


def retro_reminder(data: dict, prompt: str):
    words = PASTE_RE.sub(" ", prompt)
    if not END_RE.search(words) or ABOUT_RETRO.search(words):
        return None
    name, paths = retro_files(data)
    filled = {"heading": today_heading(), "name": name or "Session-Retro-<this session type>.md"}
    return (RETRO_ADDENDUM if retro_written_today(paths) else RETRO_FIRST).format(**filled)


def over_limit(minutes: int) -> bool:
    return minutes > HOURS * 60


def due_on_message(minutes: int, count: int) -> bool:
    return count >= FIRST_CHECK and (count - FIRST_CHECK) % EVERY == 0 and over_limit(minutes)


def figures(minutes: int, count: int) -> str:
    return (f"P98 session clock: this session has worked {minutes // 60} h {minutes % 60} min "
            f"(idle gaps of 10 minutes or more left out), with {count} messages from Basheer")


def on_message(data: dict, facts: tuple):
    minutes, count, last = facts
    # The hook may run before the message reaches the transcript.
    prompt = str(data.get("prompt") or "").strip()
    if prompt and prompt != last:
        count += 1
    if due_on_message(minutes, count):
        return (f"{figures(minutes, count)} -- over the {HOURS}-hour limit. {WHAT_TO_DO} "
                f"Next check in {EVERY} messages. Never guess these figures.")
    return retro_reminder(data, prompt)


def on_push(data: dict):
    command = str((data.get("tool_input") or {}).get("command", ""))
    if not PUSH_RE.search(command):
        return None
    output = json.dumps(data.get("tool_response", ""), ensure_ascii=False)
    pushed = RANGE_RE.search(output)
    if FAILED_RE.search(output) or not pushed:
        return None
    # Worktrees share one history, so any folder of the project can read the range.
    log = subprocess.run(
        ["git", "log", "--format=%h %s", f"{pushed[1]}..{pushed[2]}"],
        cwd=data.get("cwd") or None, capture_output=True, text=True, encoding="utf-8", timeout=10,
    ).stdout
    done = [line for line in log.splitlines() if FEATURE_RE.match(line.partition(" ")[2])]
    if not done:
        return None
    return (f"After-push reminder: this push includes {'; '.join(done)}. If that finishes a feature or fix "
            "and its paperwork isn't done yet, load the `cabio-post-commit` skill and run its "
            "post-commit checklist now, before other work.")


def main() -> None:
    try:
        data = json.load(sys.stdin)
        event = data.get("hook_event_name")
        if event == "PostToolUse":
            message = on_push(data)
        elif event == "UserPromptSubmit":
            facts = session_facts(data.get("transcript_path") or "")
            message = on_message(data, facts) if facts else None
        else:
            return
    except (OSError, ValueError, TypeError, AttributeError, subprocess.SubprocessError):
        return
    if message:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}))


if __name__ == "__main__":
    main()
