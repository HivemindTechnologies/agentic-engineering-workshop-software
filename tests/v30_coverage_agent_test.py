"""SPEC.v30 — coverage-guided testing agent."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "specs" / "SPEC.v30-coverage-guided-testing-agent.md"
EDGE = ROOT / "docs" / "specs" / "SPEC.v30-coverage-guided-testing-agent.md"
SPEC = ROOT / "docs" / "specs" / "SPEC.v30-coverage-guided-testing-agent.md"
FIXTURES = ROOT / "tests" / "fixtures" / "v30"
SKILL = ROOT / ".claude" / "skills" / "testing-agent" / "SKILL.md"
QUALITY_MAP = ROOT / "hooks" / "quality-map.json"

sys.path.insert(0, str(ROOT / "scripts"))
import howto_replay as hr  # noqa: E402
import testing_agent as ta  # noqa: E402
import uncovered_spots as spots  # noqa: E402


def run_script(*args: str, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / args[0]), *args[1:]],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=check,
    )


class ContractM0(unittest.TestCase):
    def test_happy_when_allowed(self):
        """SPEC.v30.M0.AC-happy-when-allowed / SPEC.v30.M0.AC1"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("opt-in", text.lower())
        self.assertIn("deterministic", text.lower())
        self.assertIn("testing-agent", text)

    def test_happy_when_forbidden(self):
        """SPEC.v30.M0.AC-happy-when-forbidden / SPEC.v30.M0.AC2"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("pre-commit", text)
        self.assertIn("pre-push", text)
        self.assertIn("unit-tests", text)
        self.assertIn("must not", text.lower())

    def test_happy_stop_conditions(self):
        """SPEC.v30.M0.AC-happy-stop-conditions / SPEC.v30.M0.AC3"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("max iterations", text.lower())
        self.assertIn("human abort", text.lower())
        self.assertIn("plateau", text.lower())

    def test_happy_land_requires_review(self):
        """SPEC.v30.M0.AC-happy-land-requires-review / SPEC.v30.M0.AC4"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("human review", text.lower())
        self.assertIn("M6", text)

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M0.AC-happy-unit-or-fixture / SPEC.v30.M0.AC5"""
        self.assertTrue(CONTRACT.is_file())
        self.assertTrue(SPEC.is_file())


