"""SPEC.v28.M0-baseline-* — serial wall-clock reference artifact."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"
SPEC = ROOT / "docs" / "specs" / "SPEC.v28-parallel-test-execution.md"


class BaselinePythonM0(unittest.TestCase):
    def test_happy_procedure_pinned(self):
        """SPEC.v28.M0-baseline-python.AC-happy-procedure-pinned / SPEC.v28.M0-baseline-python.AC1"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("Procedure", text)
        self.assertIn("unittest discover", text)
        self.assertIn("HIVEMIND_SHELL=outer", text)
        self.assertIn("unit-tests", text)

    def test_happy_number_recorded(self):
        """SPEC.v28.M0-baseline-python.AC-happy-number-recorded / SPEC.v28.M0-baseline-python.AC2"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("wall-clock", text.lower())
        self.assertIn("159.52", text)
        self.assertIn("157.37", text)

    def test_happy_reference_contract(self):
        """SPEC.v28.M0-baseline-python.AC-happy-reference-contract / SPEC.v28.M0-baseline-python.AC3"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("optimization reference", text.lower())
        self.assertIn("M1-python", text)

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M0-baseline-python.AC-happy-unit-or-fixture / SPEC.v28.M0-baseline-python.AC4"""
        self.assertTrue(BASELINE.is_file())
        self.assertTrue(SPEC.is_file())


class BaselineScalaM0(unittest.TestCase):
    def test_happy_procedure_pinned(self):
        """SPEC.v28.M0-baseline-scala.AC-happy-procedure-pinned / SPEC.v28.M0-baseline-scala.AC1"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("## Scala", text)
        self.assertIn("sbt -batch test", text)
        self.assertIn("cd app", text)

    def test_happy_number_recorded(self):
        """SPEC.v28.M0-baseline-scala.AC-happy-number-recorded / SPEC.v28.M0-baseline-scala.AC2"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("2.80", text)

    def test_happy_reference_contract(self):
        """SPEC.v28.M0-baseline-scala.AC-happy-reference-contract / SPEC.v28.M0-baseline-scala.AC3"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("M1-scala", text)
        self.assertIn("optimization reference", text.lower())

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M0-baseline-scala.AC-happy-unit-or-fixture / SPEC.v28.M0-baseline-scala.AC4"""
        self.assertIn("sbt test", BASELINE.read_text(encoding="utf-8"))


class BaselineHooksM0(unittest.TestCase):
    def test_happy_procedure_pinned(self):
        """SPEC.v28.M0-baseline-hooks.AC-happy-procedure-pinned / SPEC.v28.M0-baseline-hooks.AC1"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("## Hooks", text)
        self.assertIn("pre-commit", text)
        self.assertIn("unit-tests", text)

    def test_happy_number_recorded(self):
        """SPEC.v28.M0-baseline-hooks.AC-happy-number-recorded / SPEC.v28.M0-baseline-hooks.AC2"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("157.37", text)
        self.assertIn("153.09", text)

    def test_happy_ties_to_python_baseline(self):
        """SPEC.v28.M0-baseline-hooks.AC-happy-ties-to-python-baseline / SPEC.v28.M0-baseline-hooks.AC3"""
        text = BASELINE.read_text(encoding="utf-8")
        self.assertIn("Tie to Python baseline", text)
        self.assertIn("M0-baseline-python", text)

    def test_happy_unit_or_fixture(self):
        """SPEC.v28.M0-baseline-hooks.AC-happy-unit-or-fixture / SPEC.v28.M0-baseline-hooks.AC4"""
        text = BASELINE.read_text(encoding="utf-8")
        for keyword in ("procedure", "wall-clock", "reference", "pre-commit"):
            self.assertIn(keyword, text.lower())


if __name__ == "__main__":
    unittest.main()
