#!/usr/bin/env python3
"""Tests for tools/lean_os.py. Run: python3 -m unittest discover -s tests -v"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(ROOT, "tools", "lean_os.py")


def run(*args):
    return subprocess.run([sys.executable, CLI, *args], capture_output=True, text=True)


class LeanOsTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.board = os.path.join(self.dir, "board.md")
        self.assertEqual(run("init", self.board).returncode, 0)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def text(self):
        with open(self.board, encoding="utf-8") as f:
            return f.read()

    def test_init_refuses_overwrite(self):
        self.assertEqual(run("init", self.board).returncode, 2)

    def test_morning_standup(self):
        r = run("standup", self.board, "--agent", "Systems", "--safety", "None",
                "--quality", "Links checked", "--delivery", "Ship v2", "--date", "2026-01-05")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("2026-01-05 | Systems | Safety: None | Quality: Links checked + Waste: None | Delivery: Ship v2", self.text())
        self.assertEqual(run("validate", self.board).returncode, 0)

    def test_evening_standup(self):
        r = run("standup", self.board, "--agent", "Ops", "--safety", "None", "--quality", "3 of 3 closed",
                "--delivery", "Metrics card", "--evening", "--date", "2026-01-05")
        self.assertEqual(r.returncode, 0, r.stderr)
        body = self.text()
        evening = body.split("## Daily 5 PM Evening SQD Wrap-Up")[1]
        self.assertIn("Quality: 3 of 3 closed | Delivery: Metrics card", evening)

    def test_pipe_in_field_rejected(self):
        r = run("standup", self.board, "--agent", "A|B", "--safety", "x", "--quality", "y", "--delivery", "z")
        self.assertEqual(r.returncode, 2)

    def test_bad_date_rejected(self):
        r = run("standup", self.board, "--agent", "A", "--safety", "x", "--quality", "y", "--delivery", "z", "--date", "Jan 5")
        self.assertEqual(r.returncode, 2)

    def test_dry_run_does_not_write(self):
        before = self.text()
        r = run("standup", self.board, "--agent", "A", "--safety", "x", "--quality", "y", "--delivery", "z", "--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertIn("[dry-run]", r.stdout)
        self.assertEqual(before, self.text())

    def test_andon_prints_alert_and_logs(self):
        r = run("andon", self.board, "--agent", "Systems", "--issue", "Broken link", "--action", "Approve fix")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ANDON | Systems | Broken link | Approve fix", r.stdout)
        self.assertIn("| Systems | Broken link | Broken link | HALTED | Pending", self.text())
        self.assertEqual(run("validate", self.board).returncode, 0)

    def test_noise_threshold(self):
        for i in range(4):
            r = run("andon", self.board, "--agent", "Ops", "--issue", "Issue %d" % i, "--action", "Review")
        self.assertIn("NOISE-THROTTLE", r.stdout)

    def test_verify_defect_raises_andon(self):
        r = run("verify", self.board, "--checker", "Ops", "--owner", "Systems", "--deliverable", "README",
                "--result", "Defect found: stale link", "--date", "2026-01-05")
        self.assertEqual(r.returncode, 0)
        self.assertIn("ANDON | Ops | Defect in README", r.stdout)
        bad = run("verify", self.board, "--checker", "Ops", "--owner", "Systems", "--deliverable", "README", "--result", "maybe")
        self.assertEqual(bad.returncode, 2)

    def test_validate_detects_malformed(self):
        with open(self.board, "a", encoding="utf-8") as f:
            pass
        run("pilot", self.board, "--agent", "Systems", "--rule", "WIP limit", "--date", "2026-01-05")
        with open(self.board, encoding="utf-8") as f:
            body = f.read()
        body = body.replace("## Daily 7 AM Standup Log\n", "## Daily 7 AM Standup Log\n- 2026-01-05 | Systems | missing fields\n", 1)
        with open(self.board, "w", encoding="utf-8") as f:
            f.write(body)
        r = run("validate", self.board)
        self.assertEqual(r.returncode, 1)
        self.assertIn("malformed", r.stdout)

    def test_table_rows_are_validated(self):
        with open(self.board, encoding="utf-8") as f:
            body = f.read()
        body = body.replace("## Sign-Off Log\n", "## Sign-Off Log\n| Date | A | B | C | D | E |\n|---|---|---|---|---|---|\n| 2026-01-05 10:00 | Systems | Publish | Ops | MAYBE | note |\n", 1)
        with open(self.board, "w", encoding="utf-8") as f:
            f.write(body)
        self.assertEqual(run("validate", self.board).returncode, 1)


if __name__ == "__main__":
    unittest.main()
