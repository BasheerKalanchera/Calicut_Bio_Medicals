"""Tests for sessions.py. Run: python -I -X utf8 .claude/hooks/test_sessions.py
All session ids, transcripts and topics here are made up."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "sessions.py")


def typed(text):
    return {"type": "user", "timestamp": "2026-01-05T09:00:00Z", "message": {"content": text}}


class Sessions(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        (self.root / ".git").mkdir()
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root))

    def transcript(self, name, first=None):
        # Session "b" is started as ./PC2 ("/plan-and-chore 2"); every other name as ./PC1.
        if first is None:
            first = "/plan-and-chore 2" if name == "b" else "/plan-and-chore 1"
        path = self.root / f"{name}.jsonl"
        path.write_text(json.dumps(typed(first)) + "\n", encoding="utf-8")
        return str(path)

    def hook(self, session_id, transcript, prompt="hello", event="UserPromptSubmit"):
        data = {"hook_event_name": event, "session_id": session_id,
                "transcript_path": transcript, "prompt": prompt, "cwd": str(self.root)}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, "hook"], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8", env=self.env, check=True).stdout
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""

    def cmd(self, *args):
        return subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, *args], capture_output=True,
                              text=True, encoding="utf-8", env=self.env, cwd=str(self.root))

    def entry(self, session_id):
        return json.loads((self.root / ".claude" / "sessions" / f"{session_id}.json").read_text(encoding="utf-8"))

    def test_alone_is_session_1_and_silent(self):
        self.assertEqual(self.hook("a", self.transcript("a")), "")
        self.assertEqual(self.entry("a")["slot"], 1)

    def test_second_session_gets_2_and_both_see_each_other(self):
        ta, tb = self.transcript("a"), self.transcript("b")
        self.hook("a", ta)
        b = self.hook("b", tb)
        self.assertIn("you are Plan & Chore 2", b)
        self.assertIn("Also running: Plan & Chore 1", b)
        self.assertIn("Tell Basheer", b)
        a = self.hook("a", ta)
        self.assertIn("you are Plan & Chore 1", a)
        self.assertIn("Also running: Plan & Chore 2", a)
        self.assertNotIn("Tell Basheer", a)

    def test_other_session_kinds_not_registered(self):
        self.hook("a", self.transcript("a"))
        self.assertEqual(self.hook("b", self.transcript("b", "/build-and-test")), "")
        self.assertFalse((self.root / ".claude" / "sessions" / "b.json").exists())

    def test_first_prompt_before_transcript_has_it(self):
        self.hook("a", self.transcript("a"))
        empty = self.root / "b.jsonl"
        empty.write_text("", encoding="utf-8")
        self.assertIn("you are Plan & Chore 2", self.hook("b", str(empty), prompt="/plan-and-chore 2 restarted"))

    def test_session_end_frees_the_number(self):
        ta, tb, tc = self.transcript("a"), self.transcript("b"), self.transcript("c")
        self.hook("a", ta)
        self.hook("b", tb)
        self.hook("a", ta, event="SessionEnd")
        self.assertFalse((self.root / ".claude" / "sessions" / "a.json").exists())
        self.assertEqual(self.hook("b", tb), "")
        self.assertIn("you are Plan & Chore 1", self.hook("c", tc))

    def test_idle_over_4_hours_is_not_running(self):
        ta, tb = self.transcript("a"), self.transcript("b")
        self.hook("a", ta)
        old = time.time() - 4 * 3600 - 60
        os.utime(ta, (old, old))
        self.assertEqual(self.hook("b", tb), "")
        self.assertFalse((self.root / ".claude" / "sessions" / "a.json").exists())
        self.assertEqual(self.entry("b")["slot"], 2)  # a number comes from ./PC2, not from what is free

    def test_idle_under_4_hours_still_running(self):
        ta, tb = self.transcript("a"), self.transcript("b")
        self.hook("a", ta)
        old = time.time() - 3 * 3600
        os.utime(ta, (old, old))
        self.assertIn("Also running: Plan & Chore 1", self.hook("b", tb))

    def test_topic_shown_to_the_other(self):
        ta, tb = self.transcript("a"), self.transcript("b")
        self.hook("a", ta)
        self.hook("b", tb)
        r = self.cmd("topic", "1", "SonoScape explainer videos")
        self.assertEqual(r.returncode, 0, r.stderr)
        b = self.hook("b", tb)
        self.assertIn("working on: SonoScape explainer videos", b)
        self.assertIn("Your topic is not set", b)
        self.assertNotIn("Your topic is not set", self.hook("a", ta))

    def test_renumber_by_hand(self):
        ta, tb = self.transcript("a"), self.transcript("b")
        self.hook("a", ta)
        self.hook("b", tb)
        self.assertNotEqual(self.cmd("slot", "1", "2").returncode, 0)  # 2 is taken
        self.hook("b", tb, event="SessionEnd")
        self.assertEqual(self.cmd("slot", "1", "2").returncode, 0)
        self.assertEqual(self.entry("a")["slot"], 2)
        self.assertIn("you are Plan & Chore 1", self.hook("c", self.transcript("c")))

    def test_list(self):
        self.assertIn("no live", self.cmd("list").stdout)
        self.hook("a", self.transcript("a"))
        self.assertIn("Plan & Chore 1", self.cmd("list").stdout)

    def note(self, slot, text):
        name = "session-handover-plan.md" if slot == 1 else f"session-handover-plan-{slot}.md"
        path = self.root / ".claude" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def note_cmd(self, session_id):
        return subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, "note"],
                              input=json.dumps({"session_id": session_id}), capture_output=True,
                              text=True, encoding="utf-8", env=self.env, check=True).stdout.strip()

    def test_start_command_shows_the_note_for_its_number(self):
        self.note(1, "# Handover\n- main item\n")
        self.note(2, "# Handover 2\n- second item\n")
        self.assertIn("- main item", self.hook("a", self.transcript("a"), prompt="/plan-and-chore"))
        b = self.hook("b", self.transcript("b"), prompt="/plan-and-chore")
        self.assertIn("- second item", b)
        self.assertNotIn("- main item", b)
        self.assertNotIn("- second item", self.hook("b", self.transcript("b"), prompt="carry on"))

    def test_chores_only_in_session_1(self):
        self.assertNotIn("skip the plan-and-chore skill's chore check",
                         self.hook("a", self.transcript("a"), prompt="/plan-and-chore"))
        b = self.hook("b", self.transcript("b"), prompt="/plan-and-chore")
        self.assertIn("skip the plan-and-chore skill's chore check", b)
        self.assertIn("to-plan-and-chore-2.md", b)

    def test_missing_note_2_is_to_be_created(self):
        self.hook("a", self.transcript("a"))
        self.assertIn("does not exist yet", self.hook("b", self.transcript("b"), prompt="/plan-and-chore"))

    def test_big_note_says_read_it(self):
        self.note(1, "# Handover\n" + "- x\n" * 3000)
        self.assertIn("NOTE TOO BIG", self.hook("a", self.transcript("a"), prompt="/plan-and-chore"))

    def test_recent_note_2_mentioned_not_offered(self):
        self.note(2, "# Handover 2\n- open item\n- another\n")
        a = self.hook("a", self.transcript("a"), prompt="/plan-and-chore")
        self.assertIn("Plan & Chore 2's note: 2 open line(s)", a)
        self.assertNotIn("Leftover note", a)
        self.assertNotIn("Plan & Chore 2's note", self.hook("a", self.transcript("a")))  # first message only

    def test_leftover_note_2_offered_after_3_days(self):
        self.note(2, "# Handover 2\n- open item\n- another\n")
        old = time.time() - 4 * 86400
        path = Path(self.root) / ".claude" / "session-handover-plan-2.md"
        os.utime(path, (old, old))
        a = self.hook("a", self.transcript("a"), prompt="/plan-and-chore")
        self.assertIn("Leftover note", a)
        self.assertIn("2 open line(s)", a)
        self.assertNotIn("Leftover note", self.hook("a", self.transcript("a")))  # first message only

    def test_no_leftover_when_note_2_empty_or_session_2_running(self):
        self.note(2, "# Handover 2\n_nothing open_\n")
        self.assertNotIn("Leftover note", self.hook("a", self.transcript("a"), prompt="/plan-and-chore"))
        self.note(2, "# Handover 2\n- open item\n")
        self.hook("b", self.transcript("b"))  # b is 2
        self.hook("a", self.transcript("a"), event="SessionEnd")
        self.assertNotIn("Leftover note", self.hook("c", self.transcript("c"), prompt="/plan-and-chore"))

    def test_note_command_after_summary(self):
        self.hook("a", self.transcript("a"))
        self.hook("b", self.transcript("b"))
        self.assertTrue(self.note_cmd("a").endswith(".claude/session-handover-plan.md"))
        self.assertTrue(self.note_cmd("b").endswith(".claude/session-handover-plan-2.md"))
        self.assertTrue(self.note_cmd("unknown").endswith(".claude/session-handover-plan.md"))

    # ---- step 4: plan lock ----
    def guard(self, session_id, tool, **tool_input):
        data = {"hook_event_name": "PreToolUse", "session_id": session_id, "tool_name": tool,
                "tool_input": tool_input, "cwd": str(self.root)}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, "guard"], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8", env=self.env, check=True).stdout
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if out.strip() else ""

    def two(self):
        self.hook("a", self.transcript("a"))
        self.hook("b", self.transcript("b"))

    def plan(self, name="docs/SonoScape-Demo-Implementation-Plan.md"):
        return str(self.root / name)

    def test_first_editor_owns_the_plan(self):
        self.two()
        self.assertEqual(self.guard("a", "Edit", file_path=self.plan()), "")
        self.assertEqual(self.entry("a")["claims"], ["docs/SonoScape-Demo-Implementation-Plan.md"])
        self.assertEqual(self.guard("a", "Write", file_path=self.plan()), "")  # owner carries on
        why = self.guard("b", "Edit", file_path=self.plan())
        self.assertIn("belongs to Plan & Chore 1", why)
        self.assertIn("hand it over", why)

    def test_shared_files_and_non_docs_never_claimed(self):
        self.two()
        for name in ("docs/Progress-Archive-2026-01.md", "docs/Backlog.md", "docs/Process-Improvements.md",
                     "docs/Session-Retro-Plan-and-Chore.md", ".claude/session-handover-plan.md",
                     "scripts/x.py"):
            self.assertEqual(self.guard("a", "Edit", file_path=str(self.root / name)), "")
            self.assertEqual(self.guard("b", "Edit", file_path=str(self.root / name)), "", name)
        self.assertEqual(self.entry("a")["claims"], [])

    def test_shell_writes_count(self):
        self.two()
        self.guard("a", "Bash", command="cat >> docs/SonoScape-Demo-Implementation-Plan.md <<'EOF'\nx\nEOF")
        self.assertIn("docs/SonoScape-Demo-Implementation-Plan.md", self.entry("a")["claims"])
        for cmd in ("echo x > docs/SonoScape-Demo-Implementation-Plan.md",
                    "echo x | tee -a docs/SonoScape-Demo-Implementation-Plan.md",
                    f"echo x >> '{self.plan()}'"):
            self.assertIn("belongs to Plan & Chore 1", self.guard("b", "Bash", command=cmd), cmd)
        self.assertIn("belongs", self.guard(
            "b", "PowerShell", command="Set-Content -Path docs/SonoScape-Demo-Implementation-Plan.md -Value x"))
        self.assertEqual(self.guard("b", "Bash", command="grep x docs/SonoScape-Demo-Implementation-Plan.md 2>/dev/null"), "")

    def test_staging_a_claimed_file_whole_refused(self):
        self.two()
        self.guard("a", "Edit", file_path=self.plan())
        why = self.guard("b", "Bash", command="python .claude/tools/stage_docs.py plan2 --whole "
                                              "docs/SonoScape-Demo-Implementation-Plan.md --archive x")
        self.assertIn("may not stage", why)
        self.assertIn("may not stage", self.guard("b", "Bash", command="git add docs/SonoScape-Demo-Implementation-Plan.md && git status"))
        self.assertEqual(self.guard("b", "Bash", command="git add docs/Other-Implementation-Plan.md"), "")

    def test_claim_freed_when_owner_ends_or_idles(self):
        self.two()
        self.guard("a", "Edit", file_path=self.plan())
        self.hook("a", self.transcript("a"), event="SessionEnd")
        self.assertEqual(self.guard("b", "Edit", file_path=self.plan()), "")
        self.assertIn("docs/SonoScape-Demo-Implementation-Plan.md", self.entry("b")["claims"])

    def test_handover_moves_the_claim(self):
        self.two()
        self.guard("a", "Edit", file_path=self.plan())
        r = self.cmd("handover", "docs/SonoScape-Demo-Implementation-Plan.md", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.guard("b", "Edit", file_path=self.plan()), "")
        self.assertIn("belongs to Plan & Chore 2", self.guard("a", "Edit", file_path=self.plan()))
        self.assertNotEqual(self.cmd("handover", "docs/Backlog.md", "2").returncode, 0)

    def test_other_session_kinds_not_locked(self):
        self.two()
        self.guard("a", "Edit", file_path=self.plan())
        self.assertEqual(self.guard("build-test-session", "Edit", file_path=self.plan()), "")

    # ---- numbers from ./PC1 and ./PC2 (Harness review, 13 Dec 2026) ----
    def test_13_dec_new_session_not_removed_before_its_transcript_exists(self):
        missing = str(self.root / "b-not-yet.jsonl")
        self.hook("b", missing, prompt="/plan-and-chore 2")
        self.assertIn("Plan & Chore 2", self.cmd("list").stdout)  # a second read keeps it
        a = self.hook("a", self.transcript("a"), prompt="/plan-and-chore 1")
        self.assertIn("you are Plan & Chore 1", a)
        self.assertNotIn("Number clash", a)
        self.assertEqual(self.entry("b")["slot"], 2)

    def test_missing_transcript_removed_4_hours_after_start(self):
        self.hook("b", str(self.root / "never.jsonl"), prompt="/plan-and-chore 2")
        e = self.entry("b")
        e["started"] = "2020-01-01T09:00:00"
        (self.root / ".claude" / "sessions" / "b.json").write_text(json.dumps(e), encoding="utf-8")
        self.assertIn("no live", self.cmd("list").stdout)

    def test_refresh_of_2_while_1_is_closed_stays_2(self):
        self.note(2, "# Handover 2\n- second item\n")
        self.hook("a", self.transcript("a"))
        self.hook("b", self.transcript("b"))
        self.hook("a", self.transcript("a"), event="SessionEnd")
        self.hook("b", self.transcript("b"), event="SessionEnd")
        c = self.hook("c", self.transcript("c", "/plan-and-chore 2"), prompt="/plan-and-chore 2")
        self.assertEqual(self.entry("c")["slot"], 2)
        self.assertIn("- second item", c)
        self.assertIn("skip the plan-and-chore skill's chore check", c)

    def test_no_number_means_1(self):
        self.hook("a", self.transcript("a", "/plan-and-chore"))
        self.assertEqual(self.entry("a")["slot"], 1)

    def test_number_read_from_stored_command(self):
        path = self.root / "s.jsonl"
        stored = ("<command-message>plan-and-chore</command-message>\n<command-name>/plan-and-chore"
                  "</command-name>\n<command-args>2 restarted</command-args>")
        path.write_text(json.dumps(typed(stored)) + "\n", encoding="utf-8")
        self.hook("s", str(path))
        self.assertEqual(self.entry("s")["slot"], 2)

    def test_same_number_twice_asks_basheer(self):
        self.hook("a", self.transcript("a"))
        c = self.hook("c", self.transcript("c"))
        self.assertIn("Number clash: Plan & Chore 1", c)
        self.assertIn("drop-older 1", c)
        r = self.cmd("drop-older", "1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.root / ".claude" / "sessions" / "a.json").exists())
        self.assertNotIn("Number clash", self.hook("c", self.transcript("c")))
        self.assertNotEqual(self.cmd("drop-older", "1").returncode, 0)  # only one left

    def test_changed_number_is_told_once(self):
        self.two()
        self.assertEqual(self.cmd("slot", "2", "3").returncode, 0)
        b = self.hook("b", self.transcript("b"))
        self.assertIn("was Plan & Chore 2 and is now Plan & Chore 3", b)
        self.assertNotIn("Your number changed", self.hook("b", self.transcript("b")))

    def test_bad_input_is_silent(self):
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT, "hook"], input="not json",
                           capture_output=True, text=True, env=self.env)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
