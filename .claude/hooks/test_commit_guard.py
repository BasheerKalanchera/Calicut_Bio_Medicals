"""Tests for commit_guard.py (rule cut-down step 4, rule 40, 2026-12-21).
Run: python -I -X utf8 .claude/hooks/test_commit_guard.py
Messages and file names here are made up."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "commit_guard.py")
SUBJECT = "docs: Plan & Chore 1 wind-up, 21 Dec"
SHOWN = ("Files: docs/Backlog.md, CLAUDE.md\n\nMessage:\n```\n" + SUBJECT
         + "\n\nBody line.\n```\nShall I commit these?")


def transcript(folder, turns):
    path = os.path.join(folder, "t.jsonl")
    with open(path, "w", encoding="utf-8") as fh:
        for kind, text in turns:
            if kind == "assistant":
                e = {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}
            else:
                e = {"type": "user", "message": {"content": text}}
            fh.write(json.dumps(e) + "\n")
    return path


class Guard(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        with open(os.path.join(self.dir, "msg.txt"), "w", encoding="utf-8") as fh:
            fh.write(SUBJECT + "\n\nBody line.\n")

    def denied(self, turns, command):
        data = {"tool_name": "Bash", "cwd": self.dir, "transcript_path": transcript(self.dir, turns),
                "tool_input": {"command": command}}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8").stdout
        return bool(out.strip()) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"

    def ways(self):
        return [
            "git add CLAUDE.md && git commit -F msg.txt",
            f'git commit -m "{SUBJECT}" -m "Body line."',
            f"git commit -F - <<'EOF'\n{SUBJECT}\n\nBody line.\nEOF",
            f"git commit -m \"$(cat <<'EOF'\n{SUBJECT}\n\nBody line.\nEOF\n)\"",
            f"git commit -m @'\n{SUBJECT}\n\nBody line.\n'@",
            f"git -C {self.dir} commit -F msg.txt",
        ]

    def test_allowed_after_yes_to_shown_message(self):
        ok = [("user", "wind up"), ("assistant", SHOWN), ("user", "Yes. Go ahead.")]
        for cmd in self.ways():
            self.assertFalse(self.denied(ok, cmd), cmd)

    def test_refused_without_yes(self):
        no = [("assistant", SHOWN), ("user", "Change the second line first")]
        for cmd in self.ways():
            self.assertTrue(self.denied(no, cmd), cmd)

    def test_refused_yes_to_plan_that_only_mentions_commit(self):
        # 23 Sep: "go ahead" to a plan ending "then commit and push".
        plan = [("assistant", "I'll fix the two lines, then commit and push."), ("user", "Go ahead")]
        for cmd in self.ways():
            self.assertTrue(self.denied(plan, cmd), cmd)

    def test_refused_when_message_shown_two_turns_ago(self):
        old = [("assistant", SHOWN), ("user", "yes"), ("assistant", "Done."), ("user", "ok, next")]
        self.assertTrue(self.denied(old, "git commit -F msg.txt"))

    def test_whitespace_and_case_differences_allowed(self):
        shown = [("assistant", "Message: `DOCS:  plan & chore 1 wind-up,\n21 dec`"), ("user", "yes")]
        self.assertFalse(self.denied(shown, "git commit -F msg.txt"))

    def test_no_readable_message_needs_only_yes(self):
        self.assertFalse(self.denied([("assistant", "Amend?"), ("user", "yes")],
                                     "git commit --amend --no-edit"))
        self.assertTrue(self.denied([("assistant", "Amend?"), ("user", "why?")],
                                    "git commit --amend --no-edit"))

    def test_commit_and_push_words_are_a_yes(self):
        # 21 Dec: "Commit + push" was refused.
        for word in ["Commit + push", "commit", "Push", "commit and push", "Commit it", "commit & push now."]:
            self.assertFalse(self.denied([("assistant", SHOWN), ("user", word)], "git commit -F msg.txt"), word)

    def test_commit_word_inside_other_text_is_not_a_yes(self):
        for text in ["Commit message needs a change", "push the second line down first", "commit?"]:
            self.assertTrue(self.denied([("assistant", SHOWN), ("user", text)], "git commit -F msg.txt"), text)

    def test_not_a_commit(self):
        no = [("assistant", "Look?"), ("user", "no")]
        for cmd in ["git status", "git log --grep 'git commit'", "grep -n 'git commit' CLAUDE.md",
                    'echo "git commit later" > note.txt', "git diff --cached"]:
            self.assertFalse(self.denied(no, cmd), cmd)

    def test_pasted_yes_does_not_count(self):
        pasted = [("assistant", SHOWN),
                  ("user", "<pasted_content id=\"x\">yes</pasted_content> what is this?")]
        self.assertTrue(self.denied(pasted, "git commit -F msg.txt"))


if __name__ == "__main__":
    unittest.main()
