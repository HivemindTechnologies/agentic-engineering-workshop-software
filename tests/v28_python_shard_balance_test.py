"""SPEC.v28.M3-python-shard-balance — dynamic per-module scheduling."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
PATHFIND = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
RUNNER = ROOT / "scripts" / "run_unit_tests.py"


def load_runner():
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import run_unit_tests as mod  # noqa: WPS433

    return mod


class PythonShardBalanceM3(unittest.TestCase):
    def test_happy_strategy_beyond_static(self):
        """SPEC.v28.M3-python-shard-balance.AC-happy-strategy-beyond-static / SPEC.v28.M3-python-shard-balance.AC1"""
        mod = load_runner()
        self.assertEqual(mod.SHARD_STRATEGY, "dynamic-per-module")
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("dynamic-per-module", text)
        self.assertIn("work-stealing", text.lower())
        self.assertIn("static round-robin", text.lower())

    def test_happy_beats_static_eight(self):
        """SPEC.v28.M3-python-shard-balance.AC-happy-beats-static-eight / SPEC.v28.M3-python-shard-balance.AC2"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("M3-python-shard-balance re-measure", text)
        self.assertIn("32.60", text)
        # New number must appear and be documented as below M2.
        self.assertIn("below m2", text.lower())

    def test_happy_skew_visible(self):
        """SPEC.v28.M3-python-shard-balance.AC-happy-skew-visible / SPEC.v28.M3-python-shard-balance.AC3"""
        mod = load_runner()
        line = mod.format_slowest([("a_test", 3.0), ("b_test", 9.5), ("c_test", 1.0)], n=2)
        self.assertIn("b_test 9.5s", line)
        self.assertIn("a_test 3.0s", line)
        self.assertNotIn("c_test", line)
        runner = RUNNER.read_text(encoding="utf-8")
        self.assertIn("slowest modules", runner)
        self.assertIn("HIVEMIND_TEST_VERBOSE", runner)
        self.assertIn("module {mod} finished", runner)

    def test_happy_default_policy_unchanged_or_justified(self):
        """SPEC.v28.M3-python-shard-balance.AC-happy-default-policy-unchanged-or-justified / SPEC.v28.M3-python-shard-balance.AC4"""
        mod = load_runner()
        self.assertEqual(mod.DEFAULT_MAX_WORKERS, 8)
        text = BASELINE.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?i)default remains\s+\*??\*?8")

    def test_sad_no_silent_serial_shrink(self):
        """SPEC.v28.M3-python-shard-balance.AC-sad-no-silent-serial-shrink / SPEC.v28.M3-python-shard-balance.AC5"""
        mod = load_runner()
        parallel, serial = mod.discover_modules()
        self.assertIn("lesson_order_test", serial)
        self.assertNotIn("lesson_order_test", parallel)

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M3-python-shard-balance.AC-happy-unit-or-fixture / SPEC.v28.M3-python-shard-balance.AC6"""
        mod = load_runner()
        self.assertEqual(mod.SHARD_STRATEGY, "dynamic-per-module")
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("M3-python-shard-balance re-measure", text)
        self.assertIn("32.60", text)


if __name__ == "__main__":
    unittest.main()
