"""SPEC.v26.M1 / M1a — AC identity contract and complex slug grammar."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "specs" / "SPEC.v26-ac-identity-and-test-bridge.md"
REFINE = ROOT / ".claude" / "skills" / "refine" / "SKILL.md"
CHECK = ROOT / "scripts" / "spec-check"
SCALA = ROOT / "scripts" / "spec-check-scala" / "run"


def load_ac_identity():
    path = ROOT / "scripts" / "ac_identity.py"
    spec = importlib.util.spec_from_file_location("ac_identity", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules["ac_identity"] = module
    spec.loader.exec_module(module)
    return module


ac_identity = load_ac_identity()


SAMPLE_BODY = [
    "- [ ] happy-empty-list: list returns [] when store is empty",
    "- [ ] sad-missing-file: missing path exits non-zero",
    "- [ ] edge-unicode-path: unicode path round-trips",
    "- [ ] fq-and-index-aliases: non-classifier slug stays legal",
]


class AcIdentityContractM1(unittest.TestCase):
    def test_happy_line_shape_and_uniqueness(self):
        """SPEC.v26.M1.AC-happy-line-shape / SPEC.v26.M1.AC1"""
        criteria = ac_identity.parse_criteria_block(SAMPLE_BODY)
        self.assertEqual(len(criteria), 4)
        self.assertEqual(criteria[0].slug, "happy-empty-list")
        self.assertEqual(criteria[0].acn, "AC1")
        self.assertTrue(ac_identity.slug_unique(criteria))
        dup = ac_identity.parse_criteria_block(
            SAMPLE_BODY + ["- [ ] happy-empty-list: duplicate slug"]
        )
        self.assertFalse(ac_identity.slug_unique(dup))
        phrases = ac_identity.contract_phrases()
        self.assertEqual(phrases["line_shape"], "- [ ] <slug>: <text>")

    def test_happy_classifier_convention_not_enum(self):
        """SPEC.v26.M1.AC-happy-classifier-convention / SPEC.v26.M1.AC2"""
        criteria = ac_identity.parse_criteria_block(SAMPLE_BODY)
        self.assertTrue(ac_identity.prefers_classifier("happy-empty-list"))
        self.assertTrue(ac_identity.prefers_classifier("sad-missing-file"))
        self.assertTrue(ac_identity.prefers_classifier("edge-unicode-path"))
        # Legal kebab without classifier prefix must still parse.
        non = next(c for c in criteria if c.slug == "fq-and-index-aliases")
        self.assertIsNotNone(non.slug)
        self.assertFalse(ac_identity.prefers_classifier(non.slug))
        text = SPEC.read_text(encoding="utf-8")
        self.assertIn("classifier-first", text)
        self.assertIn("not a closed enum", text)
        self.assertIn("happy-…", text)
        self.assertIn("sad-…", text)
        self.assertIn("edge-…", text)

    def test_happy_fq_and_acn(self):
        """SPEC.v26.M1.AC-happy-fq-and-acn / SPEC.v26.M1.AC3"""
        criteria = ac_identity.parse_criteria_block(SAMPLE_BODY)
        first = criteria[0]
        self.assertEqual(
            ac_identity.fq_ac(26, "M1", index=first.index),
            "v26.M1.AC1",
        )
        self.assertEqual(
            ac_identity.fq_ac(26, "M1", slug=first.slug),
            "v26.M1.AC-happy-empty-list",
        )
        self.assertEqual(
            ac_identity.fq_ac(26, "M1", index=1, spec_prefix=True),
            "SPEC.v26.M1.AC1",
        )
        text = SPEC.read_text(encoding="utf-8")
        self.assertIn("AC1", text)
        self.assertIn("first-class", text)

    def test_happy_reviewability_ge_one(self):
        """SPEC.v26.M1.AC-happy-reviewability-ge-one / SPEC.v26.M1.AC4"""
        phrases = ac_identity.contract_phrases()
        self.assertIn("at least one", phrases["ge_one_test"])
        self.assertIn("1:1", phrases["not_one_to_one"])
        text = SPEC.read_text(encoding="utf-8")
        self.assertIn("at least one", text)
        self.assertIn("not a forced 1:1", text)
        self.assertIn(phrases["ge_one_test"], ac_identity.__doc__)

    def test_happy_unit_or_fixture_covers_sample_body(self):
        """SPEC.v26.M1.AC-happy-unit-or-fixture / SPEC.v26.M1.AC5"""
        # This test class is the fixture: sample body + contract module + SPEC text.
        criteria = ac_identity.parse_criteria_block(SAMPLE_BODY)
        self.assertTrue(ac_identity.slug_unique(criteria))
        self.assertEqual([c.acn for c in criteria], ["AC1", "AC2", "AC3", "AC4"])
        self.assertTrue(any(not ac_identity.prefers_classifier(c.slug) for c in criteria))


class ComplexSlugGrammarM1a(unittest.TestCase):
    def test_happy_ac_slug_complex(self):
        """SPEC.v26.M1a.AC-happy-ac-slug-complex / SPEC.v26.M1a.AC1"""
        for slug in ac_identity.SLUG_ACCEPT:
            with self.subTest(slug=slug):
                self.assertTrue(ac_identity.slug_ok(slug), slug)
        for slug in ac_identity.SLUG_REJECT:
            with self.subTest(slug=slug):
                self.assertFalse(ac_identity.slug_ok(slug), repr(slug))
        # 3–5 is preference only — long slug still ok.
        self.assertTrue(ac_identity.slug_ok("ab-c-d-e-f-g"))

    def test_happy_milestone_id_complex(self):
        """SPEC.v26.M1a.AC-happy-milestone-id-complex / SPEC.v26.M1a.AC2"""
        for mid in ac_identity.MILESTONE_ID_ACCEPT:
            with self.subTest(mid=mid):
                self.assertTrue(ac_identity.milestone_id_ok(mid), mid)
        for mid in ac_identity.MILESTONE_ID_REJECT:
            with self.subTest(mid=mid):
                self.assertFalse(ac_identity.milestone_id_ok(mid), mid)

    def test_happy_grammar_in_skills(self):
        """SPEC.v26.M1a.AC-happy-grammar-in-skills / SPEC.v26.M1a.AC3"""
        text = REFINE.read_text(encoding="utf-8")
        self.assertIn("M7-v24", text)
        self.assertIn("classifier-first", text)
        self.assertIn("ACn", text)
        self.assertIn("scripts/ac_identity.py", text)
        self.assertIn("[a-z0-9]+(-[a-z0-9]+)*", text)

    def test_happy_deterministic_fixtures_py_and_scala(self):
        """SPEC.v26.M1a.AC-happy-deterministic-fixtures / SPEC.v26.M1a.AC4"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for mid in ("M7-v1", "M7-v24", "M2-implement-1b", "M1a"):
                path = root / f"SPEC.{mid}.md"
                path.write_text(
                    "\n".join(
                        [
                            f"## {mid}: Title (Status: PENDING)",
                            "",
                            "**Acceptance Criteria:**",
                            "",
                            "- [ ] happy-empty-list: ok",
                            "",
                        ]
                    ),
                    encoding="utf-8",
                )
                for checker in (CHECK, SCALA):
                    with self.subTest(mid=mid, checker=checker.name):
                        result = subprocess.run(
                            [str(checker), str(path)],
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)
            bad = root / "SPEC.bad.md"
            bad.write_text(
                "\n".join(
                    [
                        "## M2-: Title (Status: PENDING)",
                        "",
                        "**Acceptance Criteria:**",
                        "",
                        "- [ ] happy-empty-list: ok",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
            for checker in (CHECK, SCALA):
                with self.subTest(bad=True, checker=checker.name):
                    result = subprocess.run(
                        [str(checker), str(bad)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