class PathfindScalaM0(unittest.TestCase):
    def test_happy_inventory_and_tool(self):
        """SPEC.v30.M0-scala.AC-happy-inventory-and-tool / SPEC.v30.M0-scala.AC1"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("sbt-scoverage", text)
        self.assertIn("coverageReport", text)
        self.assertIn("statement", text.lower())

    def test_happy_baseline_sample(self):
        """SPEC.v30.M0-scala.AC-happy-baseline-sample / SPEC.v30.M0-scala.AC2"""
        sample = FIXTURES / "scala-spots-sample.json"
        self.assertTrue(sample.is_file())
        self.assertIn("scala-spots-sample.json", CONTRACT.read_text(encoding="utf-8"))

    def test_happy_uncovered_feed_shape(self):
        """SPEC.v30.M0-scala.AC-happy-uncovered-feed-shape / SPEC.v30.M0-scala.AC3"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn('"file"', text)
        self.assertIn('"line"', text)
        self.assertIn('"kind"', text)
        self.assertIn('"id"', text)

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M0-scala.AC-happy-unit-or-fixture / SPEC.v30.M0-scala.AC4"""
        self.assertIn("Scala coverage pathfind", CONTRACT.read_text(encoding="utf-8"))
        self.assertIn("deferred", CONTRACT.read_text(encoding="utf-8").lower())


class PathfindPythonM0(unittest.TestCase):
    def test_happy_inventory_and_tool(self):
        """SPEC.v30.M0-python.AC-happy-inventory-and-tool / SPEC.v30.M0-python.AC1"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("coverage.py", text)
        self.assertIn("stdlib", text.lower())
        self.assertIn("AST inventory", text)

    def test_happy_roots_pinned(self):
        """SPEC.v30.M0-python.AC-happy-roots-pinned / SPEC.v30.M0-python.AC2"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("`scripts/`", text)
        self.assertIn("Deferred", text)

    def test_happy_baseline_sample(self):
        """SPEC.v30.M0-python.AC-happy-baseline-sample / SPEC.v30.M0-python.AC3"""
        self.assertTrue((FIXTURES / "python-spots-sample.json").is_file())
        self.assertIn("python-spots-sample.json", CONTRACT.read_text(encoding="utf-8"))

    def test_happy_uncovered_feed_shape(self):
        """SPEC.v30.M0-python.AC-happy-uncovered-feed-shape / SPEC.v30.M0-python.AC4"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn('language:"python"', text.replace(" ", ""))
        self.assertIn("same JSON shape", text)

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M0-python.AC-happy-unit-or-fixture / SPEC.v30.M0-python.AC5"""
        self.assertIn("Python coverage pathfind", CONTRACT.read_text(encoding="utf-8"))


class ScanScalaM1(unittest.TestCase):
    def test_happy_scan_command(self):
        """SPEC.v30.M1-scala.AC-happy-scan-command / SPEC.v30.M1-scala.AC1"""
        script = ROOT / "scripts" / "coverage-scan"
        self.assertTrue(script.is_file())
        just = (ROOT / "justfile").read_text(encoding="utf-8")
        self.assertIn("coverage-scan-scala", just)

    def test_happy_machine_readable_spots(self):
        """SPEC.v30.M1-scala.AC-happy-machine-readable-spots / SPEC.v30.M1-scala.AC2"""
        completed = run_script(
            "coverage-scan",
            "scala",
            "--fixture",
            str(FIXTURES / "scala-spots-sample.json"),
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        data = json.loads(completed.stdout)
        self.assertEqual(spots.validate_report(data), [])
        self.assertGreaterEqual(len(data["spots"]), 1)

    def test_happy_deterministic_fixture(self):
        """SPEC.v30.M1-scala.AC-happy-deterministic-fixture / SPEC.v30.M1-scala.AC3"""
        xml = (FIXTURES / "cobertura-sample.xml").read_text(encoding="utf-8")
        data = spots.parse_cobertura_xml(xml, language="scala")
        self.assertEqual(spots.validate_report(data), [])
        ids = {s["id"] for s in data["spots"]}
        self.assertTrue(any("12" in i for i in ids))

    def test_happy_no_default_gate(self):
        """SPEC.v30.M1-scala.AC-happy-no-default-gate / SPEC.v30.M1-scala.AC4"""
        gate_ids = ta.quality_map_gate_ids(QUALITY_MAP)
        self.assertNotIn("coverage-scan", gate_ids)
        self.assertNotIn("testing-agent", gate_ids)
        self.assertIn("soft by default", CONTRACT.read_text(encoding="utf-8").lower())


class ScanPythonM1(unittest.TestCase):
    def test_happy_scan_command(self):
        """SPEC.v30.M1-python.AC-happy-scan-command / SPEC.v30.M1-python.AC1"""
        just = (ROOT / "justfile").read_text(encoding="utf-8")
        self.assertIn("coverage-scan-python", just)

    def test_happy_machine_readable_spots(self):
        """SPEC.v30.M1-python.AC-happy-machine-readable-spots / SPEC.v30.M1-python.AC2"""
        completed = run_script(
            "coverage-scan",
            "python",
            "--fixture",
            str(FIXTURES / "python-spots-sample.json"),
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        data = json.loads(completed.stdout)
        self.assertEqual(data["language"], "python")
        self.assertEqual(spots.validate_report(data), [])

    def test_happy_deterministic_fixture(self):
        """SPEC.v30.M1-python.AC-happy-deterministic-fixture / SPEC.v30.M1-python.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spots.json"
            completed = run_script(
                "coverage-scan",
                "python",
                "--fixture",
                str(FIXTURES / "python-spots-sample.json"),
                "--out",
                str(out),
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertTrue(out.is_file())
            self.assertEqual(spots.validate_report(spots.load_report(out)), [])

    def test_happy_no_default_gate(self):
        """SPEC.v30.M1-python.AC-happy-no-default-gate / SPEC.v30.M1-python.AC4"""
        self.assertNotIn("coverage-scan", ta.quality_map_gate_ids(QUALITY_MAP))


class HowtoReplayM2(unittest.TestCase):
    def test_happy_extract_howto(self):
        """SPEC.v30.M2-howto-replay.AC-happy-extract-howto / SPEC.v30.M2-howto-replay.AC1"""
        text = (FIXTURES / "sample-spec.md").read_text(encoding="utf-8")
        blocks = hr.extract_howto_blocks(text)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].milestone_id, "M0")
        self.assertEqual(blocks[0].commands, ["echo ok-m0", "true"])

    def test_happy_replay_runs(self):
        """SPEC.v30.M2-howto-replay.AC-happy-replay-runs / SPEC.v30.M2-howto-replay.AC2"""
        results = hr.replay_spec(
            FIXTURES / "sample-spec.md",
            cwd=ROOT,
            execute=True,
            milestone="M0",
        )
        self.assertEqual(results[0].status, "pass")

    def test_happy_adds_nothing(self):
        """SPEC.v30.M2-howto-replay.AC-happy-adds-nothing / SPEC.v30.M2-howto-replay.AC3"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("Adds nothing", text)
        self.assertIn("does not invent tests", text)
        skill = SKILL.read_text(encoding="utf-8")
        self.assertIn("adds nothing", skill.lower())

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M2-howto-replay.AC-happy-unit-or-fixture / SPEC.v30.M2-howto-replay.AC4"""
        calls: list[str] = []

        def fake_run(argv, **kwargs):
            calls.append(argv[-1])

            class R:
                returncode = 0
                stderr = ""
                stdout = ""

            return R()

        block = hr.HowtoBlock("M0", "t", ["echo a", "echo b"])
        result = hr.replay_block(block, cwd=ROOT, execute=True, runner=fake_run)
        self.assertEqual(result.status, "pass")
        self.assertEqual(calls, ["echo a", "echo b"])

    def test_sad_missing_howto(self):
        """SPEC.v30.M2-howto-replay.AC-sad-missing-howto / SPEC.v30.M2-howto-replay.AC5"""
        results = hr.replay_spec(
            FIXTURES / "sample-spec.md",
            cwd=ROOT,
            execute=False,
            milestone="M1",
        )
        self.assertEqual(results[0].status, "miss")
        self.assertIn("no How to test", results[0].detail)


