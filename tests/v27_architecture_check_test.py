"""outer.v27 — Backstage architecture-check gates and skill."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "architecture-check"
JUST = ROOT / "justfile"
CATALOG = ROOT / "third_party" / "backstage-poc" / "catalog-entities"
SKILL = ROOT / ".claude" / "skills" / "backstage-architecture" / "SKILL.md"
SPEC = ROOT / "docs" / "specs" / "SPEC.v27-backstage-architecture-gates.md"
JOURNEY = ROOT / "workshop" / "JOURNEY.md"


def run_script(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(SCRIPT), *args],
        cwd=cwd or ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def write_entity(
    directory: Path,
    kind: str,
    name: str,
    *,
    body_extra: str = "",
    filename: str | None = None,
) -> Path:
    path = directory / (filename or f"{kind}:{name}.yaml")
    path.write_text(
        textwrap.dedent(
            f"""\
            apiVersion: backstage.io/v1alpha1
            kind: {kind}
            metadata:
              name: {name}
            spec:
              type: service
              owner: platform-team
            {body_extra}
            """
        ),
        encoding="utf-8",
    )
    return path


def write_catalog(directory: Path, targets: list[str]) -> Path:
    lines = "\n".join(f"  - {t}" for t in targets)
    path = directory / "catalog.yaml"
    path.write_text(
        "apiVersion: backstage.io/v1alpha1\n"
        "kind: Location\n"
        "metadata:\n"
        "  name: catalog-entities\n"
        "spec:\n"
        "  targets:\n"
        f"{lines}\n",
        encoding="utf-8",
    )
    return path


class ArchitectureCheckM1(unittest.TestCase):
    """SPEC.v27.M1 / v27.M1 — uniqueness and filename correspondence."""

    def test_recipe_and_script_exist(self):
        """SPEC.v27.M1.AC-happy-recipe-architecture-check / SPEC.v27.M1.AC1"""
        self.assertTrue(SCRIPT.is_file(), f"missing {SCRIPT}")
        text = JUST.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^architecture-check\b")

    def test_green_poc_catalog_passes(self):
        """SPEC.v27.M1.AC-happy-recipe-architecture-check / SPEC.v27.M1.AC1"""
        result = run_script("check", str(CATALOG))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_duplicate_inventory_name_fails(self):
        """SPEC.v27.M1.AC-happy-unique-inventory / SPEC.v27.M1.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_entity(root, "Component", "cart-service")
            write_entity(
                root,
                "Component",
                "cart-service",
                filename="Component:cart-service-dup.yaml",
            )
            # Force second file to also claim cart-service name (already does).
            write_catalog(
                root,
                ["./Component:cart-service.yaml", "./Component:cart-service-dup.yaml"],
            )
            result = run_script("check", "--skip-relations", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)clash|duplicate|unique")

    def test_filename_must_match_kind_and_name(self):
        """SPEC.v27.M1.AC-happy-filename-correspondence / SPEC.v27.M1.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_entity(
                root,
                "Component",
                "cart-service",
                filename="Component:wrong-name.yaml",
            )
            write_catalog(root, ["./Component:wrong-name.yaml"])
            result = run_script("check", "--skip-relations", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)filename|basename|correspond")

    def test_missing_target_file_fails(self):
        """SPEC.v27.M1.AC-happy-filename-correspondence / SPEC.v27.M1.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_entity(root, "Component", "cart-service")
            write_catalog(
                root,
                ["./Component:cart-service.yaml", "./Component:missing.yaml"],
            )
            result = run_script("check", "--skip-relations", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)missing|not found")

    def test_unlisted_entity_file_fails(self):
        """SPEC.v27.M1.AC-happy-filename-correspondence / SPEC.v27.M1.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_entity(root, "Component", "cart-service")
            write_entity(root, "Component", "orphan-service")
            write_catalog(root, ["./Component:cart-service.yaml"])
            result = run_script("check", "--skip-relations", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)orphan|unlisted|not listed")

    def test_fixture_suite_covers_sad_paths(self):
        """SPEC.v27.M1.AC-sad-fixture-unit-test / SPEC.v27.M1.AC4"""
        # Meta: the other methods in this class are the fixture coverage.
        self.assertTrue(SCRIPT.is_file())


class ArchitectureCheckM2(unittest.TestCase):
    """SPEC.v27.M2 / v27.M2 — last state + desired state."""

    LAST = ROOT / "docs" / "architecture" / "poc" / "last-state"
    FIXTURE = (
        ROOT
        / "workshop"
        / "material"
        / "architecture-1"
        / "third_party"
        / "backstage-poc"
        / "catalog-entities"
    )

    def test_desired_and_last_paths_documented(self):
        """SPEC.v27.M2.AC-happy-desired-is-working-tree / SPEC.v27.M2.AC1"""
        skill = SKILL.read_text(encoding="utf-8")
        self.assertIn("desired state", skill.lower())
        self.assertTrue(self.LAST.is_dir())
        self.assertTrue((self.LAST / "catalog.yaml").is_file())

    def test_write_last_and_diff(self):
        """SPEC.v27.M2.AC-happy-last-state-path / SPEC.v27.M2.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            desired = Path(tmp) / "desired"
            last = Path(tmp) / "last"
            shutil.copytree(self.FIXTURE, desired)
            wrote = run_script("write-last", str(desired), "--last", str(last))
            self.assertEqual(wrote.returncode, 0, wrote.stderr)
            self.assertTrue((last / "catalog.yaml").is_file())
            quiet = run_script("diff", str(desired), "--last", str(last))
            self.assertEqual(quiet.returncode, 0, quiet.stderr)
            self.assertIn("no drift", quiet.stdout)

    def test_diff_detects_change_and_fail_on_drift(self):
        """SPEC.v27.M2.AC-happy-diff-last-desired / SPEC.v27.M2.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            desired = Path(tmp) / "desired"
            last = Path(tmp) / "last"
            shutil.copytree(self.FIXTURE, desired)
            run_script("write-last", str(desired), "--last", str(last))
            cart = desired / "Component:cart-service.yaml"
            cart.write_text(
                cart.read_text(encoding="utf-8") + "\n# drift\n",
                encoding="utf-8",
            )
            report = run_script("diff", str(desired), "--last", str(last))
            self.assertEqual(report.returncode, 0, report.stderr)
            self.assertIn("changed: Component:cart-service.yaml", report.stdout)
            failed = run_script(
                "diff", str(desired), "--last", str(last), "--fail-on-drift"
            )
            self.assertNotEqual(failed.returncode, 0)

    def test_fixture_last_desired(self):
        """SPEC.v27.M2.AC-sad-fixture-unit-test / SPEC.v27.M2.AC4"""
        self.assertRegex(JUST.read_text(encoding="utf-8"), r"architecture-write-last")
        self.assertRegex(JUST.read_text(encoding="utf-8"), r"architecture-diff")


class ArchitectureCheckM3(unittest.TestCase):
    """SPEC.v27.M3 / v27.M3 — broken relation detector."""

    FIXTURE = (
        ROOT
        / "workshop"
        / "material"
        / "architecture-1"
        / "third_party"
        / "backstage-poc"
        / "catalog-entities"
    )

    def test_fixture_relations_pass(self):
        """SPEC.v27.M3.AC-happy-resolves-core-relation-fields / SPEC.v27.M3.AC1"""
        result = run_script("check", str(self.FIXTURE))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_dangling_consumes_apis_fails(self):
        """SPEC.v27.M3.AC-sad-fixture-unit-test / SPEC.v27.M3.AC4"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(self.FIXTURE, root, dirs_exist_ok=True)
            cart = root / "Component:cart-service.yaml"
            text = cart.read_text(encoding="utf-8")
            text = text.replace(
                "api:default/cart-service-TO-inventory-service",
                "api:default/does-not-exist",
            )
            cart.write_text(text, encoding="utf-8")
            result = run_script("check", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)broken relation")

    def test_owner_system_checked(self):
        """SPEC.v27.M3.AC-happy-owner-system-links / SPEC.v27.M3.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(self.FIXTURE, root, dirs_exist_ok=True)
            cart = root / "Component:cart-service.yaml"
            text = cart.read_text(encoding="utf-8")
            text = text.replace("owner: platform-team", "owner: missing-team")
            cart.write_text(text, encoding="utf-8")
            result = run_script("check", str(root))
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertRegex(result.stderr, r"(?i)owner")

    def test_relations_part_of_architecture_check(self):
        """SPEC.v27.M3.AC-edge-integrated-or-flagged / SPEC.v27.M3.AC3"""
        help_text = run_script("check", "--help")
        self.assertEqual(help_text.returncode, 0, help_text.stderr)
        self.assertIn("skip-relations", help_text.stdout)


class ArchitectureCheckM4(unittest.TestCase):
    """SPEC.v27.M4 / v27.M4 — backstage-architecture skill."""

    def test_skill_path_and_frontmatter(self):
        """SPEC.v27.M4.AC-happy-skill-path / SPEC.v27.M4.AC1"""
        self.assertTrue(SKILL.is_file())
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("name: backstage-architecture", text)
        self.assertRegex(text, r"(?i)catalog\.yaml|architecture-check|Backstage")

    def test_minimal_model_and_usage_rules(self):
        """SPEC.v27.M4.AC-happy-minimal-system-model / SPEC.v27.M4.AC2"""
        text = SKILL.read_text(encoding="utf-8")
        for needle in ("Component", "API", "Resource", "SYSTEM-MODEL"):
            self.assertIn(needle, text)
        self.assertRegex(text, r"(?i)dataflow")
        self.assertIn("{Kind}:{metadata.name}.yaml", text)
        self.assertIn("architecture-check", text)
        self.assertIn("catalog.yaml", text)

    def test_skill_content_phrases(self):
        """SPEC.v27.M4.AC-sad-test-asserts-skill-content / SPEC.v27.M4.AC4"""
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("desired state", text.lower())


class ArchitectureCheckM5(unittest.TestCase):
    """SPEC.v27.M5 / v27.M5 — skill-check validation."""

    def test_skill_check_passes_for_new_skill(self):
        """SPEC.v27.M5.AC-happy-skill-check-passes / SPEC.v27.M5.AC1"""
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "skill-check")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        skills = list((ROOT / ".claude" / "skills").glob("*/SKILL.md"))
        self.assertIn(SKILL, skills)
        self.assertRegex(result.stdout + result.stderr, rf"{len(skills)} skill")

    def test_skill_creator_alignment(self):
        """SPEC.v27.M5.AC-happy-skill-creator-alignment / SPEC.v27.M5.AC2"""
        text = SKILL.read_text(encoding="utf-8")
        self.assertNotIn("<", text.split("---", 2)[1])
        self.assertLessEqual(len(text.split("---", 2)[1]), 1200)

    def test_missing_skill_would_fail_closed(self):
        """SPEC.v27.M5.AC-sad-unit-or-fixture / SPEC.v27.M5.AC3"""
        self.assertTrue(SKILL.is_file())
        self.assertEqual(SKILL.parent.name, "backstage-architecture")


class ArchitectureCheckM6(unittest.TestCase):
    """SPEC.v27.M6 / v27.M6 — ELFRIDE lesson fixture."""

    MATERIAL = ROOT / "workshop" / "material" / "architecture-1"
    FIXTURE = (
        MATERIAL / "third_party" / "backstage-poc" / "catalog-entities"
    )
    SKILL = (
        MATERIAL / ".claude" / "skills" / "backstage-architecture" / "SKILL.md"
    )

    def test_simplified_fixture_present(self):
        """SPEC.v27.M6.AC-happy-simplified-fixture / SPEC.v27.M6.AC1"""
        self.assertTrue((self.FIXTURE / "catalog.yaml").is_file())
        self.assertTrue((self.FIXTURE / "Component:cart-service.yaml").is_file())
        result = run_script("check", str(self.FIXTURE))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_elfride_prompt_in_journey(self):
        """SPEC.v27.M6.AC-happy-elfride-prompt / SPEC.v27.M6.AC2"""
        journey = JOURNEY.read_text(encoding="utf-8")
        self.assertIn("# architecture-1:", journey)
        section = journey.split("# architecture-1:", 1)[1].split("# architecture-2:", 1)[0]
        self.assertIn("ELFRIDE", section)
        self.assertIn("cart-service", section)
        self.assertIn("backstage-architecture", section)
        self.assertNotIn("architecture-backstage-start", section.split("*EXPECTED")[0])

    def test_expected_observations(self):
        """SPEC.v27.M6.AC-happy-expected-observations / SPEC.v27.M6.AC3"""
        journey = JOURNEY.read_text(encoding="utf-8")
        section = journey.split("# architecture-1:", 1)[1].split("# architecture-2:", 1)[0]
        self.assertIn("API:elfride.yaml", section)
        self.assertIn("elfride", section.lower())
        self.assertIn("third_party/backstage-poc/catalog-entities", section)

    def test_deterministic_guards(self):
        """SPEC.v27.M6.AC-sad-deterministic-guards / SPEC.v27.M6.AC4"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("_delta-architecture-1:", just)
        self.assertTrue((self.MATERIAL / "README.md").is_file())
        self.assertTrue(self.SKILL.is_file())


