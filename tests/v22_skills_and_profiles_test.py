#!/usr/bin/env python3
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_CHECK = ROOT / "scripts" / "skill-check"
SKILL_CREATOR = ROOT / ".claude" / "skills" / "skill-creator" / "SKILL.md"
GATE_RECIPES = ROOT / ".claude" / "skills" / "gate-recipes" / "SKILL.md"
CHECK_PROFILE = ROOT / ".claude" / "skills" / "check-profile" / "SKILL.md"
MAP = ROOT / "hooks" / "quality-map.json"


class SkillCreatorM1(unittest.TestCase):
    def test_skill_creator_path_and_frontmatter(self):
        self.assertTrue(SKILL_CREATOR.is_file())
        text = SKILL_CREATOR.read_text(encoding="utf-8")
        self.assertIn("name: skill-creator", text)
        self.assertRegex(text, r"(?i)description:")
        self.assertIn("Complete Guide to Building Skills for Claude", text)
        self.assertIn("workshop", text.lower())
        self.assertIn(".claude/skills/refine/SKILL.md", text)


class SkillCheckM2(unittest.TestCase):
    def test_repo_skills_pass_skill_check(self):
        """SPEC.v22.M2.AC-happy-script-path-pinned-implement-time-validates / SPEC.v22.M7-skill-check-pdf.AC-happy-unit-or-fixture / SPEC.v22.M7-skill-check-pdf.AC5"""
        result = subprocess.run(
            [str(SKILL_CHECK)],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_just_recipe_and_min_map_membership(self):
        """SPEC.v22.M2.AC-happy-gate-classified-min-hooks-quality-map / SPEC.v22.M2.AC4"""
        just = (ROOT / "justfile").read_text(encoding="utf-8")
        self.assertIn("skill-check:", just)
        self.assertIn("scripts/skill-check", just)
        mapping = MAP.read_text(encoding="utf-8")
        self.assertIn('"skill-check"', mapping)
        self.assertIn('"level": "min"', mapping)
        recipes = GATE_RECIPES.read_text(encoding="utf-8")
        self.assertIn("skill-check", recipes)

    def test_missing_key_and_name_mismatch_fail(self):
        """SPEC.v22.M2.AC-sad-recipe-runs-validator-unittest-fixture-integration / SPEC.v22.M2.AC3 / SPEC.v22.M7-skill-check-pdf.AC-happy-pdf-name-rules / SPEC.v22.M7-skill-check-pdf.AC1"""
        tree = Path(self.enterContext(tempfile.TemporaryDirectory()))
        bad_missing = tree / "broken"
        bad_missing.mkdir()
        (bad_missing / "SKILL.md").write_text(
            "---\nname: broken\n---\n\n# Broken\n", encoding="utf-8"
        )
        bad_mismatch = tree / "folder-a"
        bad_mismatch.mkdir()
        (bad_mismatch / "SKILL.md").write_text(
            "---\nname: folder-b\ndescription: mismatch\n---\n\n# X\n",
            encoding="utf-8",
        )
        ok = tree / "ok-skill"
        ok.mkdir()
        (ok / "SKILL.md").write_text(
            "---\nname: ok-skill\ndescription: works\n---\n\n# Ok\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            ["python3", str(SKILL_CHECK), str(tree)],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        err = result.stderr
        self.assertIn("description", err)
        self.assertIn("folder-a", err)
        self.assertIn("folder-b", err)

    def test_pdf_basics_reject_brackets_reserved_readme_and_unknown_keys(self):
        """SPEC.v22.M7-skill-check-pdf.AC-happy-pdf-description-bounds / SPEC.v22.M7-skill-check-pdf.AC2 / SPEC.v22.M7-skill-check-pdf.AC-happy-pdf-allowed-keys-and-readme / SPEC.v22.M7-skill-check-pdf.AC3 / SPEC.v22.M7-skill-check-pdf.AC-happy-pdf-name-rules / SPEC.v22.M7-skill-check-pdf.AC1"""
        tree = Path(self.enterContext(tempfile.TemporaryDirectory()))
        brackets = tree / "with-brackets"
        brackets.mkdir()
        (brackets / "SKILL.md").write_text(
            "---\nname: with-brackets\ndescription: uses <tool>\n---\n\n# X\n",
            encoding="utf-8",
        )
        reserved = tree / "claude-helper"
        reserved.mkdir()
        (reserved / "SKILL.md").write_text(
            "---\nname: claude-helper\ndescription: helps\n---\n\n# X\n",
            encoding="utf-8",
        )
        readme = tree / "has-readme"
        readme.mkdir()
        (readme / "README.md").write_text("# no\n", encoding="utf-8")
        (readme / "SKILL.md").write_text(
            "---\nname: has-readme\ndescription: ok\n---\n\n# X\n",
            encoding="utf-8",
        )
        unknown = tree / "extra-key"
        unknown.mkdir()
        (unknown / "SKILL.md").write_text(
            "---\nname: extra-key\ndescription: ok\nversion: 1\n---\n\n# X\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            ["python3", str(SKILL_CHECK), str(tree)],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        err = result.stderr
        self.assertIn("angle brackets", err)
        self.assertIn("reserved token", err)
        self.assertIn("README.md", err)
        self.assertIn("unexpected frontmatter key", err)

    def test_skill_creator_documents_pdf_validation_table(self):
        """SPEC.v22.M7-skill-check-pdf.AC-happy-skill-creator-documents-table / SPEC.v22.M7-skill-check-pdf.AC4"""
        text = SKILL_CREATOR.read_text(encoding="utf-8")
        self.assertIn("quick_validate", text)
        self.assertIn("angle brackets", text)
        self.assertIn("1024", text)



class GateRecipesRenameM4(unittest.TestCase):
    def test_craft_and_profile_skills_exist(self):
        self.assertTrue(GATE_RECIPES.is_file())
        self.assertTrue(CHECK_PROFILE.is_file())
        self.assertFalse((ROOT / ".claude" / "skills" / "deterministic-gates").exists())
        craft = GATE_RECIPES.read_text(encoding="utf-8")
        profile = CHECK_PROFILE.read_text(encoding="utf-8")
        self.assertIn("name: gate-recipes", craft)
        self.assertIn("name: check-profile", profile)
        self.assertIn("check-profile", craft)
        self.assertIn("gate-recipes", profile)
        self.assertIn("PRE_COMMIT_QUALITY", profile)
        self.assertIn("deterministic-gates", craft)  # redirect note


if __name__ == "__main__":
    unittest.main()
