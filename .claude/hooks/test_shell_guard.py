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
            # 19 Dec slip (P122): python named by a variable
            "R=/c/repo; P=\"$R/backend/.venv/Scripts/python.exe\"; $P -I -X utf8 "
            "$R/.claude/tools/stage_docs.py plan --whole docs/x.md; git -C $R diff --cached --stat",
            "$PY .claude/tools/stage_docs.py plan",
            "${PY} -I .claude/tools/stage_docs.py plan2",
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


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True)


def write(repo, rel, text="x\n"):
    path = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class ReviewReminder(unittest.TestCase):
    """Checks 5 and 6 repaired 2026-12-21: they see files staged by the same
    command (check 7), and merges and pushes that move app code."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = self.tmp.name
        self.remote = os.path.join(base, "remote.git")
        self.repo = os.path.join(base, "repo")
        subprocess.run(["git", "init", "-q", "--bare", self.remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.repo], check=True)
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "Test")
        write(self.repo, "docs/a.md")
        write(self.repo, "backend/app/a.py")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "start")
        git(self.repo, "remote", "add", "origin", self.remote)
        git(self.repo, "push", "-q", "-u", "origin", "main")

    def tearDown(self):
        self.tmp.cleanup()

    def note(self, cmd, cwd=None):
        return guard(cmd, cwd or self.repo).get("additionalContext", "")

    def test_code_staged_in_same_command(self):
        write(self.repo, "sales-os-app/src/X.tsx")
        n = self.note("git add sales-os-app/src/X.tsx && git commit -m \"feat: made-up\"")
        self.assertIn("includes app code", n)

    def test_docs_staged_in_same_command(self):
        write(self.repo, "docs/a.md", "y\n")
        n = self.note("git add docs/a.md && git commit -F msg.txt")
        self.assertIn("docs-only commit", n)

    def test_add_all_and_commit_a(self):
        write(self.repo, "backend/app/a.py", "changed\n")
        self.assertIn("includes app code", self.note("git add . && git commit -m \"fix: made-up\""))
        self.assertIn("includes app code", self.note("git commit -am \"fix: made-up\""))

    def test_cd_in_brackets(self):
        n = self.note(f"( cd {self.repo} && git add backend/app/b.py && git commit -m x )",
                      cwd=tempfile.gettempdir())
        self.assertIn("includes app code", n)

    def test_push_with_code_commit(self):
        write(self.repo, "backend/app/a.py", "changed\n")
        git(self.repo, "commit", "-q", "-am", "fix: made-up")
        self.assertIn("merge or push moves app code", self.note("git push -q"))

    def test_push_docs_only_quiet(self):
        write(self.repo, "docs/a.md", "y\n")
        git(self.repo, "commit", "-q", "-am", "docs: made-up")
        self.assertNotIn("merge or push", self.note("git push"))

    def test_merge_branch_with_code(self):
        git(self.repo, "checkout", "-q", "-b", "worktree-build")
        write(self.repo, "sales-os-app/src/Y.tsx")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "feat: made-up")
        git(self.repo, "checkout", "-q", "main")
        self.assertIn("merge or push moves app code", self.note("git merge --no-ff worktree-build"))
        self.assertEqual("", self.note("git merge --abort"))

    def test_no_note_for_other_commands(self):
        self.assertEqual("", self.note("git status --short"))


if __name__ == "__main__":
    unittest.main()