class AgentShellM3(unittest.TestCase):
    def test_happy_mode_entrypoint(self):
        """SPEC.v30.M3.AC-happy-mode-entrypoint / SPEC.v30.M3.AC1"""
        completed = run_script("testing-agent", "modes")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        for mode in ("replay", "whitebox", "blackbox"):
            self.assertIn(mode, completed.stdout)
        self.assertTrue(SKILL.is_file())
        self.assertIn("opt-in", SKILL.read_text(encoding="utf-8").lower())
        just = (ROOT / "justfile").read_text(encoding="utf-8")
        self.assertIn("testing-agent", just)

    def test_happy_loop_bounds(self):
        """SPEC.v30.M3.AC-happy-loop-bounds / SPEC.v30.M3.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("whitebox", max_iterations=2)
            spots_list = [
                {"id": "a", "file": "f", "line": 1, "kind": "statement"},
                {"id": "b", "file": "f", "line": 2, "kind": "statement"},
            ]
            ta.whitebox_iteration(session, spots_list)
            ta.whitebox_iteration(session, spots_list)
            stopped = ta.whitebox_iteration(session, spots_list)
            self.assertTrue(stopped.get("stopped"))
            self.assertEqual(session.iteration, 2)
            self.assertTrue((session.log_dir / "session.json").is_file())

    def test_happy_replay_delegates(self):
        """SPEC.v30.M3.AC-happy-replay-delegates / SPEC.v30.M3.AC3"""
        completed = run_script(
            "testing-agent",
            "replay",
            str(FIXTURES / "sample-spec.md"),
            "--milestone",
            "M0",
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("pass", completed.stdout)

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M3.AC-happy-unit-or-fixture / SPEC.v30.M3.AC4"""
        self.assertEqual(ta.MODES, ("replay", "whitebox", "blackbox"))

    def test_sad_unknown_mode(self):
        """SPEC.v30.M3.AC-sad-unknown-mode / SPEC.v30.M3.AC5"""
        with self.assertRaises(ValueError) as ctx:
            ta.new_session("purple")
        self.assertIn("unknown mode", str(ctx.exception))
        completed = run_script("testing-agent", "context", "purple")
        # argparse rejects before our handler when using context choices;
        # exercise CLI modes path via whitebox with bad max via direct API only.
        self.assertIn(completed.returncode, (1, 2))


