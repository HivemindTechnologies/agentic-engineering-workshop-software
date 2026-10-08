"""SPEC.v26.M8 — AC association skill / propose loop."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".claude" / "skills" / "ac-associate" / "SKILL.md"
SCRIPT = ROOT / "scripts" / "ac-associate"
BRIDGE = ROOT / "scripts" / "ac-bridge"
DOCS = ROOT / "docs" / "specs" / "SPEC.v26-ac-identity-and-test-bridge.md"


def run(cmd, *, env=None, cwd=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
        env=merged,
        cwd=cwd or ROOT,
    )


def write_spec(directory: Path, name: str, body: str) -> Path:
    path = directory / name
    path.write_text(body, encoding="utf-8")
    return path


class AssociateM8(unittest.TestCase):
    def test_agent_or_skill(self):
        """SPEC.v26.M8.AC-agent-or-skill / SPEC.v26.M8.AC1"""
        self.assertTrue(SKILL.is_file())
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("name: ac-associate", text)
        self.assertIn("STOP for human confirm", text)
        self.assertIn("ac-associate propose", text)
        self.assertIn("loop", text.lower())
        self.assertIn("deferred", text.lower())
        self.assertTrue(SCRIPT.is_file())
        # Propose on a clean migrated scope stays quiet / exit 0.
        result = run([str(SCRIPT), "propose", "v1"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ac-associate:", result.stdout)

    def test_does_not_auto_commit(self):
        """SPEC.v26.M8.AC-does-not-auto-commit / SPEC.v26.M8.AC2"""
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("Do not mark milestones `✅ DONE`", text)
        self.assertIn("Do not commit", text)
        script = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("Does not edit files, commit, or mark milestones DONE", script)
        self.assertIn("does not auto-commit", script)
        # Script never shells out to git.
        self.assertNotIn("git ", script)
        self.assertNotIn("subprocess", script)

    def test_unit_or_fixture(self):
        """SPEC.v26.M8.AC-unit-or-fixture / SPEC.v26.M8.AC3"""
        # Loop contract phrases + check fails on a deliberate gap fixture.
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("Pin scope", text)
        self.assertIn("STOP for human confirm", text)
        self.assertRegex(text.lower(), r"clean.*deferred|deferred")
        with tempfile.TemporaryDirectory() as tmp:
            orphan = write_spec(
                Path(tmp),
                "SPEC.v92-assoc-gap.md",
                "\n".join(
                    [
                        "## M1: Gap (Status: ✅ DONE)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [x] happy-needs-link: deliberate missing FQ for associate check",
                        "",
                    ]
                ),
            )
            check = run([str(SCRIPT), "check", str(orphan)])
            self.assertNotEqual(check.returncode, 0)
            self.assertIn("missing test ref", check.stdout + check.stderr)
            propose = run([str(SCRIPT), "propose", str(orphan)])
            self.assertEqual(propose.returncode, 0, propose.stderr)
            self.assertIn("GAP", propose.stdout)
            self.assertIn("STOP for human confirm", propose.stdout)
        # Docs point at the skill/tooling family.
        docs = DOCS.read_text(encoding="utf-8")
        self.assertIn("ac-bridge", docs)


if __name__ == "__main__":
    unittest.main()
