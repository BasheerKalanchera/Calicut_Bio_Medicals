"""Tests for retired-files-guard.sh (rule cut-down step 4, rule 28, 2026-12-15).
Run: python -I -X utf8 .claude/hooks/test_retired_files_guard.py"""

import json
import os
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "retired-files-guard.sh")
OLD = "C:\\Users\\x\\repo\\docs\\Phase1-Completion-Sprint-Plan.md"


def code(tool, **inp):
    data = {"tool_name": tool, "tool_input": inp}
    env = dict(os.environ, CLAUDE_PROJECT_DIR=os.path.dirname(os.path.dirname(HERE)))
    return subprocess.run(["sh", SCRIPT], input=json.dumps(data), capture_output=True,
                          text=True, encoding="utf-8", env=env).returncode


class RetiredFiles(unittest.TestCase):
    def test_saves_to_retired_plan_refused(self):
        self.assertEqual(code("Edit", file_path=OLD, old_string="a", new_string="b"), 2)
        self.assertEqual(code("Write", file_path="docs/Phase1-Completion-Sprint-Plan.md", content="x"), 2)
        self.assertEqual(code("MultiEdit", file_path=OLD.replace("\\", "/"), edits=[]), 2)

    def test_other_files_go_through(self):
        self.assertEqual(code("Edit", file_path="docs/Signed-Requirements-to-PRD-Traceability.md",
                              old_string="a", new_string="see docs/Phase1-Completion-Sprint-Plan.md"), 0)
        self.assertEqual(code("Write", file_path="docs/x.md",
                              content='{"file_path": "docs/Phase1-Completion-Sprint-Plan.md"}'), 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
