"""Tests for shell_guard.py check 7 (staging only with the commit, 2026-12-14),
plus one smoke test each for the "deal" check and the -X utf8 rewrite.
Run: python -I -X utf8 .claude/hooks/test_shell_guard.py
File names and messages here are made up."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "shell_guard.py")


def guard(cmd, cwd=None):
    data = {"tool_input": {"command": cmd}, "cwd": cwd or tempfile.gettempdir()}
    out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(out)["hookSpecificOutput"] if out.strip() else {}


def denied(cmd):
    return guard(cmd).get("permissionDecision") == "deny"


class StagingOnlyWithCommit(unittest.TestCase):
    def test_refused_staging_alone(self):
        for cmd in [
            "git add docs/Backlog.md",
            "git -C /c/repo add docs/x.md",
            "git stage .claude/session-handover-plan.md",
            "git status --short; git add docs/x.md",
            "python -I -X utf8 .claude/tools/stage_docs.py plan --whole docs/x.md",
            "backend/.venv/Scripts/python.exe -I -X utf8 .claude/tools/stage_docs.py plan2",
            "& \"C:\\repo\\backend\\.venv\\Scripts\\python.exe\" .claude\\tools\\stage_docs.py plan",
        ]:
            with self.subTest(cmd=cmd):
                self.assertTrue(denied(cmd))

    def test_allowed(self):
        for cmd in [
            "python -I -X utf8 .claude/tools/stage_docs.py plan --whole docs/x.md --dry-run",
            "git add docs/x.md && git commit -m \"docs: made-up message\"",
            "git add docs/x.md; git commit -F msg.txt",
            "python .claude/tools/stage_docs.py plan --whole a.md && git commit -F msg.txt",
            "grep -n 'git add' docs/Process-Improvements.md",
            "grep -rn stage_docs.py .claude",
            "git commit -m \"docs: never git add before the yes\"",
            "git diff --stat docs/x.md",
            "git status --short",
            "cat >> docs/x.md <<'EOF'\ngit add something\nEOF",
        ]:
            with self.subTest(cmd=cmd):
                self.assertFalse(denied(cmd))


class OtherChecks(unittest.TestCase):
    def test_deal_in_commit_message_refused(self):
        self.assertTrue(denied("git commit -m \"fix: deal page\""))

    def test_utf8_added(self):
        out = guard("python -I scripts/x.py")
        self.assertIn("-X utf8", out["updatedInput"]["command"])


if __name__ == "__main__":
    unittest.main()
