"""Tests for plan_decisions_guard.py (plan review check added 2026-12-21).
Run: python -I -X utf8 .claude/hooks/test_plan_decisions_guard.py
Plans here are made up (SonoScape is a brand Cabio sells)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_decisions_guard.py")

DRAFT_HINT = '**Status:** Draft, 2026-12-21. <Change to "Approved YYYY-MM-DD (Basheer)"\nonly once ...>\n'
DECIDED = "\n## Decisions\n\n- Show the SonoScape demo date — Basheer, 2026-12-21\n"
PROPOSED = "\n## Decisions\n\n- Show the SonoScape demo date — proposed\n"
NO_REVIEW = "**Plan review:** not yet. <Once the plan is written, run ... YYYY-MM-DD ...>\n"
REVIEWED = "**Plan review:** architect-reviewer, 2026-12-21, 5 findings (3 fixed, 2 decided by Basheer)\n"
APPROVED = "**Status:** Approved 2026-12-21 (Basheer).\n"


def plan(status, review, decisions=DECIDED):
    return "# SonoScape Demo — Implementation Plan\n\n" + status + review + decisions


def refused(tool, **inp):
    data = {"tool_name": tool, "tool_input": inp}
    out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                         capture_output=True, text=True, encoding="utf-8").stdout
    return bool(out.strip()) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"


class PlanReview(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "SonoScape-Demo-Implementation-Plan.md")

    def tearDown(self):
        self.dir.cleanup()

    def existing(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_approve_without_review_refused(self):
        self.existing(plan(DRAFT_HINT, NO_REVIEW))
        self.assertTrue(refused("Edit", file_path=self.path, old_string=DRAFT_HINT, new_string=APPROVED))

    def test_approve_with_review_allowed(self):
        self.existing(plan(DRAFT_HINT, REVIEWED))
        self.assertFalse(refused("Edit", file_path=self.path, old_string=DRAFT_HINT, new_string=APPROVED))

    def test_new_plan_written_approved_without_review_refused(self):
        self.assertTrue(refused("Write", file_path=self.path, content=plan(APPROVED, NO_REVIEW)))

    def test_old_approved_plan_without_line_still_editable(self):
        self.existing(plan(APPROVED, ""))
        self.assertFalse(refused("Edit", file_path=self.path, old_string="Approved 2026-12-21 (Basheer).",
                                 new_string="Approved 2026-12-21 (Basheer). On UAT 2026-12-22."))

    def test_draft_edits_allowed(self):
        self.existing(plan(DRAFT_HINT, NO_REVIEW, PROPOSED))
        self.assertFalse(refused("Edit", file_path=self.path, old_string="demo date", new_string="demo dates"))

    def test_proposed_decision_still_refused(self):
        self.existing(plan(DRAFT_HINT, REVIEWED, PROPOSED))
        self.assertTrue(refused("Edit", file_path=self.path, old_string=DRAFT_HINT, new_string=APPROVED))

    def test_other_files_ignored(self):
        other = os.path.join(self.dir.name, "SonoScape-Notes.md")
        self.assertFalse(refused("Write", file_path=other, content=plan(APPROVED, NO_REVIEW)))


if __name__ == "__main__":
    unittest.main()
