"""Tests for uat_guard.py (rule cut-down step 2, 2026-12-15).
Run: python -I -X utf8 .claude/hooks/test_uat_guard.py
File names, messages and scripts here are made up."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "uat_guard.py")
ASK = "Shall I run reads_uat.py now? It reads UAT counts, read-only."


def transcript(folder, turns):
    """turns: list of ("user"|"assistant"|"tool_result"|"notice", text)."""
    path = os.path.join(folder, "t.jsonl")
    with open(path, "w", encoding="utf-8") as fh:
        for kind, text in turns:
            if kind == "assistant":
                e = {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}
            elif kind == "tool_result":
                e = {"type": "user", "message": {"content": [{"type": "tool_result", "content": text}]}}
            elif kind == "notice":
                e = {"type": "user", "message": {"content": "<task-notification>" + text}}
            else:
                e = {"type": "user", "message": {"content": text}}
            fh.write(json.dumps(e) + "\n")
    return path


class Guard(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        with open(os.path.join(self.dir, "reads_uat.py"), "w", encoding="utf-8") as fh:
            fh.write('ENV = REPO / "backend" / ".env.uat"\n')
        with open(os.path.join(self.dir, "uat_piles.py"), "w", encoding="utf-8") as fh:
            fh.write("from reads_uat import ENV\n")
        with open(os.path.join(self.dir, "dev_only.py"), "w", encoding="utf-8") as fh:
            fh.write('ENV = REPO / "backend" / ".env"\n')

    def run_guard(self, turns, command=None, tool="Bash", url=None):
        data = {"tool_name": tool, "cwd": self.dir, "transcript_path": transcript(self.dir, turns),
                "tool_input": {"url": url} if url else {"command": command}}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8").stdout
        return bool(out.strip()) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"

    # --- what counts as touching UAT -------------------------------------
    def test_refused_without_yes(self):
        no = [("assistant", ASK), ("user", "We can send pdf instead")]  # P119, 1 Dec
        for cmd in ["python reads_uat.py out.txt",
                    "python -I -X utf8 uat_piles.py out.txt",
                    f"python {self.dir}/reads_uat.py",
                    "psql \"$(grep URL backend/.env.uat)\"",
                    "powershell -File scripts/backup_uat.ps1",
                    "ls docs; P=python.exe; $P -I -X utf8 reads_uat.py out.txt",
                    "timeout 300 python uat_piles.py out.txt"]:
            with self.subTest(cmd=cmd):
                self.assertTrue(self.run_guard(no, cmd))

    def test_browser_refused_without_yes(self):
        no = [("assistant", "Here is the plan."), ("user", "Why is the list short?")]  # P104
        self.assertTrue(self.run_guard(no, tool="mcp__claude-in-chrome__navigate",
                                       url="https://cabio-sales-os-uat-frontend.onrender.com/login"))

    def test_not_uat_goes_through(self):
        no = [("assistant", "Done."), ("user", "What next?")]
        for cmd in ["python dev_only.py", "git status", "ls docs",
                    "git commit -m \"guard for .env.uat commands\"",
                    "python .claude/hooks/test_uat_guard.py",
                    "grep -rl env.uat scripts/",
                    "head -20 uat_piles.py; grep -n ENV reads_uat.py",
                    "cp reads_uat.py copy.py"]:
            with self.subTest(cmd=cmd):
                self.assertFalse(self.run_guard(no, cmd))
        self.assertFalse(self.run_guard(no, tool="mcp__claude-in-chrome__navigate",
                                        url="http://localhost:5173/"))

    def test_text_only_written_to_a_file_goes_through(self):
        # 15 Dec false alarm: an archive note naming the UAT file and a script was refused
        no = [("assistant", "Done."), ("user", "What next?")]
        note = "cat >> notes.md <<'EOF'\nRefuses `backend/.env.uat` and `backup_uat.ps1.\nEOF\ntail -3 notes.md"
        self.assertFalse(self.run_guard(no, note))
        self.assertFalse(self.run_guard(no, "ls; cat <<EOF > n.md\npython reads_uat.py\nEOF"))
        # ...but a here-document fed to python is code that runs, so it is still checked
        code = "python - <<'EOF'\nopen('backend/.env.uat').read()\nEOF"
        self.assertTrue(self.run_guard(no, code))

    def test_refusal_names_the_script_cleanly(self):
        no = [("assistant", "Done."), ("user", "What next?")]
        data = {"tool_name": "Bash", "cwd": self.dir, "transcript_path": transcript(self.dir, no),
                "tool_input": {"command": "python `pwd`/reads_uat.py"}}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8").stdout
        self.assertIn("needs in that question: reads_uat.py.", out)

    # --- what counts as a yes --------------------------------------------
    def test_yes_to_a_uat_question_goes_through(self):
        for reply in ["yes", "Yes. Go ahead.", "go ahead", "OK, run it", "Proceed"]:
            with self.subTest(reply=reply):
                turns = [("assistant", ASK), ("user", reply), ("tool_result", "x"),
                         ("assistant", "Running it."), ("notice", "done")]
                self.assertFalse(self.run_guard(turns, "python reads_uat.py"))

    def test_yes_to_a_uat_question_naming_something_else_refused(self):
        # 15 Dec: "Yes. Go ahead." to building the UAT check is not a yes to running a UAT script
        turns = [("assistant", "Shall I build the UAT check now?"), ("user", "Yes. Go ahead.")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py"))
        turns = [("assistant", ASK), ("user", "yes")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py; python uat_piles.py"))

    def test_named_file_and_address_go_through(self):
        turns = [("assistant", "Shall I read the URL line from backend/.env.uat?"), ("user", "yes")]
        self.assertFalse(self.run_guard(turns, "grep URL backend/.env.uat | psql"))
        turns = [("assistant", "Shall I open cabio-sales-os-uat-frontend.onrender.com?"), ("user", "ok")]
        self.assertFalse(self.run_guard(turns, tool="mcp__claude-in-chrome__navigate",
                                        url="https://cabio-sales-os-uat-frontend.onrender.com/login"))

    def test_yes_to_something_else_refused(self):
        turns = [("assistant", "Shall I trim the handover note?"), ("user", "yes")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py"))

    def test_uat_question_in_earlier_reply_only_refused(self):
        turns = [("assistant", ASK), ("user", "Wait, first the note."),
                 ("assistant", "Note done."), ("user", "yes")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py"))

    def test_notice_is_not_a_yes(self):
        turns = [("assistant", ASK), ("notice", "yes")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py"))

    def test_pasted_yes_is_not_a_yes(self):
        turns = [("assistant", ASK), ("user", "<pasted_content id=\"a\">yes</pasted_content id=\"a\"> what is this?")]
        self.assertTrue(self.run_guard(turns, "python reads_uat.py"))

    def test_fails_open_without_transcript(self):
        data = {"tool_name": "Bash", "cwd": self.dir, "transcript_path": "",
                "tool_input": {"command": "python reads_uat.py"}}
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", SCRIPT], input=json.dumps(data),
                             capture_output=True, text=True, encoding="utf-8").stdout
        self.assertEqual(out.strip(), "")


if __name__ == "__main__":
    unittest.main(verbosity=1)
