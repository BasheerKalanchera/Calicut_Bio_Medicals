"""Tests for word_guard.py (rule cut-down step 3, 2026-12-15).
Run: python -I -X utf8 .claude/hooks/test_word_guard.py
Sentences and file names here are made up (SonoScape is a brand Cabio sells)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "word_guard.py")


def refused(tool, **inp):
    data = {"tool_name": tool, "tool_input": inp}
    out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                         capture_output=True, text=True, encoding="utf-8").stdout
    return bool(out.strip()) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"


class WordGuard(unittest.TestCase):
    def test_new_use_refused(self):
        for text in ["Close the SonoScape deal by March.", "Two deals moved to Won.",
                     "// skip the Deal when it is Lost", "a SonoScape deal."]:
            with self.subTest(text=text):
                self.assertTrue(refused("Edit", file_path="docs/x.md", old_string="a", new_string=text))
        self.assertTrue(refused("Write", file_path="C:/nowhere/new.md", content="One deal left."))
        self.assertTrue(refused("MultiEdit", file_path="src/a.ts",
                                edits=[{"old_string": "a", "new_string": "b"},
                                       {"old_string": "c", "new_string": "the deal list"}]))

    def test_old_uses_dont_block_edits(self):
        old = "// a deal with no line items still counts"
        self.assertFalse(refused("Edit", file_path="src/a.ts", old_string=old,
                                 new_string=old + "\n// and its Won date is kept"))
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write("Old line about a deal.\n")
        try:
            self.assertFalse(refused("Write", file_path=fh.name,
                                     content="Old line about a deal.\nNew line about an Opportunity.\n"))
            self.assertTrue(refused("Write", file_path=fh.name,
                                    content="Old line about a deal.\nAnd another deal.\n"))
        finally:
            os.unlink(fh.name)

    def test_allowed(self):
        for text in ["See docs/High-Priority-Deal-Flag-Implementation-Plan.md.",
                     "Opportunity-Edit-Via-Deal-Page-Hotfix-Plan.md is closed.",
                     'Say "Opportunity", never "deal".', "the `deals` word", "a dealer in Kochi",
                     "deal_id is not a column", "Two Opportunities moved to Won."]:
            with self.subTest(text=text):
                self.assertFalse(refused("Edit", file_path="docs/x.md", old_string="a", new_string=text))

    def test_hooks_folder_skipped(self):
        self.assertFalse(refused("Write", file_path="C:/repo/.claude/hooks/test_x.py", content="a deal"))

    def test_fails_open(self):
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input="not json",
                             capture_output=True, text=True, encoding="utf-8").stdout
        self.assertEqual(out.strip(), "")


if __name__ == "__main__":
    unittest.main(verbosity=1)
