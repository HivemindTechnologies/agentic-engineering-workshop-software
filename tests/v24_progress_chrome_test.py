"""outer.v24.M3a–M3e — section / round progress chrome (assemble stamps + theme hooks)."""

from __future__ import annotations

import json
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
BUILD_DECK = ROOT / "presentation" / ".bin" / "build-deck"
THEME_JS = ROOT / "presentation" / "theme" / "hivemind.js"
THEME_CSS = ROOT / "presentation" / "theme" / "hivemind.css"
PART2 = ROOT / "presentation" / "deck-software-part2.md"
BUILD_PART2 = ROOT / "presentation" / ".build" / "deck-software-part2.md"
SECTIONS_JSON = ROOT / "presentation" / ".build" / "deck-software-part2.sections.json"


def load_build_deck():
    return SimpleNamespace(**runpy.run_path(str(BUILD_DECK)))


class SectionProgressM3a(unittest.TestCase):
    """SPEC.v24.M3a — header progress from -- sections; title in footer."""

    @classmethod
    def setUpClass(cls):
        cls.bd = load_build_deck()

    def test_section_titles_from_blocks(self):
        """SPEC.v24.M3a.AC1 / AC-happy-runtime-header-region-shows-progress-derived"""
        listed = [
            (
                "Part 2",
                [
                    ("Non-Determinism to Determinism: zoom out", ["a1"]),
                    ("Local to Team", ["b1"]),
                    ("", ["c1"]),  # unnamed → fallback to part title
                ],
            )
        ]
        titles = self.bd.section_titles(listed)
        self.assertEqual(
            titles,
            [
                "Non-Determinism to Determinism",
                "Local to Team",
                "Part 2",
            ],
        )

    def test_stamp_writes_data_section_attrs(self):
        """SPEC.v24.M3a.AC3 / AC-sad-unit-fixture-test-asserts-js-css"""
        stamped = self.bd.stamp_section(
            "## Hello\n\nBody.\n",
            index=0,
            title="Alpha",
            count=2,
            next_title="Beta",
        )
        self.assertIn('data-section-index="0"', stamped)
        self.assertIn('data-section-title="Alpha"', stamped)
        self.assertIn('data-section-count="2"', stamped)
        self.assertIn('data-section-next="Beta"', stamped)

    def test_stamp_merges_existing_slide_comment(self):
        """SPEC.v24.M3a.AC3 / AC-sad-unit-fixture-test-asserts-js-css"""
        src = '<!-- .slide: class="block-slide" -->\n\n## Divider\n'
        out = self.bd.stamp_section(src, index=1, title="Beta", count=2, next_title="")
        self.assertIn('class="block-slide"', out)
        self.assertIn('data-section-index="1"', out)
        self.assertEqual(out.count("<!-- .slide:"), 1)

    def test_theme_hooks_and_footer_title(self):
        """SPEC.v24.M3a.AC2 / AC-happy-static-labels-currently-occupy-top-right
        SPEC.v24.M3a.AC3 / AC-sad-unit-fixture-test-asserts-js-css"""
        js = THEME_JS.read_text(encoding="utf-8")
        css = THEME_CSS.read_text(encoding="utf-8")
        self.assertIn("deck-progress", js)
        self.assertIn("deck-progress", css)
        self.assertIn("presentation-title", js)
        # Title is footer-side (bottom), not top-right competing with header.
        self.assertIn("bottom:", css[css.find(".presentation-title") : css.find(".presentation-title") + 400])
        self.assertNotIn(
            "top: 1rem;",
            css[css.find(".reveal .presentation-title") : css.find(".reveal .presentation-title") + 350],
        )


class NextLabelM3b(unittest.TestCase):
    """SPEC.v24.M3b — Next: label and last-section copy."""

    @classmethod
    def setUpClass(cls):
        cls.bd = load_build_deck()

    def test_pinned_last_section_next(self):
        """SPEC.v24.M3b.AC2 / AC-sad-last-section-pinned-string-next-close"""
        self.assertEqual(self.bd.LAST_SECTION_NEXT, "close")
        js = THEME_JS.read_text(encoding="utf-8")
        self.assertIn("close", js)
        self.assertIn("Next:", js)

    def test_stamp_omits_next_on_last_section(self):
        """SPEC.v24.M3b.AC1 / AC-happy-header-shows-next-next-section-title"""
        last = self.bd.stamp_section(
            "## End\n", index=1, title="Omega", count=2, next_title=""
        )
        self.assertIn('data-section-index="1"', last)
        self.assertNotIn("data-section-next=", last)


