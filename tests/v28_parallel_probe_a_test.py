"""Concurrency probe A (SPEC.v28.M1-python)."""

from __future__ import annotations

import os
import time
import unittest
from pathlib import Path


class ParallelProbeA(unittest.TestCase):
    def test_probe_a_marks_lifetime(self):
        """SPEC.v28.M1-python.AC-happy-wallclock-or-concurrency-proof (probe A)"""
        root = Path(os.environ.get("V28_PROBE_DIR", ""))
        if not root.is_dir():
            self.skipTest("V28_PROBE_DIR not set")
        (root / "a-start").write_text(str(time.time()), encoding="utf-8")
        time.sleep(0.5)
        (root / "a-end").write_text(str(time.time()), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
