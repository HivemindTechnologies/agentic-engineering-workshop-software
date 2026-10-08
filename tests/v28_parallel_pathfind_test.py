"""SPEC.v28.M0-python / M0-scala — pathfind artifact."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATHFIND = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"


class PathfindPythonM0(unittest.TestCase):
    def test_happy_inventory_and_classify(self):
        """SPEC.v28.M0-python.AC-happy-inventory-and-classify / SPEC.v28.M0-python.AC1"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("unittest discover", text)
        self.assertIn("parallel-safe", text)
        self.assertIn("serial-required", text)
        self.assertIn("live", text.lower())

    def test_happy_runner_decision(self):
        """SPEC.v28.M0-python.AC-happy-runner-decision / SPEC.v28.M0-python.AC2"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("ProcessPoolExecutor", text)
        self.assertIn("pytest", text.lower())
        self.assertIn("stdlib", text.lower())

    def test_happy_max_parallelism_4(self):
        """SPEC.v28.M0-python.AC-happy-max-parallelism-4 / SPEC.v28.M0-python.AC3"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("HIVEMIND_TEST_WORKERS", text)
        self.assertIn("min(4", text)
        self.assertIn("Default max parallelism: 4", text)

    def test_happy_baseline_link(self):
        """SPEC.v28.M0-python.AC-happy-baseline-link / SPEC.v28.M0-python.AC4"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("157.37", text)
        self.assertIn("Reference: Baseline timings", text)
        self.assertTrue(BASELINE.is_file())

    def test_happy_race_risks_named(self):
        """SPEC.v28.M0-python.AC-happy-race-risks-named / SPEC.v28.M0-python.AC5"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("Shared cwd", text)
        self.assertIn("Fixed paths", text)
        self.assertIn("env", text.lower())

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M0-python.AC-happy-unit-or-fixture / SPEC.v28.M0-python.AC6"""
        self.assertTrue(PATHFIND.is_file())
        text = PATHFIND.read_text(encoding="utf-8")
        for keyword in (
            "Inventory",
            "Classification",
            "Runner decision",
            "Max parallelism",
            "Baseline link",
            "Race risks",
        ):
            self.assertIn(keyword, text)


class PathfindScalaM0(unittest.TestCase):
    def test_happy_inventory_and_classify(self):
        """SPEC.v28.M0-scala.AC-happy-inventory-and-classify / SPEC.v28.M0-scala.AC1"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("## Scala", text)
        self.assertIn("sbt -batch test", text)
        self.assertIn("munit", text.lower())

    def test_happy_runner_decision(self):
        """SPEC.v28.M0-scala.AC-happy-runner-decision / SPEC.v28.M0-scala.AC2"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("parallelExecution", text)
        self.assertIn("stock sbt", text.lower())

    def test_happy_max_parallelism_4(self):
        """SPEC.v28.M0-scala.AC-happy-max-parallelism-4 / SPEC.v28.M0-scala.AC3"""
        text = PATHFIND.read_text(encoding="utf-8")
        # Scala section repeats the cap policy.
        scala = text.split("## Scala", 1)[1]
        self.assertIn("4", scala)

    def test_happy_baseline_link(self):
        """SPEC.v28.M0-scala.AC-happy-baseline-link / SPEC.v28.M0-scala.AC4"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("2.80", text)

    def test_happy_outer_sbt_scope(self):
        """SPEC.v28.M0-scala.AC-happy-outer-sbt-scope / SPEC.v28.M0-scala.AC5"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("spec-check-scala", text)
        self.assertIn("deferred", text.lower())

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M0-scala.AC-happy-unit-or-fixture / SPEC.v28.M0-scala.AC6"""
        text = PATHFIND.read_text(encoding="utf-8")
        self.assertIn("Outer sbt helpers", text)
        self.assertIn("Race risks", text)


if __name__ == "__main__":
    unittest.main()
