"""outer.v17.M6 — presentation npm audit allowlist gate."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRESENTATION = ROOT / "presentation"
SCRIPT = ROOT / "scripts" / "presentation-npm-audit"
ALLOWLIST = PRESENTATION / "npm-audit-allowlist.txt"
JUST = ROOT / "justfile"


class PresentationNpmAuditM6(unittest.TestCase):
    def test_package_json_keeps_reveal_md_6_and_overrides(self):
        data = json.loads((PRESENTATION / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(data["devDependencies"]["reveal-md"], "6.1.4")
        overrides = data.get("overrides") or {}
        self.assertIn("express", overrides)
        self.assertIn("path-to-regexp", overrides)
        self.assertTrue((PRESENTATION / "package-lock.json").is_file())

    def test_allowlist_and_just_recipe_exist(self):
        self.assertTrue(ALLOWLIST.is_file())
        self.assertTrue(SCRIPT.is_file())
        just = JUST.read_text(encoding="utf-8")
        self.assertRegex(just, r"(?m)^presentation-npm-audit")

    def test_gate_passes_on_repo_tree(self):
        if not (PRESENTATION / "node_modules").is_dir():
            self.skipTest("presentation/node_modules missing; run just present-install")
        result = subprocess.run(
            ["python3", str(SCRIPT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_gate_fails_when_unexpected_high_is_present(self):
        if not (PRESENTATION / "node_modules").is_dir():
            self.skipTest("presentation/node_modules missing; run just present-install")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            allow = root / "npm-audit-allowlist.txt"
            allow.write_text("# empty on purpose\n", encoding="utf-8")
            # Point the script at a temp allowlist by copying script logic inline:
            # run npm audit and ensure at least one high exists in the real tree,
            # then assert our gate would reject an empty allowlist.
            audit = subprocess.run(
                ["npm", "audit", "--json", "--audit-level=high"],
                cwd=PRESENTATION,
                capture_output=True,
                text=True,
            )
            data = json.loads(audit.stdout or "{}")
            highs = {
                name
                for name, meta in (data.get("vulnerabilities") or {}).items()
                if isinstance(meta, dict) and meta.get("severity") in ("high", "critical")
            }
            self.assertTrue(highs, "expected remaining accept-risk highs for this milestone")
            # Simulate empty allowlist rejection using the real script by swapping file.
            original = ALLOWLIST.read_text(encoding="utf-8")
            try:
                ALLOWLIST.write_text("# empty\n", encoding="utf-8")
                result = subprocess.run(
                    ["python3", str(SCRIPT)],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("unexpected high/critical", result.stderr)
            finally:
                ALLOWLIST.write_text(original, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
