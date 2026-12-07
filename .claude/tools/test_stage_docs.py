"""Tests for stage_docs.py. Run: python -I -X utf8 .claude/tools/test_stage_docs.py
Every repo, heading and line here is made up."""

import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "stage_docs.py")

ARCHIVE_HEAD = """# Progress Archive

## 4 Jan 2026 — Plan & Chore: backup
- backup done

## 4 Jan 2026 — Build & Test: E2E
- step 1 pass
"""
BACKLOG_HEAD = """# Backlog

### Old entry (Basheer, 2026-01-01)
Old text.
"""


class StageDocs(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.repo = d.name
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.git("config", "core.autocrlf", "false")
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD)
        self.write("docs/Backlog.md", BACKLOG_HEAD)
        self.write(".claude/note.md", "note\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "start")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout

    def write(self, path, text):
        full = os.path.join(self.repo, *path.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def run_tool(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, *args, "--repo", self.repo],
                           capture_output=True, text=True, encoding="utf-8")
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def staged(self, path):
        return self.git("show", f":{path}")

    def test_archive_keeps_only_own_sections(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD.replace(
            "- backup done\n", "- backup done\n- Drive copy done\n").replace(
            "- step 1 pass\n", "- step 1 pass\n- step 2 pass\n")
            + "\n## 5 Jan 2026 — Build & Test: retro\n- 0 corrections\n"
            + "\n## 5 Jan 2026 — Plan & Chore: plan\n- plan written\n")
        out = self.run_tool("plan").stdout
        text = self.staged("docs/Progress-Archive-2026-01.md")
        self.assertIn("Drive copy done", text)
        self.assertIn("plan written", text)
        self.assertNotIn("step 2 pass", text)        # their change to their section: committed version
        self.assertIn("- step 1 pass", text)
        self.assertNotIn("0 corrections", text)      # their new section: left out
        self.assertIn("left out: docs/Progress-Archive-2026-01.md: 5 Jan 2026 — Build & Test: retro", out)
        with open(os.path.join(self.repo, "docs", "Progress-Archive-2026-01.md"), encoding="utf-8") as fh:
            self.assertIn("0 corrections", fh.read())  # working file untouched

    def test_plan_1_and_plan_2_are_told_apart(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD
                   + "\n## 5 Jan 2026 — SonoScape probe page (Plan & Chore 2)\n- second line\n"
                   + "\n## 5 Jan 2026 — Tidy-up (Plan & Chore)\n- first line\n")
        out = self.run_tool("plan").stdout
        text = self.staged("docs/Progress-Archive-2026-01.md")
        self.assertIn("first line", text)
        self.assertNotIn("second line", text)
        self.assertNotIn("WARNING", out)
        self.git("reset", "-q")
        out = self.run_tool("plan2").stdout
        text = self.staged("docs/Progress-Archive-2026-01.md")
        self.assertIn("second line", text)
        self.assertNotIn("first line", text)
        self.assertNotIn("WARNING", out)

    def test_build_and_parallel_are_told_apart(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD
                   + "\n## 5 Jan 2026 — Build (parallel): retro\n- parallel line\n"
                   + "\n## 5 Jan 2026 — Build & Test: retro\n- test line\n")
        self.run_tool("parallel")
        text = self.staged("docs/Progress-Archive-2026-01.md")
        self.assertIn("parallel line", text)
        self.assertNotIn("test line", text)

    def test_backlog_only_named_entries(self):
        self.write("docs/Backlog.md", BACKLOG_HEAD
                   + "\n### Mine (Basheer, 2026-01-05)\nMine.\n"
                   + "\n### Theirs (Basheer, 2026-01-05)\nTheirs.\n")
        out = self.run_tool("plan", "--backlog", "Mine").stdout
        text = self.staged("docs/Backlog.md")
        self.assertIn("### Mine", text)
        self.assertNotIn("### Theirs", text)
        self.assertIn("left out: docs/Backlog.md: Theirs", out)

    def test_backlog_not_named_stays_unstaged(self):
        self.write("docs/Backlog.md", BACKLOG_HEAD + "\n### Theirs\nTheirs.\n")
        self.run_tool("plan")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_removed_entry_named_is_removed(self):
        self.write("docs/Backlog.md", BACKLOG_HEAD.replace("### Old entry (Basheer, 2026-01-01)\nOld text.\n", ""))
        self.run_tool("plan", "--backlog", "Old entry")
        self.assertNotIn("Old entry", self.staged("docs/Backlog.md"))

    def test_removal_by_another_session_is_not_staged(self):
        self.write("docs/Backlog.md", "# Backlog\n\n### Mine\nMine.\n")
        out = self.run_tool("plan", "--backlog", "Mine").stdout
        text = self.staged("docs/Backlog.md")
        self.assertIn("### Mine", text)
        self.assertIn("### Old entry", text)
        self.assertIn("(removal)", out)

    def test_section_naming_no_session_warns(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD + "\n## 5 Jan 2026 — misc\n- x\n")
        out = self.run_tool("plan").stdout
        self.assertIn("WARNING", out)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        self.run_tool("plan", "--archive", "misc")
        self.assertIn("- x", self.staged("docs/Progress-Archive-2026-01.md"))

    def test_whole_files_and_refusals(self):
        self.write(".claude/note.md", "new note\n")
        self.run_tool("plan", "--whole", ".claude/note.md")
        self.assertEqual(self.staged(".claude/note.md"), "new note\n")
        r = self.run_tool("plan", ok=False)
        self.assertIn("already staged", r.stderr)
        self.git("reset", "-q")
        r = self.run_tool("plan", "--whole", "docs/Backlog.md", ok=False)
        self.write("docs/Backlog.md", BACKLOG_HEAD + "\n### New\n")
        r = self.run_tool("plan", "--whole", "docs/Backlog.md", ok=False)
        self.assertIn("is shared", r.stderr)

    def test_dry_run_stages_nothing(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD + "\n## 5 Jan 2026 — Plan & Chore: x\n- y\n")
        out = self.run_tool("plan", "--dry-run").stdout
        self.assertIn("in:", out)
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_crlf_working_copy_matches_committed_lines(self):
        self.write("docs/Progress-Archive-2026-01.md", ARCHIVE_HEAD.replace("\n", "\r\n"))
        out = self.run_tool("plan", "--dry-run").stdout
        self.assertNotIn("in:", out)
        self.assertNotIn("left out:", out)


if __name__ == "__main__":
    unittest.main()
