import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ClaudeLoginTest(unittest.TestCase):
    # On Linux the login sits in $CLAUDE_CONFIG_DIR/.credentials.json, and
    # `just prepare` deletes develop/.claude-home. Every recipe must point the
    # credential store back at the host login, or the sandboxed claude starts
    # logged out.
    def test_every_recipe_reads_the_host_login(self):
        dump = subprocess.run(
            ["just", "--dump", "--dump-format", "json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(dump.returncode, 0, dump.stderr)
        store = json.loads(dump.stdout)["assignments"].get("CLAUDE_SECURESTORAGE_CONFIG_DIR")
        self.assertIsNotNone(store, "CLAUDE_SECURESTORAGE_CONFIG_DIR is not set")
        self.assertTrue(store["export"])
        self.assertEqual(store["value"], "")


if __name__ == "__main__":
    unittest.main()