class WhiteboxM4(unittest.TestCase):
    def test_happy_context_bundle(self):
        """SPEC.v30.M4-whitebox.AC-happy-context-bundle / SPEC.v30.M4-whitebox.AC1"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("whitebox")
            bundle = ta.whitebox_context(
                spots_path=FIXTURES / "python-spots-sample.json",
                session=session,
            )
            self.assertEqual(bundle["mode"], "whitebox")
            self.assertIn("scripts/", bundle["source_roots"][0])
            self.assertGreaterEqual(len(bundle["uncovered_spots"]), 1)
            self.assertIn("empty input", bundle["edge_cases"])
            self.assertEqual(bundle["failed_attempts"], [])

    def test_happy_targets_coverage(self):
        """SPEC.v30.M4-whitebox.AC-happy-targets-coverage / SPEC.v30.M4-whitebox.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("whitebox", max_iterations=2)
            spots_list = [
                {"id": "spot-a", "file": "a", "line": 1, "kind": "statement"},
                {"id": "spot-b", "file": "b", "line": 2, "kind": "statement"},
            ]
            ta.whitebox_iteration(session, spots_list)
            ta.whitebox_iteration(session, spots_list)
            self.assertEqual(session.aimed_spots, ["spot-a", "spot-b"])

    def test_happy_failed_attempts_visible(self):
        """SPEC.v30.M4-whitebox.AC-happy-failed-attempts-visible / SPEC.v30.M4-whitebox.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("whitebox", max_iterations=2)
            spots_list = [{"id": "x", "file": "f", "line": 1, "kind": "statement"}]
            ta.whitebox_iteration(session, spots_list, probe=lambda _s: False)
            bundle = ta.whitebox_context(spots_path=None, session=session)
            self.assertEqual(len(bundle["failed_attempts"]), 1)
            self.assertFalse(bundle["failed_attempts"][0]["ok"])

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M4-whitebox.AC-happy-unit-or-fixture / SPEC.v30.M4-whitebox.AC4"""
        self.assertTrue(EDGE.is_file())

    def test_sad_no_silent_blackbox_bleed(self):
        """SPEC.v30.M4-whitebox.AC-sad-no-silent-blackbox-bleed / SPEC.v30.M4-whitebox.AC5"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("blackbox")
            bundle = ta.blackbox_context(session=session)
            self.assertNotIn("uncovered_spots", bundle)
            self.assertNotIn("source_roots", bundle)
            self.assertNotIn("edge_cases", bundle)


class BlackboxM5(unittest.TestCase):
    def test_happy_shielded_context(self):
        """SPEC.v30.M5-blackbox.AC-happy-shielded-context / SPEC.v30.M5-blackbox.AC1"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("blackbox")
            bundle = ta.blackbox_context(public_brief="list todos", session=session)
            self.assertEqual(bundle["mode"], "blackbox")
            self.assertEqual(bundle["public_brief"], "list todos")
            for banned in (
                "uncovered_spots",
                "source_roots",
                "edge_cases",
                "edge_cases_path",
                "failed_attempts",
            ):
                self.assertNotIn(banned, bundle)

    def test_happy_sim_sandbox(self):
        """SPEC.v30.M5-blackbox.AC-happy-sim-sandbox / SPEC.v30.M5-blackbox.AC2"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SANDBOX_ROOT = Path(tmp) / "box"  # type: ignore[misc]
            path = ta.ensure_sandbox()
            self.assertTrue(path.is_dir())
            self.assertTrue((path / "README.md").is_file())
            self.assertIn("blackbox-sandbox", CONTRACT.read_text(encoding="utf-8"))

    def test_happy_fresh_session(self):
        """SPEC.v30.M5-blackbox.AC-happy-fresh-session / SPEC.v30.M5-blackbox.AC3"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("blackbox")
            session.failed_attempts.append({"ok": False})
            fresh = ta.blackbox_context(session=session, retain_failures=False)
            self.assertTrue(fresh["fresh_session"])
            self.assertNotIn("failed_attempts", fresh)
            retained = ta.blackbox_context(session=session, retain_failures=True)
            self.assertIn("failed_attempts", retained)
            self.assertIn("breaks default shield", retained["retention"])

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M5-blackbox.AC-happy-unit-or-fixture / SPEC.v30.M5-blackbox.AC4"""
        self.assertIn("shielded", CONTRACT.read_text(encoding="utf-8").lower())

    def test_sad_reject_whitebox_injection(self):
        """SPEC.v30.M5-blackbox.AC-sad-reject-whitebox-injection / SPEC.v30.M5-blackbox.AC5"""
        with tempfile.TemporaryDirectory() as tmp:
            ta.SESSION_ROOT = Path(tmp)  # type: ignore[misc]
            session = ta.new_session("blackbox")
            with self.assertRaises(ValueError):
                ta.blackbox_context(
                    session=session,
                    inject={"uncovered_spots": [{"id": "x"}]},
                )


class LandM6(unittest.TestCase):
    def test_happy_review_before_land(self):
        """SPEC.v30.M6.AC-happy-review-before-land / SPEC.v30.M6.AC1"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("Human accept", text)
        self.assertIn("auto-lands", text.lower())
        self.assertIn("human accept", SKILL.read_text(encoding="utf-8").lower())

    def test_happy_deterministic_once_landed(self):
        """SPEC.v30.M6.AC-happy-deterministic-once-landed / SPEC.v30.M6.AC2"""
        text = CONTRACT.read_text(encoding="utf-8").lower()
        self.assertIn("deterministic", text)
        self.assertIn("no live llm", text)

    def test_happy_fq_hygiene(self):
        """SPEC.v30.M6.AC-happy-fq-hygiene / SPEC.v30.M6.AC3"""
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("FQ", text)
        self.assertIn("v26", text)

    def test_happy_gates_unchanged_by_default(self):
        """SPEC.v30.M6.AC-happy-gates-unchanged-by-default / SPEC.v30.M6.AC4"""
        ids = ta.quality_map_gate_ids(QUALITY_MAP)
        self.assertEqual(
            ids,
            [
                "unit-tests",
                "spec-check",
                "skill-check",
                "ambiguity-check",
                "prompt-distance",
                "lesson-status-smooth",
                "live-tests",
            ],
        )
        self.assertIn("quality-map", CONTRACT.read_text(encoding="utf-8"))

    def test_happy_unit_or_fixture(self):
        """SPEC.v30.M6.AC-happy-unit-or-fixture / SPEC.v30.M6.AC5"""
        missing = ta.assert_land_rules(CONTRACT.read_text(encoding="utf-8"))
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
