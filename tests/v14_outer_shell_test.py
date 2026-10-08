import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAKE = ROOT / "flake.nix"
README = ROOT / "README.md"
NVMRC = ROOT / "presentation" / ".nvmrc"

# x86_64-darwin stays in `systems` but the pinned nixpkgs throws on it.
EVAL_SYSTEMS = ["x86_64-linux", "aarch64-linux", "aarch64-darwin"]
BINARIES = ["python3", "scala-cli", "node", "claude", "nono", "sbt", "jq", "yq"]
# Separates the shellHook banner from the probe output on stdout.
MARK = "--v14-probe--"


def outer_block():
    match = re.search(r"outer = pkgs\.mkShellNoCC \{(.*?)\n      \};", FLAKE.read_text(), re.S)
    assert match, "flake.nix has no `outer = pkgs.mkShellNoCC { ... };`"
    return match.group(1)


def in_outer(script):
    # --ignore-environment drops the host PATH, so only the shell's packages resolve.
    result = subprocess.run(
        ["nix", "develop", ".#outer", "--ignore-environment", "-c", "bash", "-c", f"echo {MARK}; {script}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr[-2000:]
    return result.stdout.split(MARK + "\n", 1)[1]


class FlakeShape(unittest.TestCase):
    def test_outer_inherits_default_and_adds_exactly_three_packages(self):
        block = outer_block()
        self.assertRegex(block, r"inputsFrom = \[\s*default\s*\];")
        packages = re.search(r"packages = \[(.*?)\];", block, re.S).group(1).split()
        self.assertEqual(packages, ["pkgs.python3", "pkgs.scala-cli", "pkgs.nodejs_22"])

    def test_systems_keep_all_four_entries(self):
        self.assertIn('systems = ["x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin"];', FLAKE.read_text())


class FlakeEval(unittest.TestCase):
    def test_outer_drv_path_evaluates_per_system(self):
        for system in EVAL_SYSTEMS:
            with self.subTest(system=system):
                result = subprocess.run(
                    ["nix", "eval", "--raw", f".#devShells.{system}.outer.drvPath"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr[-2000:])
                self.assertTrue(result.stdout.startswith("/nix/store/"), result.stdout)

    @unittest.skip("x86_64-darwin: the nixpkgs 26.11 pin dropped support for it")
    def test_outer_drv_path_evaluates_on_x86_64_darwin(self):
        pass


class OuterShellPath(unittest.TestCase):
    def test_binaries_resolve_to_the_nix_store(self):
        out = in_outer(" && ".join(f"command -v {b}" for b in BINARIES))
        paths = out.split()
        self.assertEqual(len(paths), len(BINARIES), out)
        for binary, path in zip(BINARIES, paths):
            with self.subTest(binary=binary):
                self.assertTrue(path.startswith("/nix/store/"), path)
                self.assertTrue(path.endswith("/" + binary), path)

    def test_node_major_matches_nvmrc(self):
        version = in_outer("node --version").strip()
        self.assertEqual(version.lstrip("v").split(".")[0], NVMRC.read_text().strip())

    def test_hivemind_shell_marker_is_outer(self):
        value = in_outer('printf %s "$HIVEMIND_SHELL"').strip()
        self.assertEqual(value, "outer")

    def test_bash_on_path_is_nix_and_has_mapfile(self):
        out = in_outer("command -v bash; bash -c 'mapfile -t _ < /dev/null; echo mapfile-ok'")
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertTrue(lines[0].startswith("/nix/store/"), lines[0])
        self.assertIn("mapfile-ok", out)


class Docs(unittest.TestCase):
    def test_readme_names_both_shells(self):
        text = README.read_text()
        self.assertRegex(text, r"(?m)^nix develop\s+#.*participant")
        self.assertRegex(text, r"(?m)^nix develop \.#outer\s+#.*director")
        self.assertIn(".envrc.example", text)
        self.assertIn("just --group outer", text)
        self.assertIn("SPEC.v14-outer-shell.md", text)

    def test_test_recipe_comment_names_outer_shell(self):
        text = (ROOT / "justfile").read_text()
        comment = re.search(r"((?:^#.*\n)+)(?:\[group\('outer'\)\]\n)?test:", text, re.M).group(1)
        self.assertIn("nix develop .#outer", comment)
        self.assertNotIn("installed on this machine", comment)


if __name__ == "__main__":
    unittest.main()
