"""Tests for day_messages.py. Run: python -I -X utf8 .claude/tools/test_day_messages.py
Every session and message here is made up."""

import json
import os
import sys
import tempfile
import unittest
from datetime import date

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day_messages as dm  # noqa: E402

CMD = "<command-message>{0}</command-message>\n<command-name>/{0}</command-name>"


def entry(ts, content, **extra):
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": content}, **extra}


class DayMessages(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = d.name
        self.folder = os.path.join(d.name, "proj")
        self.root = os.path.join(d.name, "repo")
        os.makedirs(self.folder)
        os.makedirs(os.path.join(self.root, "docs"))

    def session(self, name, rows, folder=None):
        folder = folder or self.folder
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name + ".jsonl"), "w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")

    def collect(self, kind, day):
        out = os.path.join(self.base, "out.txt")
        dm.main([kind, day, out], folder=self.folder, root=self.root)
        with open(out, encoding="utf-8") as fh:
            return fh.read()

    def test_typed_messages_of_the_day_in_india_time(self):
        self.session("aaaa1111", [
            entry("2026-01-04T19:00:00Z", CMD.format("plan-and-chore")),         # 5 Jan 00:30 IST
            entry("2026-01-04T19:05:00Z", "Use SonoScape in the example"),
            entry("2026-01-04T19:06:00Z", [{"type": "tool_result", "content": "x"}]),
            entry("2026-01-04T19:07:00Z", "<system-reminder>hook</system-reminder>"),
            entry("2026-01-04T19:08:00Z", "summary", isCompactSummary=True),
            entry("2026-01-05T20:00:00Z", "next day"),                           # 6 Jan IST
        ])
        self.session("bbbb2222", [entry("2026-01-05T04:00:00Z", CMD.format("build-and-test")),
                                  entry("2026-01-05T04:01:00Z", "not mine")])
        text = self.collect("plan", "2026-01-05")
        self.assertIn("1 session(s), 2 typed message(s)", text)
        self.assertIn("--- 00:30 aaaa1111\n/plan-and-chore", text)
        self.assertIn("--- 00:35 aaaa1111\nUse SonoScape", text)
        self.assertNotIn("next day", text)
        self.assertNotIn("not mine", text)

    def test_pastes_are_marked_not_copied(self):
        self.session("cccc3333", [entry("2026-01-05T04:00:00Z", CMD.format("build-and-test")),
                                  entry("2026-01-05T04:02:00Z",
                                        'Please fix <pasted_content id="1">line one\nline two</pasted_content> thanks')])
        text = self.collect("build", "2026-01-05")
        self.assertIn("Please fix [pasted, 2 lines] thanks", text)
        self.assertNotIn("line one", text)

    def test_build_session_in_worktree_folder(self):
        self.session("dddd4444", [entry("2026-01-05T04:00:00Z", CMD.format("build"))],
                     folder=self.folder + "--claude-worktrees-build")
        self.assertIn("1 session(s)", self.collect("parallel", "2026-01-05"))
        self.assertIn("0 session(s)", self.collect("build", "2026-01-05"))

    def test_missing_lists_days_without_a_heading(self):
        self.session("eeee5555", [entry("2026-11-28T04:00:00Z", CMD.format("plan-and-chore")),
                                  entry("2026-11-30T04:00:00Z", "more"),
                                  entry("2026-12-01T04:00:00Z", "more")])
        with open(os.path.join(self.root, "docs", dm.RETRO["plan"]), "w", encoding="utf-8") as fh:
            fh.write("# Retros\n\n## 30 Nov 2026 — 2 corrections\n")
        printed = []
        dm.print = printed.append
        try:
            dm.main(["plan", "--missing"], folder=self.folder, root=self.root, today=date(2026, 12, 3))
        finally:
            del dm.print
        self.assertEqual(printed, ["missing: 1 Dec 2026"])  # 28 Nov is before the start: in the archive


if __name__ == "__main__":
    unittest.main()
