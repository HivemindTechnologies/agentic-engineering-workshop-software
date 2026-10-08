"""outer.v20.M8 — Backstage POC yarn audit allowlist gate."""

from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POC = ROOT / "third_party" / "backstage-poc"
APP = POC / "backstage-app"
VENDOR = POC / "VENDOR.md"
ALLOWLIST = POC / "yarn-audit-allowlist.txt"
SCRIPT = ROOT / "scripts" / "backstage-yarn-audit"
JUST = ROOT / "justfile"


class BackstageYarnAuditM8(unittest.TestCase):
    def test_vendor_pin_and_resolutions_exist(self):
        self.assertTrue(VENDOR.is_file())
        text = VENDOR.read_text(encoding="utf-8")
        self.assertRegex(text, r"Pinned commit:\s*`[0-9a-f]{7,40}`")
        data = json.loads((APP / "package.json").read_text(encoding="utf-8"))
        resolutions = data.get("resolutions") or {}
        for key in ("vm2", "websocket-driver", "shell-quote", "tar"):
            self.assertIn(key, resolutions)
        self.assertTrue((APP / "yarn.lock").is_file())

    def test_allowlist_and_just_recipe_exist(self):
        self.assertTrue(ALLOWLIST.is_file())
        self.assertTrue(SCRIPT.is_file())
        self.assertRegex(JUST.read_text(encoding="utf-8"), r"(?m)^backstage-yarn-audit")

    def test_gate_passes_when_modules_present(self):
        if not (APP / "node_modules").is_dir():
            self.skipTest("backstage-app/node_modules missing; run just architecture-backstage-install")
        result = subprocess.run(
            ["python3", str(SCRIPT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_gate_fails_on_empty_allowlist(self):
        if not (APP / "node_modules").is_dir():
            self.skipTest("backstage-app/node_modules missing; run just architecture-backstage-install")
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
