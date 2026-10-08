"""SPEC.v26.M7-v2 — migrate SPEC.v2-simulation AC slugs + test bridge."""

from __future__ import annotations

import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "specs" / "SPEC.v2-simulation.md"
CHECK = ROOT / "scripts" / "spec-check"
BRIDGE = ROOT / "scripts" / "ac-bridge"
JUST = ROOT / "justfile"
FORKS = ROOT / "scripts" / "lesson-forks"
SESSION = ROOT / "scripts" / "participant-session"
JOURNEY = ROOT / "workshop" / "JOURNEY.md"


def run(cmd, *, env=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        cmd, capture_output=True, text=True, check=False, env=merged, cwd=ROOT
    )


class MigrateV2M7(unittest.TestCase):
    def test_slug_backfill(self):
        """SPEC.v26.M7-v2.AC-slug-backfill / SPEC.v26.M7-v2.AC1"""
        result = run([str(CHECK), "--strict-ac", str(SPEC)])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        boxes = re.findall(r"^- \[[ x]\] (.+)$", SPEC.read_text(encoding="utf-8"), flags=re.M)
        self.assertGreaterEqual(len(boxes), 12)
        for body in boxes:
            self.assertRegex(body, r"^[a-z0-9]+(?:-[a-z0-9]+)*: ")

    def test_test_refs_for_finished(self):
        """SPEC.v26.M7-v2.AC-test-refs-for-finished / SPEC.v26.M7-v2.AC2"""
        fqs = [
            "SPEC.v2.M1.AC-happy-simulate-reads-prompt-block",
            "SPEC.v2.M1.AC-happy-simulate-writes-session-jsonl",
            "SPEC.v2.M1.AC-happy-simulate-copies-expected-paths",
            "SPEC.v2.M1.AC-happy-simulate-expected-paths-pinned",
            "SPEC.v2.M2.AC-happy-simulate-prepares-by-default",
            "SPEC.v2.M2.AC-happy-simulate-prep-no-skips",
            "SPEC.v2.M2.AC-sad-prep-no-without-develop-git",
            "SPEC.v2.M2.AC-happy-prep-no-uses-current-tree",
            "SPEC.v2.M3.AC-sad-missing-expected-keeps-log",
            "SPEC.v2.M3.AC-happy-pass-prints-saved",
            "SPEC.v2.M3.AC-happy-claude-stream-flags",
            "SPEC.v2.M3.AC-happy-nono-develop-claude-home",
        ]
        for fq in fqs:
            with self.subTest(fq=fq):
                result = run([str(BRIDGE), "find", fq, "--roots", str(ROOT / "tests")])
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_unit_or_fixture(self):
        """SPEC.v26.M7-v2.AC-unit-or-fixture / SPEC.v26.M7-v2.AC3"""
        self.assertIn("happy-simulate-reads-prompt-block:", SPEC.read_text(encoding="utf-8"))


class SimulationV2Contracts(unittest.TestCase):
    def test_happy_simulate_reads_prompt_block(self):
        """SPEC.v2.M1.AC-happy-simulate-reads-prompt-block / SPEC.v2.M1.AC1"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('participant-session" section', just)
        self.assertIn('no prompt for $lesson', just)
        # Journey carries PROMPT TO TEST blocks for early refine lessons.
        journey = JOURNEY.read_text(encoding="utf-8")
        self.assertIn("*PROMPT TO TEST*", journey)
        result = run([str(SESSION), "section", str(JOURNEY), "refine-1"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.strip())

    def test_happy_simulate_writes_session_jsonl(self):
        """SPEC.v2.M1.AC-happy-simulate-writes-session-jsonl / SPEC.v2.M1.AC2"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('session.jsonl', just)
        self.assertIn('--log "$dest/session.jsonl"', just)

    def test_happy_simulate_copies_expected_paths(self):
        """SPEC.v2.M1.AC-happy-simulate-copies-expected-paths / SPEC.v2.M1.AC3"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("capture-result-tree", just)
        self.assertIn('"$root/scripts/capture-result-tree" "$work" "$dest"', just)

    def test_happy_simulate_expected_paths_pinned(self):
        """SPEC.v2.M1.AC-happy-simulate-expected-paths-pinned / SPEC.v2.M1.AC4"""
        expected = "docs/specs/SPEC.v1-todo-list-cli-mvp.md"
        for lesson in ("refine-1", "refine-1a", "refine-2", "refine-4"):
            result = run([str(FORKS), "paths", lesson])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), expected)
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("no expected paths for $lesson yet", just)

    def test_happy_simulate_prepares_by_default(self):
        """SPEC.v2.M2.AC-happy-simulate-prepares-by-default / SPEC.v2.M2.AC1"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('prep="{{prep}}"', just)
        self.assertIn('just prepare "$lesson"', just)
        self.assertIn('true|yes)', just)

    def test_happy_simulate_prep_no_skips(self):
        """SPEC.v2.M2.AC-happy-simulate-prep-no-skips / SPEC.v2.M2.AC2"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("prep=*)", just)
        self.assertIn("no|false)", just)
        # Default prep token is a positional; prep=no accepted as one token.
        self.assertIn('prep="${token#prep=}"', just)

    def test_sad_prep_no_without_develop_git(self):
        """SPEC.v2.M2.AC-sad-prep-no-without-develop-git / SPEC.v2.M2.AC3"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('! -d "$work/.git"', just)
        self.assertIn("no develop/ repository", just)

    def test_happy_prep_no_uses_current_tree(self):
        """SPEC.v2.M2.AC-happy-prep-no-uses-current-tree / SPEC.v2.M2.AC4"""
        # prep=no path does not call prepare; prompt still comes from the lesson arg.
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('participant-session" section "$steps" "$lesson"', just)
        # When prep is no/false, prepare is skipped (only true|yes branch calls it).
        prepare_block = just.split('just prepare "$lesson"', 1)[0]
        self.assertIn('prep" == true', prepare_block[-200:])

    def test_sad_missing_expected_keeps_log(self):
        """SPEC.v2.M3.AC-sad-missing-expected-keeps-log / SPEC.v2.M3.AC1"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('FAIL simulate $lesson', just)
        self.assertIn("received: missing", just)
        self.assertIn("expected:", just)
        self.assertIn("why:", just)
        self.assertIn('log: $dest/session.jsonl', just)

    def test_happy_pass_prints_saved(self):
        """SPEC.v2.M3.AC-happy-pass-prints-saved / SPEC.v2.M3.AC2"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('PASS simulate $lesson', just)
        self.assertIn('saved $dest', just)

    def test_happy_claude_stream_flags(self):
        """SPEC.v2.M3.AC-happy-claude-stream-flags / SPEC.v2.M3.AC3"""
        just = JUST.read_text(encoding="utf-8")
        for flag in (
            "--input-format stream-json",
            "--output-format stream-json",
            "--verbose",
            "--permission-mode bypassPermissions",
            "--permission-prompts none",
        ):
            self.assertIn(flag, just)
        self.assertIn("claude -p", just)

    def test_happy_nono_develop_claude_home(self):
        """SPEC.v2.M3.AC-happy-nono-develop-claude-home / SPEC.v2.M3.AC4"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('CLAUDE_CONFIG_DIR=$work/.claude-home', just)
        self.assertIn("nono run", just)
        self.assertIn('work="$root/develop"', just)


if __name__ == "__main__":
    unittest.main()
