"""SPEC.v26.M2–M6 — strict AC ids, skills, bridge, projections, coverage."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "spec-check"
SCALA = ROOT / "scripts" / "spec-check-scala" / "run"
BRIDGE = ROOT / "scripts" / "ac-bridge"
SPEC_ACS = ROOT / "scripts" / "spec-acs"
TOCMD = ROOT / "scripts" / "tocmd"
REFINE = ROOT / ".claude" / "skills" / "refine" / "SKILL.md"
IMPLEMENT = ROOT / ".claude" / "skills" / "implement" / "SKILL.md"
DOCS = ROOT / "docs" / "specs" / "SPEC.v26-ac-identity-and-test-bridge.md"
V26 = ROOT / "docs" / "specs" / "SPEC.v26-ac-identity-and-test-bridge.md"
SCALA_FIXTURE = ROOT / "tests" / "fixtures" / "ac_bridge" / "SampleAcBridge.scala"


def run(cmd, *, env=None, cwd=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        cmd, capture_output=True, text=True, check=False, env=merged, cwd=cwd
    )


def write_spec(directory: Path, name: str, body: str) -> Path:
    path = directory / name
    path.write_text(body, encoding="utf-8")
    return path


class StrictAcM2(unittest.TestCase):
    def test_happy_opt_in_strict_default_off(self):
        """SPEC.v26.M2.AC-happy-opt-in-strict / SPEC.v26.M2.AC1"""
        result = run([str(CHECK), str(ROOT / "docs" / "specs")])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_happy_require_slug_when_strict(self):
        """SPEC.v26.M2.AC-happy-require-slug-when-strict / SPEC.v26.M2.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            path = write_spec(
                Path(tmp),
                "SPEC.v99-x.md",
                "\n".join(
                    [
                        "## M1: Title (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] the command exits 0",
                        "",
                    ]
                ),
            )
            soft = run([str(CHECK), str(path)])
            self.assertEqual(soft.returncode, 0, soft.stderr)
            hard = run([str(CHECK), "--strict-ac", str(path)])
            self.assertNotEqual(hard.returncode, 0)
            self.assertIn(f"{path}:", hard.stderr)

    def test_happy_reject_bad_or_duplicate(self):
        """SPEC.v26.M2.AC-happy-reject-bad-or-duplicate / SPEC.v26.M2.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            bad = write_spec(
                Path(tmp),
                "SPEC.v99-bad.md",
                "\n".join(
                    [
                        "## M1: Title (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] Happy-Case: bad uppercase",
                        "",
                    ]
                ),
            )
            dup = write_spec(
                Path(tmp),
                "SPEC.v99-dup.md",
                "\n".join(
                    [
                        "## M1: Title (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] happy-a: one",
                        "- [ ] happy-a: two",
                        "",
                    ]
                ),
            )
            for path in (bad, dup):
                for checker in (CHECK, SCALA):
                    with self.subTest(path=path.name, checker=checker.name):
                        result = run([str(checker), "--strict-ac", str(path)])
                        self.assertNotEqual(result.returncode, 0, result.stderr)

    def test_happy_legacy_path_env(self):
        """SPEC.v26.M2.AC-happy-legacy-path / SPEC.v26.M2.AC4"""
        # Legacy = default off; env opt-in mirrors --strict-ac.
        # Use a disposable unslugged fixture (SPEC.v1 is migrated by M7-v1).
        with tempfile.TemporaryDirectory() as tmp:
            legacy = write_spec(
                Path(tmp),
                "SPEC.v90-legacy.md",
                "\n".join(
                    [
                        "## M1: Legacy (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] plain criterion without a slug yet",
                        "",
                    ]
                ),
            )
            result = run([str(CHECK), str(legacy)], env={"SPEC_CHECK_STRICT_AC": ""})
            self.assertEqual(result.returncode, 0, result.stderr)
            strict = run(
                [str(CHECK), str(legacy)], env={"SPEC_CHECK_STRICT_AC": "1"}
            )
            self.assertNotEqual(strict.returncode, 0)

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M2.AC-happy-unit-or-fixture / SPEC.v26.M2.AC5"""
        self.assertTrue(DOCS.is_file())
        self.assertIn("SPEC_CHECK_STRICT_AC", DOCS.read_text(encoding="utf-8"))


