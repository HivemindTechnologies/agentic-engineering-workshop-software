"""Concurrency probe B (SPEC.v28.M1-python)."""

from __future__ import annotations

import os
import time
import unittest
from pathlib import Path


class ParallelProbeB(unittest.TestCase):
    def test_probe_b_marks_lifetime(self):
        """SPEC.v28.M1-python.AC-happy-wallclock-or-concurrency-proof (probe B)"""
        root = Path(os.environ.get("V28_PROBE_DIR", ""))
        if not root.is_dir():
            self.skipTest("V28_PROBE_DIR not set")
        (root / "b-start").write_text(str(time.time()), encoding="utf-8")
        time.sleep(0.5)
        (root / "b-end").write_text(str(time.time()), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
