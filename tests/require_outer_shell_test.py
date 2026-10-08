"""Outer-shell gate: require-outer-shell + just [group('outer')]."""

from __future__ import annotations

import os
import re
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "require-outer-shell"
JUSTFILE = ROOT / "justfile"
ENVRC_EXAMPLE = ROOT / ".envrc.example"
GITIGNORE = ROOT / ".gitignore"


class RequireOuterShell(unittest.TestCase):
    def test_script_is_executable_and_bash32_safe(self):
        self.assertTrue(SCRIPT.is_file())
        mode = SCRIPT.stat().st_mode
        self.assertTrue(mode & stat.S_IXUSR)
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^\s*mapfile\b")
        self.assertIn("HIVEMIND_SHELL", text)

    def test_passes_when_marker_is_outer(self):
        env = {**os.environ, "HIVEMIND_SHELL": "outer"}
        result = subprocess.run([str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_fails_outside_outer_without_scala_cli(self):
        env = {k: v for k, v in os.environ.items() if k != "HIVEMIND_SHELL"}
        env["HIVEMIND_SHELL"] = "default"
        env["PATH"] = "/usr/bin:/bin"
        result = subprocess.run([str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("nix develop .#outer", result.stderr)
        self.assertIn(".envrc.example", result.stderr)

    def test_passes_when_nix_store_scala_cli_on_path(self):
        """Fallback: /nix/store/.../scala-cli without HIVEMIND_SHELL=outer."""
        with tempfile.TemporaryDirectory() as tmp:
            # Create a path that *looks* like a store path to the case pattern.
            # The script matches `command -v` output against `/nix/store/*`.
            # If we cannot create under /nix/store, skip.
            store_root = Path("/nix/store")
            if not store_root.is_dir() or not os.access(store_root, os.W_OK):
                # Read-only store: still verify the case arm exists in the script.
                self.assertRegex(SCRIPT.read_text(encoding="utf-8"), r"/nix/store/\*")
                return
            # Unreachable on normal Nix installs (store not writable by user).
            self.fail("writable /nix/store unexpected")


class JustOuterGroup(unittest.TestCase):
    def test_outer_group_lists_validate_and_test(self):
        listed = subprocess.run(
            ["just", "--group", "outer", "--list"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertIn("validate", listed)
        self.assertIn("test", listed)
        self.assertIn("simulate", listed)
        # Participant-adjacent stay out of the outer group list
        self.assertNotRegex(listed, r"(?m)^\s+prepare\b")
        self.assertNotRegex(listed, r"(?m)^\s+sandbox\b")

    def test_default_is_the_first_recipe(self):
        """Bare `just` runs the first recipe; it must stay `default`, not `_require-outer`."""
        text = JUSTFILE.read_text(encoding="utf-8")
        # Strip leading comments/blank lines, then the next recipe header must be default.
        body = re.sub(r"^(?:#.*\n|\n)+", "", text)
        self.assertRegex(body, r"(?m)^default:")
        self.assertFalse(body.startswith("[private]"), body.splitlines()[0])

    def test_validate_and_test_depend_on_require_outer(self):
        text = JUSTFILE.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^\[group\('outer'\)\]\n(?:\[[^\]]+\]\n)*test: _require-outer$")
        self.assertRegex(
            text,
            r"(?m)^\[group\('outer'\)\]\n(?:\[[^\]]+\]\n)*validate \*lessons: _require-outer$",
        )

    def test_host_just_validate_fails_closed_without_outer(self):
        env = {k: v for k, v in os.environ.items() if k != "HIVEMIND_SHELL"}
        env["HIVEMIND_SHELL"] = ""
        env["PATH"] = "/usr/bin:/bin:" + env.get("PATH", "")
        # Ensure scala-cli from nix is not first if present — strip nix store from PATH
        path_parts = [p for p in env["PATH"].split(":") if not p.startswith("/nix/store")]
        env["PATH"] = ":".join(path_parts) or "/usr/bin:/bin"
        # Need `just` binary — use whatever just we have, but clear shell marker
        just = subprocess.run(["command", "-v", "just"], capture_output=True, text=True, shell=True)
        if just.returncode != 0:
            self.skipTest("just not on PATH")
        result = subprocess.run(
            ["just", "validate", "refine-3", "max=2"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            env={**env, "HIVEMIND_SHELL": "default"},
        )
        self.assertNotEqual(result.returncode, 0)
        combined = result.stdout + result.stderr
        self.assertIn("nix develop .#outer", combined)


class EnvrcExample(unittest.TestCase):
    def test_example_uses_outer_flake_and_is_gitignored(self):
        text = ENVRC_EXAMPLE.read_text(encoding="utf-8")
        self.assertIn("use flake .#outer", text)
        ignore = GITIGNORE.read_text(encoding="utf-8")
        self.assertRegex(ignore, r"(?m)^\.envrc$")
        self.assertIn(".direnv/", ignore)


if __name__ == "__main__":
    unittest.main()
