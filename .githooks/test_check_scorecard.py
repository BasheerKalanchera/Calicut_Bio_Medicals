"""Tests for check-scorecard.sh. Run: python -I -X utf8 .githooks/test_check_scorecard.py
Works in a throwaway repo holding copies of the real scorecard files, so the
project's own files and staging area are never touched."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
TRACEABILITY = "docs/Signed-Requirements-to-PRD-Traceability.md"
SCORECARD = "docs/Phase1-Delivery-Scorecard.md"
PAGES = [".scratch/phase1-scorecard.html", ".scratch/phase1-scorecard-by-status.html"]
GENERATOR = "scripts/generate_scorecard.py"
HOOK = ".githooks/check-scorecard.sh"


class ScorecardCheck(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name) / "repo"
        for name in (TRACEABILITY, SCORECARD, *PAGES, GENERATOR, HOOK):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.repo / name)
        (self.repo / "docs/other.md").write_text("x\n", encoding="utf-8")
        self.git("init", "-q")
        self.regenerate()
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")

    def git(self, *args, where=None):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "core.hooksPath=none", *args],
                       cwd=where or self.repo, capture_output=True, check=True)

    def regenerate(self):
        subprocess.run([sys.executable, "-X", "utf8", GENERATOR], cwd=self.repo, capture_output=True, check=True)

    def edit(self, name, old=None, new="", where=None):
        """Replace the first `old`, or add a line at the end; then stage it."""
        path = (where or self.repo) / name
        text = path.read_text(encoding="utf-8")
        if old:
            self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1) if old else text + "\nAn added line.\n", encoding="utf-8")
        self.git("add", name, where=where)

    def check(self, where=None):
        return subprocess.run(["sh", (self.repo / HOOK).as_posix()], cwd=where or self.repo,
                              capture_output=True, text=True, encoding="utf-8")

    def assert_refused(self, where=None):
        result = self.check(where)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Commit refused", result.stdout)

    def test_other_files_are_not_checked(self):
        self.edit("docs/other.md")
        result = self.check()
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_matching_files_pass(self):
        self.edit(TRACEABILITY)  # a closing remark changes no scorecard
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_status_change_needs_a_regenerate(self):
        self.edit(TRACEABILITY, "| Partial |", "| Done |")
        self.assert_refused()
        self.regenerate()
        self.assert_refused()  # regenerated, but the new files not staged
        self.git("add", "-A")
        self.assertEqual(self.check().returncode, 0)

    def test_hand_edits_are_refused(self):
        for name in (SCORECARD, *PAGES):
            with self.subTest(name=name):
                self.edit(name)
                self.assert_refused()
                self.git("reset", "-q", "--hard")

    def test_works_from_a_worktree(self):
        tree = self.repo.parent / "tree"
        self.git("worktree", "add", "-q", str(tree))
        self.edit(SCORECARD, where=tree)
        self.assert_refused(where=tree)
        self.assertEqual(self.check().returncode, 0)  # the main folder is unaffected


if __name__ == "__main__":
    unittest.main()
