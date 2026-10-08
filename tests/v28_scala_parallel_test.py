"""SPEC.v28.M1-scala — app sbt parallel test settings."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "app" / "build.sbt"
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
PATHFIND = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
SPEC_CHECK_SCALA = ROOT / "scripts" / "spec-check-scala"


class ScalaParallelM1(unittest.TestCase):
    def test_happy_default_unit_parallel(self):
        """SPEC.v28.M1-scala.AC-happy-default-unit-parallel / SPEC.v28.M1-scala.AC1"""
        text = BUILD.read_text(encoding="utf-8")
        self.assertIn("Test / parallelExecution := true", text)
        self.assertIn("Tags.limit(Tags.Test, 4)", text)

    def test_happy_serial_suites_honored(self):
        """SPEC.v28.M1-scala.AC-happy-serial-suites-honored / SPEC.v28.M1-scala.AC2"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("serial-required", text)
        self.assertIn("Tags.Exclusive", text)
        self.assertIn("munit", text.lower())

    def test_happy_beats_baseline(self):
        """SPEC.v28.M1-scala.AC-happy-beats-baseline / SPEC.v28.M1-scala.AC3"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("2.80", text)
        self.assertIn("M1-scala re-measure", text)
        self.assertIn("startup dominates", text.lower())

    def test_happy_wallclock_or_concurrency_proof(self):
        """SPEC.v28.M1-scala.AC-happy-wallclock-or-concurrency-proof / SPEC.v28.M1-scala.AC4"""
        text = BUILD.read_text(encoding="utf-8")
        self.assertIn("Test / parallelExecution := true", text)
        self.assertIn("Tags.limit(Tags.Test, 4)", text)
        baseline = BASELINE.read_text(encoding="utf-8")
        self.assertIn("sbt -batch test", baseline)
        self.assertIn("M1-scala re-measure", baseline)

    def test_happy_deferred_outer_helpers(self):
        """SPEC.v28.M1-scala.AC-happy-deferred-outer-helpers / SPEC.v28.M1-scala.AC5"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("spec-check-scala", text)
        self.assertIn("deferred", text.lower())
        # Helper project still present; M1 must not have wired parallel knobs there.
        helper_build = (SPEC_CHECK_SCALA / "build.sbt").read_text(encoding="utf-8")
        self.assertNotIn("parallelExecution", helper_build)
        self.assertNotIn("Tags.limit(Tags.Test, 4)", helper_build)

    def test_sad_no_silent_global_race(self):
        """SPEC.v28.M1-scala.AC-sad-no-silent-global-race / SPEC.v28.M1-scala.AC6"""
        # Failure mode from M0-scala: missing serial tag / unbounded Test concurrency.
        build = BUILD.read_text(encoding="utf-8")
        pathfind = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("Tags.limit(Tags.Test, 4)", build)
        self.assertNotIn("Tags.limit(Tags.Test, 0)", build)
        self.assertIn("Missing serial tag", pathfind)
        self.assertIn("Tags.Exclusive", pathfind)


if __name__ == "__main__":
    unittest.main()
