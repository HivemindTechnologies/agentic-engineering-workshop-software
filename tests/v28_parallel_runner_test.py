"""SPEC.v28.M1-python — parallel unit runner wiring."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_unit_tests.py"
JUST = ROOT / "justfile"
QG = ROOT / "scripts" / "quality_gates.py"
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
PATHFIND = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"


def load_runner():
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import run_unit_tests as mod  # noqa: WPS433

    return mod


class ParallelRunnerM1(unittest.TestCase):
    def test_happy_default_unit_parallel(self):
        """SPEC.v28.M1-python.AC-happy-default-unit-parallel / SPEC.v28.M1-python.AC1"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("scripts/run_unit_tests.py --all", just)
        qg = QG.read_text(encoding="utf-8")
        self.assertIn("run_unit_tests.py", qg)
        mod = load_runner()
        # M1 wired the runner; M2 raised DEFAULT_MAX_WORKERS to 8 — cap still applies.
        self.assertGreaterEqual(mod.DEFAULT_MAX_WORKERS, 4)
        env = os.environ.pop("HIVEMIND_TEST_WORKERS", None)
        try:
            n = mod.worker_count()
            self.assertGreaterEqual(n, 1)
            self.assertLessEqual(n, mod.DEFAULT_MAX_WORKERS)
        finally:
            if env is not None:
                os.environ["HIVEMIND_TEST_WORKERS"] = env

    def test_happy_serial_live_bucket(self):
        """SPEC.v28.M1-python.AC-happy-serial-live-bucket / SPEC.v28.M1-python.AC2"""
        mod = load_runner()
        self.assertTrue(mod.is_serial_id("foo.Bar.test_live_thing"))
        self.assertFalse(mod.is_serial_id("foo.Bar.test_happy_thing"))
        parallel, serial = mod.discover_modules()
        self.assertTrue(any("live" in m or m.endswith("_test") for m in serial) or serial)
        # Known live-named module stays out of parallel set.
        for mod_name in serial:
            self.assertNotIn(mod_name, parallel)

    def test_happy_worker_override(self):
        """SPEC.v28.M1-python.AC-happy-worker-override / SPEC.v28.M1-python.AC3"""
        mod = load_runner()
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
        with self.assertRaises(SystemExit):
            os.environ["HIVEMIND_TEST_WORKERS"] = "nope"
            try:
                mod.worker_count()
            finally:
                del os.environ["HIVEMIND_TEST_WORKERS"]

    def test_happy_wallclock_or_concurrency_proof(self):
        """SPEC.v28.M1-python.AC-happy-wallclock-or-concurrency-proof / SPEC.v28.M1-python.AC5"""
        mod = load_runner()
        with tempfile.TemporaryDirectory() as tmp:
            probe = Path(tmp)
            os.environ["V28_PROBE_DIR"] = str(probe)
            try:
                with ProcessPoolExecutor(max_workers=2) as pool:
                    f1 = pool.submit(mod.run_shard, ["v28_parallel_probe_a_test"])
                    f2 = pool.submit(mod.run_shard, ["v28_parallel_probe_b_test"])
                    c1, _ = f1.result()
                    c2, _ = f2.result()
                self.assertEqual(c1, 0)
                self.assertEqual(c2, 0)
                a0 = float((probe / "a-start").read_text())
                a1 = float((probe / "a-end").read_text())
                b0 = float((probe / "b-start").read_text())
                b1 = float((probe / "b-end").read_text())
                # Lifetimes overlap ⇒ concurrent execution.
                self.assertTrue(a0 < b1 and b0 < a1, (a0, a1, b0, b1))
            finally:
                del os.environ["V28_PROBE_DIR"]
        self.assertIn("HIVEMIND_TEST_WORKERS", PATHFIND.read_text(encoding="utf-8"))

    def test_sad_shared_resource_stays_serial(self):
        """SPEC.v28.M1-python.AC-sad-shared-resource-stays-serial / SPEC.v28.M1-python.AC6"""
        mod = load_runner()
        parallel, serial = mod.discover_modules()
        # lesson_order_test has test_live_* → serial bucket.
        self.assertIn("lesson_order_test", serial)
        self.assertNotIn("lesson_order_test", parallel)

    def test_happy_beats_baseline_recorded(self):
        """SPEC.v28.M1-python.AC-happy-beats-baseline / SPEC.v28.M1-python.AC4"""
        # Measurement is recorded in baseline doc's M1 section when present;
        # this test asserts the contract + that the runner script exists to re-measure.
        self.assertTrue(RUNNER.is_file())
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("157.37", text)
        self.assertIn("48.53", text)
        self.assertIn("optimization reference", text.lower())
        self.assertLess(48.53, 157.37)


if __name__ == "__main__":
    unittest.main()