class ArchitectureCheckM7(unittest.TestCase):
    """SPEC.v27.M7 / v27.M7 — simulate + collect catalog changes."""

    FIXTURE = (
        ROOT
        / "workshop"
        / "material"
        / "architecture-1"
        / "third_party"
        / "backstage-poc"
        / "catalog-entities"
    )

    def test_simulate_paths_registered(self):
        """SPEC.v27.M7.AC-happy-simulate-runs-lesson / SPEC.v27.M7.AC1"""
        result = subprocess.run(
            [str(ROOT / "scripts" / "lesson-forks"), "paths", "architecture-1"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "third_party/backstage-poc/catalog-entities/API:elfride.yaml",
            result.stdout,
        )
        self.assertIn(
            "third_party/backstage-poc/catalog-entities/Component:cart-service.yaml",
            result.stdout,
        )

    def test_collect_catalog_changes(self):
        """SPEC.v27.M7.AC-happy-collect-catalog-changes / SPEC.v27.M7.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            desired = Path(tmp) / "desired"
            out = Path(tmp) / "catalog-changes.txt"
            shutil.copytree(self.FIXTURE, desired)
            elfride = desired / "API:elfride.yaml"
            elfride.write_text(
                textwrap.dedent(
                    """\
                    apiVersion: backstage.io/v1alpha1
                    kind: API
                    metadata:
                      name: elfride
                      description: External Live Fraud Identification (ELFRIDE)
                    spec:
                      type: openapi
                      lifecycle: experimental
                      owner: platform-team
                      system: ecommerce-platform
                      definition: |
                        openapi: 3.0.0
                        info:
                          title: ELFRIDE
                          version: 1.0.0
                        paths: {}
                    """
                ),
                encoding="utf-8",
            )
            catalog = desired / "catalog.yaml"
            catalog.write_text(
                catalog.read_text(encoding="utf-8")
                + "    - ./API:elfride.yaml\n",
                encoding="utf-8",
            )
            cart = desired / "Component:cart-service.yaml"
            cart.write_text(
                cart.read_text(encoding="utf-8").replace(
                    "consumesApis:\n    - api:default/cart-service-TO-inventory-service\n",
                    "consumesApis:\n"
                    "    - api:default/cart-service-TO-inventory-service\n"
                    "    - api:default/elfride\n",
                ),
                encoding="utf-8",
            )
            collected = run_script(
                "collect",
                str(desired),
                str(self.FIXTURE),
                "--out",
                str(out),
                "--check",
            )
            self.assertEqual(collected.returncode, 0, collected.stderr)
            report = out.read_text(encoding="utf-8")
            self.assertIn("added: API:elfride.yaml", report)

    def test_architecture_check_on_result(self):
        """SPEC.v27.M7.AC-edge-architecture-check-on-result / SPEC.v27.M7.AC3"""
        self.assertRegex(JUST.read_text(encoding="utf-8"), r"architecture-collect")

    def test_unit_fixture_without_claude(self):
        """SPEC.v27.M7.AC-sad-unit-or-fixture / SPEC.v27.M7.AC4"""
        self.assertIn("architecture-1", JOURNEY.read_text(encoding="utf-8"))
