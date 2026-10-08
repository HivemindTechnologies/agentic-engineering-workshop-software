"""SPEC.v26.M7-v* — series backfill: slugs + FQ ref fixtures for outer specs."""

from __future__ import annotations

import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "spec-check"
BRIDGE = ROOT / "scripts" / "ac-bridge"
SPEC_DIR = ROOT / "docs" / "specs"
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "ac_bridge"
BACKFILL = ROOT / "scripts" / "m7_backfill.py"
V26 = ROOT / "docs" / "specs" / "SPEC.v26-ac-identity-and-test-bridge.md"
CHILD_REFS = FIXTURE_DIR / "m7_v26_child_refs.txt"

M7_VERSIONS = [*range(1, 23), 24]


def run(cmd, *, env=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        cmd, capture_output=True, text=True, check=False, env=merged, cwd=ROOT
    )


def spec_for(version: int) -> Path:
    matches = sorted(SPEC_DIR.glob(f"SPEC.v{version}-*.md"))
    if not matches:
        raise FileNotFoundError(f"no SPEC.v{version}-*.md")
    return matches[0]


class M7SeriesBackfill(unittest.TestCase):
    def test_slug_backfill_all_m7_targets(self):
        """SPEC.v26.M7-v3.AC-slug-backfill / SPEC.v26.M7-v3.AC1"""
        for ver in M7_VERSIONS:
            path = spec_for(ver)
            with self.subTest(version=ver, path=path.name):
                result = run([str(CHECK), "--strict-ac", str(path)])
                self.assertEqual(
                    result.returncode, 0, f"v{ver}: {result.stderr}\n{result.stdout}"
                )

    def test_test_refs_for_finished_all_m7_targets(self):
        """SPEC.v26.M7-v3.AC-test-refs-for-finished / SPEC.v26.M7-v3.AC2"""
        for ver in M7_VERSIONS:
            refs = FIXTURE_DIR / f"m7_v{ver}_refs.txt"
            with self.subTest(version=ver):
                self.assertTrue(refs.is_file(), refs)
                result = run([str(BRIDGE), "coverage", str(spec_for(ver))])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    result.stdout.strip(),
                    "",
                    f"v{ver} coverage gaps:\n{result.stdout}",
                )

    def test_unit_or_fixture_series_tooling(self):
        """SPEC.v26.M7-v3.AC-unit-or-fixture / SPEC.v26.M7-v3.AC3"""
        self.assertTrue(BACKFILL.is_file())
        text = BACKFILL.read_text(encoding="utf-8")
        self.assertIn("write_refs", text)
        v26 = V26.read_text(encoding="utf-8")
        for ver in M7_VERSIONS:
            self.assertIn(f"## M7-v{ver}:", v26)
            self.assertTrue((FIXTURE_DIR / f"m7_v{ver}_refs.txt").is_file())

    def test_m7_child_ac_refs_fixture(self):
        """Ensure every M7-v* child AC has a greppable FQ in the child-refs fixture."""
        self.assertTrue(CHILD_REFS.is_file())
        text = CHILD_REFS.read_text(encoding="utf-8")
        for ver in M7_VERSIONS:
            for slug in (
                "slug-backfill",
                "test-refs-for-finished",
                "unit-or-fixture",
            ):
                needle = f"SPEC.v26.M7-v{ver}.AC-{slug}"
                with self.subTest(needle=needle):
                    self.assertIn(needle, text)