class SkillsM3(unittest.TestCase):
    def test_happy_refine_writes_slugs(self):
        """SPEC.v26.M3.AC-happy-refine-writes-slugs / SPEC.v26.M3.AC1"""
        text = REFINE.read_text(encoding="utf-8")
        self.assertIn("`- [ ] <slug>: <text>`", text)
        self.assertIn("classifier-first", text)
        self.assertIn("ACn", text)

    def test_happy_implement_ge_one_test(self):
        """SPEC.v26.M3.AC-happy-implement-ge-one-test / SPEC.v26.M3.AC2"""
        text = IMPLEMENT.read_text(encoding="utf-8")
        self.assertIn("at least one", text)
        self.assertIn("FQ", text)
        self.assertIn("not require 1:1", text)

    def test_happy_skill_search_test(self):
        """SPEC.v26.M3.AC-happy-skill-search-test / SPEC.v26.M3.AC3"""
        # This class is the search fixture.
        self.assertTrue(REFINE.is_file() and IMPLEMENT.is_file())


class BridgeM4(unittest.TestCase):
    def test_happy_description_carries_fq(self):
        """SPEC.v26.M4.AC-happy-description-fq / SPEC.v26.M4.AC1"""
        docs = DOCS.read_text(encoding="utf-8")
        self.assertIn("test description", docs.lower())
        py = (ROOT / "tests" / "v26_ac_identity_test.py").read_text(encoding="utf-8")
        self.assertIn("SPEC.v26.M1.AC-happy-line-shape", py)
        scala = SCALA_FIXTURE.read_text(encoding="utf-8")
        self.assertIn("SPEC.v26.M4.AC-happy-description-fq", scala)

    def test_happy_grep_finds_either_language(self):
        """SPEC.v26.M4.AC-happy-grep-either-language / SPEC.v26.M4.AC2"""
        py = run([str(BRIDGE), "find", "SPEC.v26.M1.AC-happy-line-shape"])
        self.assertEqual(py.returncode, 0, py.stderr)
        self.assertIn("v26_ac_identity_test.py", py.stdout)
        sc = run([str(BRIDGE), "find", "SPEC.v26.M4.AC-happy-description-fq"])
        self.assertEqual(sc.returncode, 0, sc.stderr)
        self.assertIn("SampleAcBridge.scala", sc.stdout)

    def test_happy_no_forced_directory(self):
        """SPEC.v26.M4.AC-happy-no-forced-directory / SPEC.v26.M4.AC3"""
        self.assertIn("No fixed test directory", DOCS.read_text(encoding="utf-8"))

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M4.AC-happy-unit-or-fixture / SPEC.v26.M4.AC4"""
        self.assertTrue(SCALA_FIXTURE.is_file())


class PythonM4a(unittest.TestCase):
    def test_happy_python_description_embed(self):
        """SPEC.v26.M4a.AC-happy-python-description-embed / SPEC.v26.M4a.AC1"""
        self.assertIn("unittest", DOCS.read_text(encoding="utf-8"))

    def test_happy_python_coverage_check(self):
        """SPEC.v26.M4a.AC-happy-python-coverage-check / SPEC.v26.M4a.AC2"""
        # Soft coverage over v26 should not fail.
        result = run([str(BRIDGE), "coverage", str(V26)])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M4a.AC-happy-python-unit-or-fixture / SPEC.v26.M4a.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = write_spec(
                root,
                "SPEC.v98-gap.md",
                "\n".join(
                    [
                        "## M1: Title (Status: IMPLEMENTED)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [x] happy-linked: has a test",
                        "- [x] happy-missing: no test yet",
                        "",
                    ]
                ),
            )
            tests = root / "tests"
            tests.mkdir()
            (tests / "t.py").write_text(
                '"""SPEC.v98.M1.AC-happy-linked"""\n', encoding="utf-8"
            )
            soft = run(
                [str(BRIDGE), "coverage", str(spec), "--roots", str(tests)]
            )
            self.assertEqual(soft.returncode, 0)
            self.assertIn("happy-missing", soft.stdout)
            self.assertNotIn("happy-linked", soft.stdout)
            hard = run(
                [str(BRIDGE), "coverage", "--hard", str(spec), "--roots", str(tests)]
            )
            self.assertNotEqual(hard.returncode, 0)


class ScalaM4b(unittest.TestCase):
    def test_happy_scala_description_embed(self):
        """SPEC.v26.M4b.AC-happy-scala-description-embed / SPEC.v26.M4b.AC1"""
        text = SCALA_FIXTURE.read_text(encoding="utf-8")
        self.assertIn("it(", text)
        self.assertIn("Tag(", text)

    def test_happy_scala_coverage_check(self):
        """SPEC.v26.M4b.AC-happy-scala-coverage-check / SPEC.v26.M4b.AC2"""
        result = run(
            [
                str(BRIDGE),
                "find",
                "SPEC.v26.M4.AC-happy-description-fq",
                "--roots",
                str(ROOT / "tests" / "fixtures"),
            ]
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M4b.AC-happy-scala-unit-or-fixture / SPEC.v26.M4b.AC3"""
        self.assertTrue(SCALA_FIXTURE.is_file())