class FullWidthBarM3c(unittest.TestCase):
    """SPEC.v24.M3c — full-width bar, dots, numbering, next at end."""

    @classmethod
    def setUpClass(cls):
        cls.bd = load_build_deck()

    def test_css_layout_classes(self):
        """SPEC.v24.M3c.AC1 / AC-happy-header-layout-matches-description-above-left
        SPEC.v24.M3c.AC3 / AC-sad-test-headless-fixture-asserts-class-names"""
        css = THEME_CSS.read_text(encoding="utf-8")
        js = THEME_JS.read_text(encoding="utf-8")
        for name in (
            "deck-progress-index",
            "deck-progress-bar",
            "deck-progress-elapsed",
            "deck-progress-track",
            "deck-progress-dot",
            "deck-progress-next",
        ):
            self.assertIn(name, css, msg=name)
            self.assertIn(name, js, msg=name)
        self.assertIn("is-elapsed", js)
        self.assertIn("is-remain", js)

    def test_assemble_part2_sidecar_and_stamps(self):
        """SPEC.v24.M3c.AC2 / AC-happy-dot-count-equals-section-count-active
        SPEC.v24.M3a.AC3 / AC-sad-unit-fixture-test-asserts-js-css"""
        listed = self.bd.read_list(PART2)
        titles = self.bd.section_titles(listed)
        self.assertGreaterEqual(len(titles), 2)
        # Assemble into real .build/ (same path present uses).
        rc = self.bd.assemble(PART2)
        self.assertEqual(rc, 0)
        self.assertTrue(SECTIONS_JSON.is_file())
        data = json.loads(SECTIONS_JSON.read_text(encoding="utf-8"))
        self.assertEqual([s["title"] for s in data["sections"]], titles)
        self.assertEqual(data["last_next"], "close")
        built = BUILD_PART2.read_text(encoding="utf-8")
        self.assertIn(f'data-section-count="{len(titles)}"', built)
        self.assertIn('data-section-index="0"', built)
        self.assertIn(f'data-section-title="{titles[0]}"', built)
        self.assertIn("rounds", data)
        # Dot count prefers data-round-count (M3e); sectionCount remains a fallback.
        js = THEME_JS.read_text(encoding="utf-8")
        self.assertIn("roundCount", js)
        self.assertIn("sectionCount", js)


class RoundProgressM3e(unittest.TestCase):
    """SPEC.v24.M3e — per-slide progress within a break-bounded round."""

    @classmethod
    def setUpClass(cls):
        cls.bd = load_build_deck()

    def test_stamp_increments_round_slide_per_fragment(self):
        """SPEC.v24.M3e.AC1 / AC-happy-progress-index-and-fill-advance-every
        SPEC.v24.M3e.AC3 / AC-sad-unit-fixture-test-asserts-data-round"""
        body = "## One\n\nA\n\n---\n\n## Two\n\nB\n"
        out = self.bd.stamp_section(
            body,
            index=0,
            title="Alpha",
            count=1,
            next_title="",
            round_index=0,
            round_slide_start=0,
            round_count=2,
        )
        self.assertIn('data-round-index="0"', out)
        self.assertIn('data-round-slide="0"', out)
        self.assertIn('data-round-slide="1"', out)
        self.assertIn('data-round-count="2"', out)
        self.assertEqual(self.bd.count_slide_fragments(body), 2)

    def test_assemble_resets_round_after_break(self):
        """SPEC.v24.M3e.AC2 / AC-happy-after-break-round-resets-index
        SPEC.v24.M3e.AC3 / AC-sad-unit-fixture-test-asserts-data-round"""
        rc = self.bd.assemble(PART2)
        self.assertEqual(rc, 0)
        data = json.loads(SECTIONS_JSON.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["rounds"]), 2)
        built = BUILD_PART2.read_text(encoding="utf-8")
        # First round starts at slide 0; later slides in that round advance.
        self.assertRegex(built, r'data-round-index="0"[^>]*data-round-slide="0"')
        self.assertRegex(built, r'data-round-index="0"[^>]*data-round-slide="1"')
        # After the first break, the next round restarts at slide 0.
        self.assertRegex(built, r'data-round-index="1"[^>]*data-round-slide="0"')

    def test_js_reads_round_slide_attrs(self):
        """SPEC.v24.M3e.AC1 / AC-happy-progress-index-and-fill-advance-every"""
        js = THEME_JS.read_text(encoding="utf-8")
        self.assertIn("roundSlide", js)
        self.assertIn("roundCount", js)
        self.assertIn("roundIndex", js)

    def test_static_dashed_track_under_elapsed(self):
        """SPEC.v24.M3e — full-width dashed track; solid elapsed covers it."""
        css = THEME_CSS.read_text(encoding="utf-8")
        js = THEME_JS.read_text(encoding="utf-8")
        track = css[css.find(".deck-progress-track") : css.find(".deck-progress-track") + 350]
        elapsed = css[css.find(".deck-progress-elapsed") : css.find(".deck-progress-elapsed") + 350]
        self.assertIn("border-top: 1px dashed", track)
        self.assertIn("left: 0", track)
        self.assertIn("right: 0", track)
        self.assertIn("1.5px", elapsed)
        self.assertIn("deck-progress-track", js)
        self.assertNotIn("deck-progress-remain", js)
        self.assertNotIn("scaleX(-1)", css)


if __name__ == "__main__":
    unittest.main()
