"""Tests for session_clock.py. Run: python -I -X utf8 .claude/hooks/test_session_clock.py
All transcripts here are made up. Dates are old on purpose, so the time since
the last entry is idle and adds nothing to time worked."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from session_clock import due_on_message, session_facts, today_heading  # noqa: E402

SCRIPT = os.path.join(HERE, "session_clock.py")
START = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)


def at(minutes):
    return (START + timedelta(minutes=minutes)).isoformat().replace("+00:00", "Z")


def typed(minutes, text):
    return {"type": "user", "timestamp": at(minutes), "message": {"content": text}}


def reply(minutes):
    return {"type": "assistant", "timestamp": at(minutes), "message": {"content": []}}


def session(messages, worked):
    """`messages` typed messages, then replies every 5 minutes up to `worked`."""
    entries = [typed(i, f"message {i + 1}") for i in range(messages)]
    entries += [reply(m) for m in range(messages, worked + 1, 5)]
    entries.append(reply(worked))
    return entries


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "t.jsonl")
        os.mkdir(os.path.join(self.dir.name, ".git"))  # the made-up project folder

    def write(self, entries):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(json.dumps(e) for e in entries))

    def run_hook(self, **payload):
        payload.setdefault("transcript_path", self.path)
        payload.setdefault("cwd", self.dir.name)
        # Never the real project: its retro files would change the answers.
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        out = subprocess.run(
            [sys.executable, "-I", "-X", "utf8", SCRIPT], env=env,
            input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip()
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""


class Facts(Base):
    def test_idle_gaps_are_left_out(self):
        self.write([typed(0, "a"), reply(5), reply(14), typed(24, "b"), reply(30), typed(330, "c")])
        minutes, count, last = session_facts(self.path)
        self.assertEqual(minutes, 14 + 6)  # 10 and 300 minute gaps dropped (IDLE = 10)
        self.assertEqual((count, last), (3, "c"))

    def test_only_typed_messages_count(self):
        self.write([
            typed(0, "real"),
            typed(1, "<task-notification>\n<task-id>x</task-id>"),
            typed(2, "This session is being continued from a previous conversation"),
            typed(3, "[Request interrupted by user]"),
            {"type": "user", "isMeta": True, "timestamp": at(4), "message": {"content": "skill text"}},
            {"type": "user", "timestamp": at(5), "message": {"content": [{"type": "tool_result", "content": "x"}]}},
        ])
        self.assertEqual(session_facts(self.path)[1], 1)


class MessageRule(unittest.TestCase):
    def test_rule(self):
        cases = [
            (24, 300, False),  # before message 25
            (25, 120, False),  # exactly 2 hours is not over
            (25, 121, True),
            (26, 300, False),  # between checks
            (30, 119, False),
            (30, 121, True),
            (35, 300, True),   # reminds again if he carries on
        ]
        for count, minutes, expected in cases:
            with self.subTest(count=count, minutes=minutes):
                self.assertEqual(due_on_message(minutes, count), expected)


class Hook(Base):
    def message(self, prompt):
        return self.run_hook(hook_event_name="UserPromptSubmit", prompt=prompt)

    def push(self, command="git push", response="ok"):
        return self.run_hook(hook_event_name="PostToolUse", tool_input={"command": command}, tool_response=response)

    def test_message_when_prompt_already_saved(self):
        self.write(session(25, 130))
        self.assertIn("25 messages", self.message("message 25"))

    def test_message_when_prompt_not_saved_yet(self):
        self.write(session(24, 130))
        self.assertIn("25 messages", self.message("a new message"))

    def test_message_silent_under_two_hours(self):
        self.write(session(25, 110))
        self.assertEqual(self.message("message 25"), "")

    def test_message_silent_between_checks(self):
        self.write(session(26, 130))
        self.assertEqual(self.message("message 26"), "")

    def pushed(self, *subjects):
        """A made-up repo with these commits on top of a first one; returns git's push line."""
        repo = os.path.join(self.dir.name, "repo")

        def git(*args):
            return subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=none",
                 "-C", repo, *args], capture_output=True, text=True, check=True).stdout.strip()

        os.mkdir(repo)
        git("init", "-q")
        for subject in ("feat: older, already pushed", *subjects):
            git("commit", "-q", "--allow-empty", "-m", subject)
        old = git("rev-parse", "--short", f"HEAD~{len(subjects)}")
        return repo, f"To example\n   {old}..{git('rev-parse', '--short', 'HEAD')}  main -> main\n"

    def test_push_with_a_feature_or_fix_reminds(self):
        repo, line = self.pushed("docs: a", "fix(api): b", "chore: c")
        shown = self.run_hook(hook_event_name="PostToolUse", tool_input={"command": "git push"},
                              tool_response={"stdout": "", "stderr": line}, cwd=repo)
        self.assertIn("fix(api): b", shown)
        self.assertIn("cabio-post-commit", shown)
        self.assertNotIn("older, already pushed", shown)
        self.assertNotIn("docs: a", shown)

    def test_push_of_docs_only_is_silent(self):
        repo, line = self.pushed("docs: fix: wording", "chore: c")
        self.assertEqual(self.run_hook(hook_event_name="PostToolUse", tool_input={"command": "git push"},
                                       tool_response={"stdout": line}, cwd=repo), "")

    def test_failed_empty_and_other_commands_are_silent(self):
        self.write(session(40, 130))  # over 2 hours: a push no longer checks the time
        self.assertEqual(self.push(response="Everything up-to-date"), "")
        self.assertEqual(self.push(response="error: failed to push some refs"), "")
        self.assertEqual(self.push(command="git status"), "")

    STORED = "<command-message>{0}</command-message>\n<command-name>/{0}</command-name>"

    def started_as(self, command):
        self.write([typed(0, self.STORED.format(command))] + session(4, 30))

    def retro_file(self, name, heading, where="docs"):
        folder = os.path.join(self.dir.name, *where.split("/"))
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(f"# Retros\n\n{heading}\n\n**Corrections from Basheer: 2**\n")

    def test_refresh_message_has_no_retro_step(self):
        self.write(session(25, 130))
        shown = self.message("message 25")
        self.assertIn("handover note", shown)
        self.assertIn("No retro at a refresh", shown)
        self.assertNotIn("write today's retro", shown)

    def test_wind_up_asks_for_todays_retro_in_own_file(self):
        self.started_as("plan-and-chore")
        shown = self.message("Ok, let's wind up")
        self.assertIn("write today's retro", shown)
        self.assertIn("docs/Session-Retro-Plan-and-Chore.md", shown)
        self.assertIn(today_heading(), shown)
        self.assertIn("write today's retro", self.message("Let's call it a day"))

    def test_todays_heading_asks_for_addendum(self):
        self.started_as("build-and-test")
        self.retro_file("Session-Retro-Build-and-Test.md", today_heading())
        self.assertIn("add a short addendum", self.message("winding up now"))

    def test_older_heading_or_other_session_file_asks_for_full_retro(self):
        self.started_as("build-and-test")
        self.retro_file("Session-Retro-Build-and-Test.md", today_heading(datetime(2026, 1, 4)))
        self.retro_file("Session-Retro-Plan-and-Chore.md", today_heading())
        self.assertIn("write today's retro", self.message("let's wind up"))

    def test_build_retro_found_in_worktree(self):
        self.started_as("build")
        self.retro_file("Session-Retro-Build.md", today_heading(), where=".claude/worktrees/build/docs")
        self.assertIn("add a short addendum", self.message("let's wind up"))

    def test_no_reminder_on_docs_batch_refresh_paste_or_retro_question(self):
        self.started_as("plan-and-chore")
        for prompt in (
            "Is it time for docs batch commit?",
            "time for a session refresh?",
            "let's wrap up this step",
            "What is the retro reminder question? We can wind up after.",
            '<pasted_content id="ab12">Ok, let\'s wind up</pasted_content id="ab12">\nWhat does this mean?',
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.message(prompt), "")

    def test_own_words_after_a_paste_still_count(self):
        self.started_as("plan-and-chore")
        prompt = '<pasted_content id="ab12">notes</pasted_content id="ab12">\nThanks, let\'s wind up'
        self.assertIn("write today's retro", self.message(prompt))

    def test_other_refresh_wording_is_silent(self):
        self.write(session(4, 30))
        self.assertEqual(self.message("Refresh the E2E plan with the latest Dev data"), "")

    def test_bad_input_is_silent(self):
        self.assertEqual(self.run_hook(hook_event_name="UserPromptSubmit", transcript_path="missing.jsonl"), "")
        self.assertEqual(self.run_hook(hook_event_name="SessionStart"), "")


class StatusLine(Base):
    """status_line.py (Harness review item 6, 2026-11-27)."""

    def run_line(self, payload):
        script = os.path.join(HERE, "status_line.py")
        return subprocess.run(
            [sys.executable, "-I", "-X", "utf8", script],
            input=payload, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip()

    def test_under_two_hours(self):
        self.write(session(messages=3, worked=70))
        # START is 09:00 UTC = 14:30 IST
        self.assertEqual(self.run_line(json.dumps({"transcript_path": self.path})),
                         "⏱ 1 h 10 min worked · started 14:30 · 3 messages")

    def test_over_two_hours_says_refresh_due(self):
        self.write(session(messages=30, worked=130))
        self.assertTrue(self.run_line(json.dumps({"transcript_path": self.path})).endswith(
            "2 h 10 min worked · started 14:30 · 30 messages · refresh due"))

    def test_missing_or_empty_transcript_is_blank(self):
        self.assertEqual(self.run_line(json.dumps({"transcript_path": self.path})), "")
        self.write([])
        self.assertEqual(self.run_line(json.dumps({"transcript_path": self.path})), "")
        self.assertEqual(self.run_line("not json"), "")


if __name__ == "__main__":
    unittest.main()