class FindM5(unittest.TestCase):
    def test_happy_ac_to_tests_command(self):
        """SPEC.v26.M5.AC-happy-ac-to-tests / SPEC.v26.M5.AC1"""
        result = run([str(BRIDGE), "find", "SPEC.v26.M1.AC1"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_happy_tests_to_ac_optional(self):
        """SPEC.v26.M5.AC-happy-orphans / SPEC.v26.M5.AC2"""
        result = run([str(BRIDGE), "orphans", str(V26)])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M5.AC-happy-find-fixture / SPEC.v26.M5.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hit.py").write_text(
                '"""SPEC.v26.M1.AC-happy-line-shape"""\n', encoding="utf-8"
            )
            hit = run(
                [
                    str(BRIDGE),
                    "find",
                    "SPEC.v26.M1.AC-happy-line-shape",
                    "--roots",
                    str(root),
                ]
            )
            miss = run(
                [
                    str(BRIDGE),
                    "find",
                    "SPEC.v26.M1.AC-zz-missing-label",
                    "--roots",
                    str(root),
                ]
            )
            self.assertEqual(hit.returncode, 0, hit.stderr)
            self.assertNotEqual(miss.returncode, 0)


class SpecAcsM5a(unittest.TestCase):
    def test_happy_toc_unchanged(self):
        """SPEC.v26.M5a.AC-happy-toc-unchanged / SPEC.v26.M5a.AC1"""
        result = run([str(TOCMD), str(V26)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## M1:", result.stdout)

    def test_happy_acs_projection(self):
        """SPEC.v26.M5a.AC-happy-acs-projection / SPEC.v26.M5a.AC2"""
        result = run([str(SPEC_ACS), str(V26)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AC1 AC-happy-line-shape:", result.stdout)
        self.assertIn("AC2 AC-happy-classifier-convention:", result.stdout)

    def test_happy_skills_may_use(self):
        """SPEC.v26.M5a.AC-happy-skills-may-use / SPEC.v26.M5a.AC3"""
        self.assertIn("spec-acs", REFINE.read_text(encoding="utf-8"))

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M5a.AC-happy-acs-fixture / SPEC.v26.M5a.AC4"""
        with tempfile.TemporaryDirectory() as tmp:
            path = write_spec(
                Path(tmp),
                "SPEC.v97-acs.md",
                "\n".join(
                    [
                        "## M1: Title (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] happy-one: first",
                        "- [ ] sad-two: second",
                        "",
                    ]
                ),
            )
            result = run([str(SPEC_ACS), str(path)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("AC1 AC-happy-one:", result.stdout)
            self.assertIn("AC2 AC-sad-two:", result.stdout)


class CoverageM6(unittest.TestCase):
    def test_happy_soft_report_mode(self):
        """SPEC.v26.M6.AC-happy-soft-report-mode / SPEC.v26.M6.AC1"""
        # Soft over all outer specs: exit 0 (quiet after M7, or noisy if gaps return).
        result = run([str(BRIDGE), "coverage"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(
            "missing test ref" in result.stdout or result.stdout == "",
            result.stdout[:500],
        )

    def test_happy_hard_opt_in(self):
        """SPEC.v26.M6.AC-happy-hard-opt-in / SPEC.v26.M6.AC2"""
        # Disposable DONE AC with no test ref — hard mode must fail closed.
        with tempfile.TemporaryDirectory() as tmp:
            orphan = write_spec(
                Path(tmp),
                "SPEC.v91-gap.md",
                "\n".join(
                    [
                        "## M1: Gap (Status: ✅ DONE)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [x] happy-unlinked-on-purpose: no greppable FQ exists for this AC",
                        "",
                    ]
                ),
            )
            soft = run([str(BRIDGE), "coverage", str(orphan)])
            self.assertEqual(soft.returncode, 0, soft.stderr)
            self.assertIn("missing test ref", soft.stdout)
            hard = run(
                [str(BRIDGE), "coverage", str(orphan)],
                env={"AC_BRIDGE_HARD": "1"},
            )
            self.assertNotEqual(hard.returncode, 0)

    def test_happy_unit_or_fixture(self):
        """SPEC.v26.M6.AC-happy-coverage-fixture / SPEC.v26.M6.AC3"""
        self.assertIn("AC_BRIDGE_HARD", DOCS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
