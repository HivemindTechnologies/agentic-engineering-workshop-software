#!/usr/bin/env python3
import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUALITY = ROOT / "scripts" / "quality_gates.py"
MAP = ROOT / "hooks" / "quality-map.json"


class QualityTaxonomy(unittest.TestCase):
    def test_map_locks_min_base_max_and_defaults(self):
        data = json.loads(MAP.read_text())
        self.assertEqual(data["levels"], ["min", "base", "max"])
        self.assertEqual(data["defaults"]["commit"], "base")
        self.assertEqual(data["defaults"]["push"], "max")
        self.assertEqual(data["env"]["commit"], "PRE_COMMIT_QUALITY")
        self.assertEqual(data["env"]["push"], "PRE_PUSH_QUALITY")
        by_id = {g["id"]: g for g in data["gates"]}
        self.assertIn("skill-check", by_id)
        self.assertEqual(by_id["skill-check"]["level"], "min")
        self.assertEqual(by_id["spec-check"]["level"], "min")
        self.assertEqual(by_id["ambiguity-check"]["level"], "base")
        self.assertEqual(by_id["live-tests"]["level"], "max")

    def test_select_commit_defaults_and_monotonic_sets(self):
        env = {**os.environ}
        env.pop("PRE_COMMIT_QUALITY", None)
        base = subprocess.run(
            [str(QUALITY), "select", "commit"],
            capture_output=True,
            text=True,
            env=env,
            cwd=ROOT,
        )
        self.assertEqual(base.returncode, 0, base.stderr)
        base_ids = base.stdout.splitlines()
        self.assertIn("unit-tests", base_ids)
        self.assertIn("spec-check", base_ids)
        self.assertIn("ambiguity-check", base_ids)
        self.assertNotIn("live-tests", base_ids)

        mini = subprocess.run(
            [str(QUALITY), "select", "commit", "--quality", "min"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(mini.returncode, 0, mini.stderr)
        self.assertEqual(mini.stdout.splitlines(), ["unit-tests", "spec-check", "skill-check"])

        full = subprocess.run(
            [str(QUALITY), "select", "commit", "--quality", "max"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(full.returncode, 0, full.stderr)
        self.assertIn("live-tests", full.stdout.splitlines())
        self.assertEqual(full.stdout.splitlines()[:2], ["unit-tests", "spec-check"])

    def test_select_push_defaults_to_max_gap(self):
        env = {**os.environ}
        env.pop("PRE_PUSH_QUALITY", None)
        result = subprocess.run(
            [str(QUALITY), "select", "push", "--covered", "none"],
            capture_output=True,
            text=True,
            env=env,
            cwd=ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        ids = result.stdout.splitlines()
        self.assertEqual(ids[0], "unit-tests")
        self.assertEqual(ids[-1], "live-tests")


class QualityEnvControl(unittest.TestCase):
    def test_resolve_commit_unset_is_base_and_env_overrides(self):
        env = {**os.environ}
        env.pop("PRE_COMMIT_QUALITY", None)
        unset = subprocess.run(
            [str(QUALITY), "resolve", "commit"],
            capture_output=True,
            text=True,
            env=env,
            cwd=ROOT,
        )
        self.assertEqual(unset.returncode, 0, unset.stderr)
        self.assertEqual(unset.stdout.strip(), "base")

        for level in ("min", "base", "max"):
            env["PRE_COMMIT_QUALITY"] = level
            got = subprocess.run(
                [str(QUALITY), "resolve", "commit"],
                capture_output=True,
                text=True,
                env=env,
                cwd=ROOT,
            )
            self.assertEqual(got.returncode, 0, got.stderr)
            self.assertEqual(got.stdout.strip(), level)

    def test_garbage_quality_fails_closed(self):
        env = {**os.environ, "PRE_COMMIT_QUALITY": "nope"}
        bad = subprocess.run(
            [str(QUALITY), "resolve", "commit"],
            capture_output=True,
            text=True,
            env=env,
            cwd=ROOT,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("min", bad.stderr)
        self.assertIn("base", bad.stderr)
        self.assertIn("max", bad.stderr)

    def test_hint_and_just_quality_recipe(self):
        hint = subprocess.run(
            [str(QUALITY), "hint", "min"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(hint.returncode, 0, hint.stderr)
        self.assertIn("export PRE_COMMIT_QUALITY=min", hint.stdout)
        push_hint = subprocess.run(
            [str(QUALITY), "hint", "base", "--trigger", "pre-push"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(push_hint.returncode, 0, push_hint.stderr)
        self.assertIn("export PRE_PUSH_QUALITY=base", push_hint.stdout)
        justfile = (ROOT / "justfile").read_text()
        self.assertIn("quality *args:", justfile)
        self.assertIn("trigger=*", justfile)
        self.assertIn("scripts/quality_gates.py hint", justfile)
        self.assertTrue((ROOT / "scripts" / "quality_gates.py").is_file())
        shown = subprocess.run(
            ["just", "quality", "trigger=pre-push"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("trigger=pre-push gates:", shown.stdout)
        self.assertIn("live-tests", shown.stdout)



class QualityPushSkip(unittest.TestCase):
    def test_push_gap_after_base_and_full_skip_after_max(self):
        after_base = subprocess.run(
            [str(QUALITY), "select", "push", "--covered", "base", "--quality", "max"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(after_base.returncode, 0, after_base.stderr)
        self.assertEqual(after_base.stdout.splitlines(), ["live-tests"])

        after_max = subprocess.run(
            [str(QUALITY), "select", "push", "--covered", "max", "--quality", "max"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(after_max.returncode, 0, after_max.stderr)
        self.assertEqual(after_max.stdout.strip(), "")

    def test_receipt_sha_mismatch_runs_full_push_set(self):
        repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "q@example.com"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "Q"], cwd=repo, check=True)
        (repo / "README").write_text("x\n")
        subprocess.run(["git", "add", "README"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)
        tip = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
        git_dir = subprocess.run(
            ["git", "rev-parse", "--git-dir"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()
        receipt = repo / git_dir / "quality-receipt"
        receipt.write_text(
            json.dumps({"quality": "base", "tree": "deadbeef", "sha": "not-the-tip"}) + "\n"
        )

        import importlib.util

        spec = importlib.util.spec_from_file_location("quality_gates_mod", QUALITY)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)
        mapping = mod.load_map(MAP)
        covered_tip = mod.receipt_covers_tip(repo, tip, json.loads(receipt.read_text()))
        self.assertFalse(covered_tip)
        gap = mod.gates_above(mapping, None, "max")
        self.assertEqual([g["id"] for g in gap][0], "unit-tests")
        self.assertEqual([g["id"] for g in gap][-1], "live-tests")


class QualityHooksExist(unittest.TestCase):
    def test_pre_push_and_post_commit_tracked_and_executable(self):
        for name in ("pre-commit", "pre-push", "post-commit"):
            path = ROOT / "hooks" / name
            self.assertTrue(path.is_file(), name)
            self.assertTrue(path.stat().st_mode & stat.S_IXUSR, name)
            text = path.read_text()
            self.assertIn("quality_gates.py", text)
            self.assertNotIn("claude", text)
            self.assertNotIn("develop/", text)


if __name__ == "__main__":
    unittest.main()
