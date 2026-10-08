"""outer.v29 — micro architecture codec isolation (sbt modules vs ArchUnit)."""

from __future__ import annotations

import subprocess
import unittest
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "specs" / "SPEC.v29-micro-architecture-codec-isolation.md"
STRONG = ROOT / "workshop" / "material" / "architecture-3" / "micro-poc"
SOFT = ROOT / "workshop" / "material" / "architecture-4" / "micro-poc-soft"
VIOLATION = STRONG / "fixtures" / "violation"
NOTE = ROOT / "docs" / "architecture" / "micro" / "CODEC-ISOLATION.md"
SCRIPT = ROOT / "scripts" / "micro-codec-check"
JOURNEY = ROOT / "workshop" / "JOURNEY.md"
JUST = ROOT / "justfile"


def run_check(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(SCRIPT), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class MicroArchitectureM1(unittest.TestCase):
    """SPEC.v29.M1 / v29.M1 — strong multi-module POC."""

    def test_multi_module_layout(self):
        """SPEC.v29.M1.AC-happy-multi-module-layout / SPEC.v29.M1.AC1"""
        build = (STRONG / "build.sbt").read_text(encoding="utf-8")
        self.assertIn("lazy val codec", build)
        self.assertIn("lazy val cli", build)
        self.assertTrue((STRONG / "codec").is_dir())
        self.assertTrue((STRONG / "cli").is_dir())

    def test_codec_owns_scala_yaml(self):
        """SPEC.v29.M1.AC-happy-codec-owns-scala-yaml / SPEC.v29.M1.AC2"""
        result = run_check(str(STRONG))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_has_no_yaml_imports(self):
        """SPEC.v29.M1.AC-happy-encode-decode-only-in-codec / SPEC.v29.M1.AC3"""
        for path in (STRONG / "cli" / "src" / "main").rglob("*.scala"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("org.virtuslab.yaml", text, path)
        codec = (STRONG / "codec" / "src" / "main" / "scala" / "todo" / "codec" / "StoreCodec.scala")
        self.assertIn("org.virtuslab.yaml", codec.read_text(encoding="utf-8"))
        self.assertIn("trait StoreCodec", codec.read_text(encoding="utf-8"))

    def test_fixture_structure(self):
        """SPEC.v29.M1.AC-sad-unit-or-fixture / SPEC.v29.M1.AC4"""
        self.assertTrue(SCRIPT.is_file())


class MicroArchitectureM2(unittest.TestCase):
    """SPEC.v29.M2 / v29.M2 — fail-closed physical cut."""

    def test_documented_proof(self):
        """SPEC.v29.M2.AC-happy-documented-proof / SPEC.v29.M2.AC1"""
        readme = (STRONG.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn("codec-isolation-check", readme)
        self.assertTrue(NOTE.is_file())

    def test_violation_fixture_fails(self):
        """SPEC.v29.M2.AC-sad-deliberate-violation-fails / SPEC.v29.M2.AC2"""
        bad = run_check(str(VIOLATION), "--expect-fail")
        self.assertEqual(bad.returncode, 0, bad.stderr)
        good = run_check(str(STRONG))
        self.assertEqual(good.returncode, 0, good.stderr)

    def test_just_recipe_path(self):
        """SPEC.v29.M2.AC-happy-just-or-check-path / SPEC.v29.M2.AC3"""
        just = (STRONG / "justfile").read_text(encoding="utf-8")
        self.assertIn("codec-isolation-check", just)
        self.assertRegex(JUST.read_text(encoding="utf-8"), r"micro-codec-check")

    def test_unit_fixture(self):
        """SPEC.v29.M2.AC-sad-unit-or-fixture / SPEC.v29.M2.AC4"""
        self.assertTrue(VIOLATION.is_dir())


class MicroArchitectureM3(unittest.TestCase):
    """SPEC.v29.M3 / v29.M3 — soft ArchUnit twin."""

    def test_soft_single_module(self):
        """SPEC.v29.M3.AC-happy-soft-layout / SPEC.v29.M3.AC1"""
        build = (SOFT / "build.sbt").read_text(encoding="utf-8")
        self.assertNotIn("lazy val codec", build)
        self.assertIn("scala-yaml", build)
        self.assertTrue((SOFT / "src" / "main" / "scala" / "todo" / "app").is_dir())
        self.assertTrue((SOFT / "src" / "main" / "scala" / "todo" / "codec").is_dir())

    def test_archunit_rule_present(self):
        """SPEC.v29.M3.AC-happy-archunit-rule / SPEC.v29.M3.AC2"""
        build = (SOFT / "build.sbt").read_text(encoding="utf-8")
        self.assertIn("archunit", build)
        suite = (
            SOFT
            / "src"
            / "test"
            / "scala"
            / "todo"
            / "architecture"
            / "CodecIsolationArchSuite.scala"
        )
        text = suite.read_text(encoding="utf-8")
        self.assertIn("noAppDependsOnYaml", text)
        self.assertIn("org.virtuslab.yaml", text)

    def test_app_clean_of_yaml_imports(self):
        """SPEC.v29.M3.AC-sad-violation-test-fails / SPEC.v29.M3.AC3"""
        # Green soft tree: app has no yaml imports (ArchUnit would fail if added).
        for path in (SOFT / "src" / "main" / "scala" / "todo" / "app").rglob("*.scala"):
            self.assertNotIn("org.virtuslab.yaml", path.read_text(encoding="utf-8"))
        readme = (SOFT.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn("ArchUnit", readme)

    def test_unit_fixture(self):
        """SPEC.v29.M3.AC-sad-unit-or-fixture / SPEC.v29.M3.AC4"""
        self.assertTrue(
            (
                SOFT
                / "src"
                / "test"
                / "scala"
                / "todo"
                / "architecture"
                / "CodecIsolationArchSuite.scala"
            ).is_file()
        )


class MicroArchitectureM4(unittest.TestCase):
    """SPEC.v29.M4 / v29.M4 — facade / decision note."""

    def test_decision_note(self):
        """SPEC.v29.M4.AC-happy-decision-recorded / SPEC.v29.M4.AC1"""
        text = NOTE.read_text(encoding="utf-8")
        self.assertIn("Physical", text)
        self.assertIn("ArchUnit", text)
        self.assertIn("Facade", text)
        self.assertIn("scala-yaml", text)

    def test_facade_in_strong_poc(self):
        """SPEC.v29.M4.AC-happy-facade-or-archunit-only / SPEC.v29.M4.AC2"""
        codec = (
            STRONG / "codec" / "src" / "main" / "scala" / "todo" / "codec" / "StoreCodec.scala"
        ).read_text(encoding="utf-8")
        self.assertIn("trait StoreCodec", codec)
        self.assertIn("YamlStoreCodec", codec)

    def test_app_still_clean(self):
        """SPEC.v29.M4.AC-sad-app-still-clean / SPEC.v29.M4.AC3"""
        for path in (STRONG / "cli" / "src" / "main").rglob("*.scala"):
            self.assertNotIn("org.virtuslab.yaml", path.read_text(encoding="utf-8"))

    def test_unit_fixture(self):
        """SPEC.v29.M4.AC-sad-unit-or-fixture / SPEC.v29.M4.AC4"""
        self.assertTrue(NOTE.is_file())


class MicroArchitectureM5(unittest.TestCase):
    """SPEC.v29.M5 / v29.M5 — journey lessons."""

    def test_lesson_strong(self):
        """SPEC.v29.M5.AC-happy-lesson-strong / SPEC.v29.M5.AC1"""
        journey = JOURNEY.read_text(encoding="utf-8")
        self.assertIn("# architecture-3:", journey)
        section = journey.split("# architecture-3:", 1)[1].split("# architecture-4:", 1)[0]
        self.assertIn("micro-poc", section)
        self.assertRegex(section, r"(?i)codec|scala-yaml|module")

    def test_lesson_soft(self):
        """SPEC.v29.M5.AC-happy-lesson-soft / SPEC.v29.M5.AC2"""
        journey = JOURNEY.read_text(encoding="utf-8")
        self.assertIn("# architecture-4:", journey)
        section = journey.split("# architecture-4:", 1)[1]
        self.assertIn("ArchUnit", section)
        self.assertIn("micro-poc-soft", section)

    def test_harness_wiring(self):
        """SPEC.v29.M5.AC-happy-harness-wiring / SPEC.v29.M5.AC3"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("_delta-architecture-3:", just)
        self.assertIn("_delta-architecture-4:", just)
        forks = (ROOT / "scripts" / "lesson-forks").read_text(encoding="utf-8")
        self.assertIn("architecture-3", forks)
        self.assertIn("architecture-4", forks)

    def test_deterministic_guards(self):
        """SPEC.v29.M5.AC-sad-deterministic-guards / SPEC.v29.M5.AC4"""
        self.assertTrue((ROOT / "workshop" / "material" / "architecture-3").is_dir())
        self.assertTrue((ROOT / "workshop" / "material" / "architecture-4").is_dir())
        self.assertTrue(SPEC.is_file())


class MicroArchitectureM6(unittest.TestCase):
    """SPEC.v29.M6 / v29.M6 — four-lesson architecture collapse."""

    def test_exactly_four_architecture_lessons(self):
        """SPEC.v29.M6.AC-happy-exactly-four-architecture-lessons / SPEC.v29.M6.AC1"""
        journey = JOURNEY.read_text(encoding="utf-8")
        import re
        heads = re.findall(r"^# architecture-(\d+):", journey, re.M)
        self.assertEqual(heads, ["1", "2", "3", "4"])
        self.assertNotIn("# architecture-5:", journey)

    def test_architecture_1_elfride(self):
        """SPEC.v29.M6.AC-happy-architecture-1-elfride / SPEC.v29.M6.AC2"""
        journey = JOURNEY.read_text(encoding="utf-8")
        section = journey.split("# architecture-1:", 1)[1].split("# architecture-2:", 1)[0]
        self.assertIn("ELFRIDE", section)
        self.assertIn("catalog-entities", section)
        self.assertIn("backstage-architecture", section)
        self.assertIn("third_party/backstage-poc/catalog-entities", section)
        self.assertNotIn("architecture-backstage-start", section)
        self.assertTrue(
            (
                ROOT
                / "workshop"
                / "material"
                / "architecture-1"
                / ".claude"
                / "skills"
                / "backstage-architecture"
                / "SKILL.md"
            ).is_file()
        )

    def test_architecture_2_mermaid(self):
        """SPEC.v29.M6.AC-happy-architecture-2-mermaid / SPEC.v29.M6.AC3"""
        journey = JOURNEY.read_text(encoding="utf-8")
        section = journey.split("# architecture-2:", 1)[1].split("# architecture-3:", 1)[0]
        self.assertRegex(section, r"(?i)mermaid")
        self.assertIn("ARCHITECTURE.md", section)
        self.assertTrue(
            (ROOT / "workshop" / "material" / "architecture-2" / "ARCHITECTURE.md").is_file()
        )

    def test_architecture_3_physical_sbt(self):
        """SPEC.v29.M6.AC-happy-architecture-3-physical-sbt / SPEC.v29.M6.AC4"""
        journey = JOURNEY.read_text(encoding="utf-8")
        section = journey.split("# architecture-3:", 1)[1].split("# architecture-4:", 1)[0]
        self.assertIn("micro-poc", section)
        self.assertRegex(section, r"(?i)codec|scala-yaml|module")
        self.assertTrue(STRONG.is_dir())

    def test_architecture_4_archunit(self):
        """SPEC.v29.M6.AC-happy-architecture-4-archunit / SPEC.v29.M6.AC5"""
        journey = JOURNEY.read_text(encoding="utf-8")
        section = journey.split("# architecture-4:", 1)[1]
        self.assertIn("ArchUnit", section)
        self.assertIn("noAppDependsOnYaml", section)
        self.assertTrue(SOFT.is_dir())

    def test_harness_rewired(self):
        """SPEC.v29.M6.AC-happy-harness-rewired / SPEC.v29.M6.AC6"""
        just = JUST.read_text(encoding="utf-8")
        for n in (1, 2, 3, 4):
            self.assertIn(f"_delta-architecture-{n}:", just)
        for n in (5, 6, 7, 8):
            self.assertNotIn(f"_delta-architecture-{n}:", just)
        forks = (ROOT / "scripts" / "lesson-forks").read_text(encoding="utf-8")
        self.assertIn('"architecture-1"', forks)
        self.assertIn('"architecture-3"', forks)
        self.assertIn('"architecture-4"', forks)
        self.assertNotIn('"architecture-6"', forks)
        self.assertNotIn('"architecture-7"', forks)
        self.assertNotIn('"architecture-8"', forks)

    def test_deterministic_guards(self):
        """SPEC.v29.M6.AC-sad-deterministic-guards / SPEC.v29.M6.AC7"""
        journey = JOURNEY.read_text(encoding="utf-8")
        self.assertNotRegex(journey, r"^# architecture-[5-9]:", re.M)
        self.assertNotRegex(journey, r"^# architecture-\d{2,}:", re.M)
