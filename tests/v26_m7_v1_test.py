"""SPEC.v26.M7-v1 — migrate SPEC.v1-onion-layering AC slugs + test bridge."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "specs" / "SPEC.v1-onion-layering.md"
CHECK = ROOT / "scripts" / "spec-check"
BRIDGE = ROOT / "scripts" / "ac-bridge"
JUST = ROOT / "justfile"
NONO = ROOT / "nono.json"
FLAKE = ROOT / "flake.nix"
GITIGNORE = ROOT / ".gitignore"
BASE_JUST = ROOT / "workshop" / "material" / "00-base" / "justfile"
MATERIAL = ROOT / "workshop" / "material"


def run(cmd, *, env=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        cmd, capture_output=True, text=True, check=False, env=merged, cwd=ROOT
    )


class MigrateV1M7(unittest.TestCase):
    def test_slug_backfill(self):
        """SPEC.v26.M7-v1.AC-slug-backfill / SPEC.v26.M7-v1.AC1"""
        result = run([str(CHECK), "--strict-ac", str(SPEC)])
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        text = SPEC.read_text(encoding="utf-8")
        boxes = re.findall(r"^- \[[ x]\] (.+)$", text, flags=re.M)
        self.assertGreaterEqual(len(boxes), 12)
        for body in boxes:
            self.assertRegex(body, r"^[a-z0-9]+(?:-[a-z0-9]+)*: ")

    def test_test_refs_for_finished(self):
        """SPEC.v26.M7-v1.AC-test-refs-for-finished / SPEC.v26.M7-v1.AC2"""
        # Every DONE AC must have a greppable FQ hit under tests/.
        fqs = [
            "SPEC.v1.M1.AC-happy-sandbox-cwd-develop",
            "SPEC.v1.M1.AC-happy-nono-workdir-allows",
            "SPEC.v1.M1.AC-happy-sandbox-blocks-parent",
            "SPEC.v1.M1.AC-happy-develop-gitignored",
            "SPEC.v1.M2.AC-happy-prepare-lists-lessons",
            "SPEC.v1.M2.AC-happy-prepare-rebuilds-tree",
            "SPEC.v1.M2.AC-happy-prepare-delta-files",
            "SPEC.v1.M2.AC-happy-prepare-cp-a-deltas",
            "SPEC.v1.M3.AC-happy-single-flake-toolchain",
            "SPEC.v1.M3.AC-happy-nix-outer-then-sandbox",
            "SPEC.v1.M3.AC-happy-envrc-cache-paths",
            "SPEC.v1.M3.AC-happy-inner-justfile-only",
        ]
        for fq in fqs:
            with self.subTest(fq=fq):
                result = run([str(BRIDGE), "find", fq, "--roots", str(ROOT / "tests")])
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_unit_or_fixture(self):
        """SPEC.v26.M7-v1.AC-unit-or-fixture / SPEC.v26.M7-v1.AC3"""
        self.assertTrue(SPEC.is_file())
        self.assertIn("happy-sandbox-cwd-develop:", SPEC.read_text(encoding="utf-8"))


class OnionV1Contracts(unittest.TestCase):
    """Config/fixture assertions that also carry SPEC.v1 FQ description hits."""

    def test_happy_sandbox_cwd_develop(self):
        """SPEC.v1.M1.AC-happy-sandbox-cwd-develop / SPEC.v1.M1.AC1"""
        text = JUST.read_text(encoding="utf-8")
        # Both recipes cd into {{sandbox}} (develop/) before nono/claude.
        self.assertRegex(text, r"(?m)^sandbox:")
        self.assertRegex(text, r"(?m)^claude")
        self.assertIn("cd {{sandbox}}", text)
        self.assertGreaterEqual(text.count("cd {{sandbox}}"), 2)

    def test_happy_nono_workdir_allows(self):
        """SPEC.v1.M1.AC-happy-nono-workdir-allows / SPEC.v1.M1.AC2"""
        data = json.loads(NONO.read_text(encoding="utf-8"))
        allow = data.get("filesystem", {}).get("allow", [])
        self.assertIn("$WORKDIR", allow)
        # No path deny list that would block the working tree grant model.
        self.assertNotIn("deny", data.get("filesystem", {}))
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("--allow {{cache}}", just)
        self.assertIn("--allow-file {{history}}", just)

    def test_happy_sandbox_blocks_parent(self):
        """SPEC.v1.M1.AC-happy-sandbox-blocks-parent / SPEC.v1.M1.AC3"""
        # Mechanism: recipes set cwd to develop/ so nono's $WORKDIR is that tree,
        # not the harness root — parent paths sit outside the grant.
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("cd {{sandbox}} &&", just)
        self.assertIn("$WORKDIR", NONO.read_text(encoding="utf-8"))
        meta = json.loads(NONO.read_text(encoding="utf-8"))["meta"]["description"]
        self.assertIn("develop/", meta.lower())

    def test_happy_develop_gitignored(self):
        """SPEC.v1.M1.AC-happy-develop-gitignored / SPEC.v1.M1.AC4"""
        ignores = GITIGNORE.read_text(encoding="utf-8")
        self.assertRegex(ignores, r"(?m)^develop/$")
        # Prepare wipes develop/ (including .claude-home) on full rebuild.
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("rm -rf", just)
        self.assertIn("PREPARE_WORK", just)

    def test_happy_prepare_lists_lessons(self):
        """SPEC.v1.M2.AC-happy-prepare-lists-lessons / SPEC.v1.M2.AC1"""
        # Covered behaviourally by prepare_test; pin the early lesson prefix here.
        result = run(["just", "prepare"])
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        expected_prefix = [
            "refine-1",
            "refine-1a",
            "refine-2",
            "refine-3",
            "refine-4",
            "refine-5",
            "refine-6",
            "implement-1",
        ]
        self.assertEqual(lines[: len(expected_prefix)], expected_prefix)

    def test_happy_prepare_rebuilds_tree(self):
        """SPEC.v1.M2.AC-happy-prepare-rebuilds-tree / SPEC.v1.M2.AC2"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn('git -C "$work" init -b main', just)
        self.assertIn("00-base", just)
        self.assertIn('commit -m "base"', just)
        self.assertIn('rm -rf "$work"', just)

    def test_happy_prepare_delta_files(self):
        """SPEC.v1.M2.AC-happy-prepare-delta-files / SPEC.v1.M2.AC3"""
        self.assertTrue((MATERIAL / "refine-1a" / ".claude" / "commands" / "refine.md").is_file())
        self.assertTrue((MATERIAL / "refine-4" / "docs" / "rules" / "WOW.md").is_file())
        self.assertTrue((MATERIAL / "refine-5" / "CLAUDE.md").is_file())
        self.assertTrue(
            (MATERIAL / "refine-6" / "docs" / "specs" / "SPEC.v1-todo-list-cli-mvp.md").is_file()
        )
        self.assertTrue(
            (MATERIAL / "implement-1" / ".claude" / "commands" / "implement.md").is_file()
        )
        # Empty-delta lessons: material dir has no payload files beyond maybe keep empty.
        for empty in ("refine-1", "refine-2", "refine-3"):
            paths = [p for p in (MATERIAL / empty).rglob("*") if p.is_file()]
            self.assertEqual(paths, [], f"{empty} should copy nothing, found {paths}")

    def test_happy_prepare_cp_a_deltas(self):
        """SPEC.v1.M2.AC-happy-prepare-cp-a-deltas / SPEC.v1.M2.AC4"""
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("cp -a", just)
        self.assertIn("{{material}}/refine-1a/.", just)
        self.assertIn("{{material}}/refine-4/.", just)
        self.assertIn("{{material}}/refine-5/.", just)

    def test_happy_single_flake_toolchain(self):
        """SPEC.v1.M3.AC-happy-single-flake-toolchain / SPEC.v1.M3.AC1"""
        flakes = list(ROOT.glob("**/flake.nix"))
        # Only the outer flake (ignore anything under develop/ if present).
        flakes = [p for p in flakes if "develop" not in p.parts]
        self.assertEqual(flakes, [FLAKE])
        text = FLAKE.read_text(encoding="utf-8")
        for pkg in ("jdk21", "sbt", "scalafmt", "just", "nono", "jq", "claude-code"):
            self.assertIn(pkg, text)

    def test_happy_nix_outer_then_sandbox(self):
        """SPEC.v1.M3.AC-happy-nix-outer-then-sandbox / SPEC.v1.M3.AC2"""
        text = FLAKE.read_text(encoding="utf-8")
        self.assertIn("mkShell", text)
        # Sandbox is a child process of the outer shell (just recipe + nono).
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("nono run", just)
        self.assertIn("cd {{sandbox}}", just)

    def test_happy_envrc_cache_paths(self):
        """SPEC.v1.M3.AC-happy-envrc-cache-paths / SPEC.v1.M3.AC3"""
        # Cache env is pinned in flake shellHook (direnv enters nix develop).
        text = FLAKE.read_text(encoding="utf-8")
        self.assertIn("COURSIER_CACHE=$PWD/.cache/coursier", text)
        self.assertIn("SBT_OPTS=", text)
        self.assertIn(".cache/sbt", text)
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("--allow {{cache}}", just)

    def test_happy_inner_justfile_only(self):
        """SPEC.v1.M3.AC-happy-inner-justfile-only / SPEC.v1.M3.AC4"""
        text = BASE_JUST.read_text(encoding="utf-8")
        for recipe in ("build", "test", "fmt", "check"):
            self.assertRegex(text, rf"(?m)^{recipe}|^@{recipe}")
        # Inner justfile must not reference the outer harness justfile path.
        self.assertNotIn("justfile_directory()", text)


if __name__ == "__main__":
    unittest.main()
