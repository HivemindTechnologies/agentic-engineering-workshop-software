"""outer.v24.M1a — template registry and @steckbrief directive expansion."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTIVES_PATH = ROOT / "presentation" / ".bin" / "directives.py"
BRIDGE_README = ROOT / "presentation" / "bridge" / "README.md"
BUILD_DECK = ROOT / "presentation" / ".bin" / "build-deck"


def load_directives():
    spec = importlib.util.spec_from_file_location("deck_directives", DIRECTIVES_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class TemplateRegistryM1a(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load_directives()

    def test_steckbrief_is_in_registry(self):
        names = self.d.list_templates()
        self.assertIn("steckbrief", names)

    def test_docs_pin_call_form(self):
        text = BRIDGE_README.read_text(encoding="utf-8")
        self.assertIn("<!-- @steckbrief(lesson=", text)
        self.assertIn("outer.v24.M1a", text)
        self.assertIn("build-deck", BUILD_DECK.read_text(encoding="utf-8"))
        self.assertIn("deck_directives", BUILD_DECK.read_text(encoding="utf-8"))

    def test_expand_steckbrief_call_contains_lesson_and_markers(self):
        src = "<!-- @steckbrief(lesson=refine-1) -->\n"
        out = self.d.expand_text(src)
        self.assertIn("<!-- backing-lesson: refine-1 -->", out)
        self.assertIn("<!-- steckbrief:generated -->", out)
        self.assertIn("<!-- journey: refine-1 -->", out)
        self.assertIn("🏝️", out)

    def test_unknown_template_fails_closed(self):
        with self.assertRaises(self.d.DirectiveError) as ctx:
            self.d.expand_text("<!-- @no-such-template(foo=bar) -->")
        self.assertIn("unknown template", str(ctx.exception))

    def test_steckbrief_requires_lesson(self):
        with self.assertRaises(self.d.DirectiveError) as ctx:
            self.d.expand_text("<!-- @steckbrief() -->")
        self.assertIn("lesson=", str(ctx.exception))

    def test_expand_in_temp_lesson_via_build_deck_path(self):
        """Directive in a lesson-shaped string expands without Claude."""
        with tempfile.TemporaryDirectory() as tmp:
            journey = Path(tmp) / "JOURNEY.md"
            journey.write_text(
                textwrap.dedent(
                    """\
                    # demo-1: Demo Title

                    Short intro for the fixture.

                    *PROMPT TO TEST*
                    ```
                    hello world
                    ```

                    *EXPECTED OBSERVATIONS*
                    - one
                    """
                ),
                encoding="utf-8",
            )
            out = self.d.expand_text(
                "<!-- @steckbrief(lesson=demo-1, name=Demo, exercise=lesson-demo1) -->\n",
                journey_path=journey,
            )
            self.assertIn("<!-- backing-lesson: demo-1 -->", out)
            self.assertIn("Demo 1", out)
            self.assertIn("hello world", out)


class FreeHeadingM1b(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import runpy
        from types import SimpleNamespace

        cls.d = load_directives()
        ns = runpy.run_path(str(BUILD_DECK))
        cls.bd = SimpleNamespace(**ns)

    def test_meta_kind_listen(self):
        meta = self.d.parse_slide_meta("<!-- slide: kind=listen -->\n# Hello\n")
        self.assertEqual(meta.get("kind"), "listen")
        self.assertEqual(self.d.icon_from_kind("listen"), "💡")

    def test_free_heading_with_meta_lints(self):
        text = "# Custom Title Here\n\n<!-- slide: kind=listen -->\n\nBody.\n"
        icon, name = self.bd.validate_lesson_source("custom1", text)
        self.assertEqual(icon, "💡")
        self.assertEqual(name, "Custom Title Here")

    def test_free_heading_without_meta_fails(self):
        text = "# Custom Title Here\n\nBody.\n"
        with self.assertRaises(self.bd.SpecError):
            self.bd.validate_lesson_source("custom1", text)

    def test_emoji_heading_still_works_without_meta(self):
        text = "# 💡 Harness 1\n\nBody.\n"
        icon, name = self.bd.validate_lesson_source("harness1", text)
        self.assertEqual(icon, "💡")
        self.assertEqual(name, "Harness")


class IncludeDirectiveM1c(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load_directives()

    def test_expand_path_include(self):
        out = self.d.expand_text(
            "<!-- @include(path=snippets/v24-compose-marker.md) -->\n"
        )
        self.assertIn("v24-include:ok", out)

    def test_missing_include_fails(self):
        with self.assertRaises(self.d.DirectiveError) as ctx:
            self.d.expand_text("<!-- @include(path=snippets/no-such.md) -->")
        self.assertIn("missing file", str(ctx.exception))

    def test_cycle_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Point PRES at a temp tree by writing under real presentation/tmp — use
            # two files under presentation/snippets that include each other would
            # pollute. Instead unit-test expand_include stack via mutual temps
            # copied into presentation/ — skip if we cannot write.
            a = ROOT / "presentation" / "snippets" / "_cycle_a.md"
            b = ROOT / "presentation" / "snippets" / "_cycle_b.md"
            try:
                a.write_text("<!-- @include(path=snippets/_cycle_b.md) -->\n", encoding="utf-8")
                b.write_text("<!-- @include(path=snippets/_cycle_a.md) -->\n", encoding="utf-8")
                with self.assertRaises(self.d.DirectiveError) as ctx:
                    self.d.expand_text("<!-- @include(path=snippets/_cycle_a.md) -->")
                self.assertIn("cycle", str(ctx.exception).lower())
            finally:
                a.unlink(missing_ok=True)
                b.unlink(missing_ok=True)

    def test_part2_spine_uses_real_include(self):
        spine = (ROOT / "presentation" / "deck-software-part2.md").read_text(encoding="utf-8")
        self.assertIn("@include(path=snippets/v24-compose-marker.md)", spine)


if __name__ == "__main__":
    unittest.main()
