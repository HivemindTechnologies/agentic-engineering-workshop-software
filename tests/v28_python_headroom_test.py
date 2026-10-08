"""SPEC.v28.M2-python-headroom — default 8 workers + sweep documentation."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
PATHFIND = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
SPEC = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"


def load_runner():
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import run_unit_tests as mod  # noqa: WPS433

    return mod


class PythonHeadroomM2(unittest.TestCase):
    def test_happy_sharding_named_static(self):
        """SPEC.v28.M2-python-headroom.AC-happy-sharding-named-static / SPEC.v28.M2-python-headroom.AC1"""
        # M2 documented static round-robin (historical); M3 replaced the default path.
        baseline = BASELINE.read_text(encoding="utf-8")
        pathfind = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("static", baseline.lower())
        self.assertIn("round-robin", baseline.lower())
        self.assertIn("run_unit_tests.py", pathfind)
        self.assertIn("static round-robin", pathfind.lower())

    def test_happy_worker_sweep_recorded(self):
        """SPEC.v28.M2-python-headroom.AC-happy-worker-sweep-recorded / SPEC.v28.M2-python-headroom.AC2"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("M2-python-headroom worker sweep", text)
        self.assertIn("46.00", text)
        self.assertIn("51.14", text)
        self.assertIn("32.60", text)
        self.assertIn("12", text)  # CPU count

    def test_happy_default_raised_to_8(self):
        """SPEC.v28.M2-python-headroom.AC-happy-default-raised-to-8 / SPEC.v28.M2-python-headroom.AC3"""
        mod = load_runner()
        self.assertEqual(mod.DEFAULT_MAX_WORKERS, 8)
        env = os.environ.pop("HIVEMIND_TEST_WORKERS", None)
        try:
            n = mod.worker_count()
            self.assertGreaterEqual(n, 1)
            self.assertLessEqual(n, 8)
        finally:
            if env is not None:
                os.environ["HIVEMIND_TEST_WORKERS"] = env
        os.environ["HIVEMIND_TEST_WORKERS"] = "3"
        try:
            self.assertEqual(mod.worker_count(), 3)
        finally:
            del os.environ["HIVEMIND_TEST_WORKERS"]
        with self.assertRaises(SystemExit):
            os.environ["HIVEMIND_TEST_WORKERS"] = "0"
            try:
                mod.worker_count()
            finally:
                del os.environ["HIVEMIND_TEST_WORKERS"]

    def test_happy_intent_for_further_gains(self):
        """SPEC.v28.M2-python-headroom.AC-happy-intent-for-further-gains / SPEC.v28.M2-python-headroom.AC4"""
        baseline = BASELINE.read_text(encoding="utf-8")
        spec = SPEC.read_text(encoding="utf-8")
        self.assertIn("M3-python-shard-balance", baseline)
        self.assertIn("M3-python-shard-balance", spec)
        self.assertIn("6×", baseline)

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M2-python-headroom.AC-happy-unit-or-fixture / SPEC.v28.M2-python-headroom.AC5"""
        mod = load_runner()
        self.assertEqual(mod.DEFAULT_MAX_WORKERS, 8)
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("worker sweep", text.lower())
        self.assertIn("static", text.lower())


if __name__ == "__main__":
    unittest.main()
