"""v19 — software track, Part 2 deck (docs/specs/SPEC.v19-software-part2-deck.md).

SPEC.v19.M10.AC1–AC8 / v19.M10.AC-happy-spine-lists-break-after-mcp1-architecture /
v19.M10.AC-happy-architecture-lessons-appear-commented-spine /
v19.M10.AC-happy-spec2-merged-whole-into-spec-driven2 /
v19.M10.AC-happy-lesson-qualitygates3-leaves-spine-prepare /
v19.M10.AC-happy-review2-states-criterion-v5-m1-ac3 /
v19.M10.AC-happy-timetable-four-stops-name-what-each /
v19.M10.AC-happy-closing-agenda-lists-part-pairs-new /
v19.M10.AC-happy-slots-list-holds-budgets-q32-active
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRESENTATION = ROOT / "presentation"
PART1 = PRESENTATION / "deck-software-part1.md"
PART2 = PRESENTATION / "deck-software-part2.md"
RECAP = PRESENTATION / "lessons" / "recap2.md"
BUILD_DECK = PRESENTATION / ".bin" / "build-deck"
HTTPS_URL = "https://github.com/HivemindTechnologies/agentic-engineering-workshop-software"


def frontmatter(path: Path) -> str:
    return path.read_text(encoding="utf-8").split("\n---\n", 1)[0]


def slide_body_startswith(chunk: str, start: str) -> bool:
    """True if the slide body starts with `start`, ignoring leading HTML comments."""
    text = chunk.lstrip()
    while text.startswith("<!--"):
        end = text.find("-->")
        if end < 0:
            break
        text = text[end + 3 :].lstrip()
    return text.startswith(start)


def slide(text: str, heading: str) -> str:
    """The `---`/`----` slide that starts with `heading`."""
    for chunk in re.split(r"\n\n-{3,4}\n\n", text):
        if slide_body_startswith(chunk, heading):
            return chunk
    raise AssertionError(f"no slide {heading!r}")


def sub_slides(text: str) -> list[str]:
    """recap2's vertical sub-slides, without the lesson's own title slide."""
    return re.split(r"\n\n----\n\n", text)[1:]


def bullets(chunk: str) -> list[str]:
    return re.findall(r"(?m)^(?:- |\d+\. ).*$", chunk)


class SpineSkeletonM1(unittest.TestCase):
    def setUp(self):
        self.text = PART2.read_text(encoding="utf-8")

    def test_frontmatter_title_and_one_part(self):
        # The title line differs per part; separators and the rest are shared.
        strip_title = lambda fm: re.sub(r"(?m)^title:.*$", "", fm)
        self.assertEqual(strip_title(frontmatter(PART2)), strip_title(frontmatter(PART1)))
        # Like Part 1's, the subtitle names the part's topics.
        self.assertRegex(self.text, r'<span class="subtitle">Software Track, Part 2: [^<]+</span>')
        lessons = re.search(r"<!-- lessons\b.*?-->", self.text, re.DOTALL).group(0)
        self.assertEqual(re.findall(r"(?m)^==\s*(.+?)\s*$", lessons), ["Part 2"])

    def test_before_we_start_clones_over_https(self):
        before = slide(self.text, "## Before we start")
        self.assertIn(f"git clone {HTTPS_URL}", before)
        self.assertNotIn("git@github.com", before)
        order = ["git clone", "git pull", "nix develop"]
        positions = [before.index(step) for step in order]
        self.assertEqual(positions, sorted(positions))


class RecapM1(unittest.TestCase):
    def setUp(self):
        self.text = RECAP.read_text(encoding="utf-8")
        self.subs = sub_slides(self.text)

    def test_theory_lesson_with_at_most_three_sub_slides(self):
        self.assertTrue(self.text.startswith("# 💡 Recap 2\n"))
        self.assertNotIn("🛠️", self.text)
        # Three recap slides, then the drawing that names what is still hard.
        *recaps, last = self.subs
        self.assertLessEqual(len(recaps), 3)
        for sub in recaps:
            self.assertLessEqual(len(bullets(sub)), 4, sub)
        self.assertIn("## Still hard: communication", last)
        self.assertIn("comm-is-hard.svg", last)

    def test_spec_driven2_opens_with_why(self):
        # The motivation comes before the tools: why, when, then how.
        sd = lesson_text("spec-driven2")
        heads = re.findall(r"(?m)^## (.+)$", sd)
        self.assertEqual(heads[0], "Why a spec")
        self.assertLess(heads.index("When to write a spec"), heads.index("Three spec tools"))
        why = slide(sd, "## Why a spec")
        for term in ("guesses", "PO", "minutes", "(variance)", "(spec cost)"):
            self.assertIn(term, why)

    def test_harness_and_sandbox(self):
        harness = slide(self.text, "## Harness and sandbox")
        for term in ("Harness", "`nono`", "`nono.json`"):
            self.assertIn(term, harness)

    def test_refine_and_implement_with_structure_ladder(self):
        loop = slide(self.text, "## Refine and implement")
        rungs = ["prompt", "`/refine`", "milestones", "`WOW.md`", "`CLAUDE.md`"]
        positions = [loop.index(rung) for rung in rungs]
        self.assertEqual(positions, sorted(positions), "ladder out of order")
        self.assertIn("`/implement`", loop)
        self.assertRegex(loop, r"`IMPLEMENTING` → `IMPLEMENTED` → `✅ DONE`")

    def test_gate_ladder(self):
        gates = slide(self.text, "## The gate ladder")
        for term in ("pre-commit", "`scalafmt`", "`just spec-check`", "CPD"):
            self.assertIn(term, gates)


PART1_COMMIT = "8889ae9"
SPEC = ROOT / "docs" / "specs" / "SPEC.v19-software-part2-deck.md"
LESSONS = PRESENTATION / "lessons"
OWED = ["subagents1", "mcp1", "plugin1"]
SANDBOX2_PROPOSALS = ("## A Claude profile", "## Cursor")
PART2_LESSONS = ["recap2", "spec-driven2", "share2", "review2", "sandbox2",
                 "lifecycle2", "types2", "laws2"]
# Spine blocks: the journey names of CONCEPT.md, the same as in Part 1.
# Blocks and slots are independent (Q32): a break may fall inside a block.
BLOCKS = ["Non-Determinism to Determinism", "Local to Team", "Beyond Traditional Code"]
# The slots of the trainers' timeline (Q32), cut at the spine's `~~ Break` lines.
SLOTS = [["recap2", "spec-driven2", "review2", "subagents1", "mcp1"],
         ["plugin1", "share2", "sandbox2", "lifecycle2"],
         ["lesson-qualitygates4"],
         ["types2", "laws2"]]
LOGOS = {"Logo B.svg", "Logotype.svg", "superpowers-logo.svg"}


def lesson_list(spine: Path, active_only: bool = True) -> list[str]:
    block = re.search(r"<!-- lessons\b.*?-->", spine.read_text(encoding="utf-8"), re.DOTALL).group(0)
    lines = [line.strip() for line in block.splitlines()[1:-1]]
    if not active_only:
        lines = [line.lstrip("# ").split()[0] for line in lines if line.lstrip("# ")]
    return [line for line in lines if re.fullmatch(r"(?:[a-z]+-)*[a-z]+\d+[a-z]?", line)]


def blocks(spine: Path) -> list[tuple[str, list[str]]]:
    block = re.search(r"<!-- lessons\b.*?-->", spine.read_text(encoding="utf-8"), re.DOTALL).group(0)
    out: list[tuple[str, list[str]]] = []
    for line in block.splitlines():
        if m := re.match(r"^--\s+(.+?)\s*$", line):
            out.append((m.group(1), []))
        elif out and re.fullmatch(r"(?:[a-z]+-)*[a-z]+\d+[a-z]?", line.strip()):
            out[-1][1].append(line.strip())
    return out


def slots(spine: Path) -> list[list[str]]:
    """The active lesson ids, cut into slots at each `~~ Break` line."""
    block = re.search(r"<!-- lessons\b.*?-->", spine.read_text(encoding="utf-8"), re.DOTALL).group(0)
    out: list[list[str]] = [[]]
    for line in (l.strip() for l in block.splitlines()):
        if line == "~~ Break":
            out.append([])
        elif re.fullmatch(r"(?:[a-z]+-)*[a-z]+\d+[a-z]?", line):
            out[-1].append(line)
    return out


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def lesson_text(lesson_id: str) -> str:
    return (LESSONS / f"{lesson_id}.md").read_text(encoding="utf-8")


def images(text: str) -> set[str]:
    return set(re.findall(r'src="assets/images/([^"]+)"', text))


def budgets() -> list[list[tuple[str, int]]]:
    """Per slot, in order: [(lesson id, minutes)], from the spec's Slots list."""
    section = SPEC.read_text(encoding="utf-8").split("**Slots.**", 1)[1].split("\n\n", 2)[1]
    out = []
    for line in section.splitlines():
        m = re.match(r"^\d\. \*\*(.+?)\*\* \(.*?\): (.*)$", line)
        # `?` marks a lesson without a budget yet; it counts 0 against the cap.
        out.append([(i, 0 if n == "?" else int(n))
                    for i, n in re.findall(r"`([^`]+)` (\d+|\?)", m.group(2))])
    return out


class ReuseM2(unittest.TestCase):
    def test_part1_spine_frozen(self):
        # The delivered Part 1 lives at PART1_COMMIT. Its spine stays as
        # delivered; the shared lesson files improve for both parts.
        self.assertEqual(git("diff", PART1_COMMIT, "--", str(PART1)), "")
        self.assertNotIn("Take the sandbox home", lesson_text("plugin1"))

    def test_owed_lessons_once_each_in_part1_order(self):
        part1, part2 = lesson_list(PART1), lesson_list(PART2)
        for lesson in OWED:
            self.assertEqual(part2.count(lesson), 1, lesson)
        self.assertEqual([i for i in part1 if i in OWED], [i for i in part2 if i in OWED])

    def test_rushed_demos_are_the_first_hands_on(self):
        part2 = lesson_list(PART2)
        self.assertEqual(part2[0], "recap2")
        # Q32: only Quality Gates 4 replays; it stacks Quality Gates 3's material.
        journey = [i for i in part2 if i.startswith("lesson-")]
        self.assertEqual(journey, ["lesson-qualitygates4"])

    def test_no_lesson_file_under_two_ids(self):
        ids = set(lesson_list(PART1)) | set(lesson_list(PART2))
        files = {(LESSONS / f"{i}.md").resolve() for i in ids}
        self.assertEqual(len(files), len(ids))
        for i in ids:
            self.assertFalse((LESSONS / f"{i}.md").is_symlink(), i)


class StandardM3(unittest.TestCase):
    def test_no_todo_left_on_a_slide(self):
        for lesson in PART2_LESSONS:
            text = lesson_text(lesson)
            if lesson == "sandbox2":
                # The two proposal slides promised in Part 1 show their TODO on purpose (Q17).
                for heading in SANDBOX2_PROPOSALS:
                    text = text.replace(slide(text, heading), "")
            self.assertNotIn("TODO", text, lesson)

    def test_known_uncited_claims_and_foreign_domain_are_gone(self):
        self.assertNotIn("collapses past a few hundred lines", lesson_text("review2"))
        self.assertNotIn("rubber-stamped", lesson_text("review2"))
        for word in ("Split.evenly", "genMoney", "balance"):
            self.assertNotIn(word, lesson_text("laws2"))

    def test_numbers_on_slides_are_cited(self):
        for lesson in PART2_LESSONS:
            in_comment = False
            for line in lesson_text(lesson).splitlines():
                if "<!--" in line:
                    in_comment = True
                if in_comment:
                    if "-->" in line:
                        in_comment = False
                    continue
                prose = re.sub(r"`[^`]*`|\([^)]*\)|<[^>]*>|\b[a-z]+-?\d+[a-z]?\b|\b[A-Z][a-z]+ \d+[a-z]?\b|\bv\d+\.M\d+|^\d+\. ", "", line)
                if re.search(r"\d{2,}|\d+ ?%", prose) and "](" not in line and "credit" not in line:
                    self.fail(f"{lesson}: uncited number: {line}")

    def test_cross_references_name_spine_lessons(self):
        listed = set(lesson_list(PART2, active_only=False))
        names = {}
        for path in LESSONS.glob("*.md"):
            m = re.match(r"^# (?:💡|🏝️) (.+) (\d+[a-z]?)$", path.read_text(encoding="utf-8").splitlines()[0])
            if m:
                names[f"{m.group(1)} {m.group(2)}"] = path.stem
        for lesson in PART2_LESSONS:
            text = lesson_text(lesson)
            for name, lesson_id in names.items():
                if re.search(rf"\b{re.escape(name)}\b", text.split("\n", 1)[1]):
                    self.assertIn(lesson_id, listed, f"{lesson} names {name}")
            for dead in ("Commands 2", "Variance 1", "commit before Types 2"):
                self.assertNotIn(dead, text, lesson)

    def test_one_exercise_section_and_no_homework(self):
        for lesson in PART2_LESSONS:
            text = lesson_text(lesson)
            if lesson == "sandbox2":
                self.assertEqual(text.count("## 🛠️ Sandbox 2"), 1)
            else:
                self.assertNotIn("🛠️", text, lesson)
            self.assertNotRegex(text.lower(), r"homework", lesson)

    def test_plugin1_ends_with_a_team_exercise(self):
        # Local to Team's small exercise: package what worked on one laptop.
        plugin = lesson_text("plugin1")
        self.assertEqual(plugin.count("## 🛠️ Plugin 1"), 1)
        self.assertGreater(plugin.index("## 🛠️ Plugin 1"), plugin.index("## A plugin is a supply chain"))
        exercise = slide(plugin, "## 🛠️ Plugin 1")
        for step in ("plugin.json", "claude plugin validate", "--plugin-dir", "/my-plugin:refine"):
            self.assertIn(step, exercise)
        # The exercise's last question has a real answer in both skills.
        for skill in ("refine", "implement"):
            self.assertIn("scripts/spec-check", (ROOT / ".claude/skills" / skill / "SKILL.md").read_text(encoding="utf-8"))

    def test_terms(self):
        review = lesson_text("review2")
        self.assertIn("review burden", review)
        self.assertIn("quality gate", review.lower())
        for lesson in PART2_LESSONS:
            for variant in ("guard rail", "review load", "review effort", "review cost"):
                self.assertNotIn(variant, lesson_text(lesson).lower(), lesson)

    def test_slides_are_short(self):
        for lesson in PART2_LESSONS:
            for chunk in re.split(r"\n\n-{3,4}\n\n", lesson_text(lesson)):
                # A two-column slide holds up to four bullets per column.
                for column in chunk.split('<div class="column">'):
                    self.assertLessEqual(len(bullets(column)), 4, f"{lesson}: {chunk[:60]}")
                # A `text-slide` is dense on purpose (M8): its cited findings
                # need full sentences, so its lines may run long.
                if 'class="text-slide"' in chunk:
                    continue
                for bullet in bullets(chunk):
                    shown = re.sub(r"\]\([^)]*\)", "]", bullet)
                    self.assertLessEqual(len(shown), 100, f"{lesson}: {bullet}")
            # Strip HTML comments and markdown tables (tool comparisons use
            # "X, not Y" in cells without being slide antithesis).
            body = re.sub(r"<!--.*?-->", "", lesson_text(lesson), flags=re.DOTALL)
            body = re.sub(r"(?m)^\|.+\|$", "", body)
            self.assertNotRegex(body, r", not |\bnot just\b|\bbut rather\b", lesson)

    def test_images_new_to_part2(self):
        part1 = images(PART1.read_text(encoding="utf-8"))
        for lesson in lesson_list(PART1):
            part1 |= images(lesson_text(lesson))
        for lesson in PART2_LESSONS:
            reused = (images(lesson_text(lesson)) - LOGOS) & part1
            self.assertEqual(reused, set(), lesson)

    def test_image_plan(self):
        plan = {
            "recap2": {"comm-is-hard.svg"},
            "spec-driven2": {"monkeyuser-232-specs-vs-no-specs.png", "monkeyuser-just-a-button.png",
                             "monkeyuser-255-effort-shift.png"},
            "mcp1": {"xkcd-2044-sandboxing-cycle.png"},
            "types2": {"xkcd-1513-code-quality.png", "xkcd-1537-types.png"},
            "review2": {"monkeyuser-248-unit-tests.png", "monkeyuser-266-ai-assistant.png"},
            "sandbox2": {"turnoff-us-permission-issue.png", "xkcd-1200-authorization.png"},
            "lifecycle2": {"sdlc1.svg", "sdlc2.svg"},
        }
        for lesson, want in plan.items():
            self.assertLessEqual(want, images(lesson_text(lesson)), lesson)


class LocalToTeamM4(unittest.TestCase):
    def test_block_contents(self):
        slots = dict(blocks(PART2))
        self.assertEqual(slots["Local to Team"], ["mcp1", "plugin1", "share2", "sandbox2"])
        self.assertEqual(slots["Non-Determinism to Determinism"][-1], "subagents1")

    def test_share2_builds_on_plugin1(self):
        plugin, share = lesson_text("plugin1"), lesson_text("share2")
        for heading in re.findall(r"(?m)^## (.+)$", plugin):
            self.assertNotIn(f"## {heading}\n", share)
        self.assertIn("Plugin 1", share)

    def test_share2_says_where_a_skill_lives(self):
        share = lesson_text("share2")
        for term in ("over MCP", "Per repository", "versioned plugin", "Owner", "just simulate", "judge"):
            self.assertIn(term, share)

    def test_share2_compares_mcp_with_a_marketplace(self):
        # Room question: serve a skill centrally over MCP to every repository (Q18).
        central = slide(lesson_text("share2"), "## A skill served over MCP?")
        for term in ("MCP server", "Plugin marketplace", "`autoUpdate`", "code.claude.com"):
            self.assertIn(term, central)

    def test_share2_says_why_sharing_is_hard(self):
        # CONCEPT.md: shared agent tooling is a library with a prose interface.
        why = slide(lesson_text("share2"), "## Why sharing a skill is hard")
        for term in ("prose", "no compiler", "every user", "one team runs a new version first"):
            self.assertIn(term, why)

    def test_share2_keeps_the_skills_promise(self):
        guides = slide(lesson_text("share2"), "## Testing a skill")
        self.assertIn("with and without the skill", guides)
        self.assertIn("trigger", guides)

    def test_share2_says_what_to_commit(self):
        repo = slide(lesson_text("share2"), "## What to commit")
        for term in ("`AGENTS.md`", "skills", "specs", "research", "personal global rules",
                     "credentials", "`docs/PROMPTS.md`", "`log-prompt.sh`"):
            self.assertIn(term, repo)

    def test_spec_driven2_keeps_specs_and_rules_true(self):
        # spec2 merged into spec-driven2 (Q32).
        self.assertFalse((LESSONS / "spec2.md").exists())
        meta = lesson_text("spec-driven2")
        for term in ("`WOW.md`", "specs", "`DESIGN.md`", "LGTM", "milestone", "regenerate"):
            self.assertIn(term, meta)
        self.assertIn("small diff to `DESIGN.md`", meta)


class BeyondCodeM5(unittest.TestCase):
    def test_slot_lessons(self):
        slots = dict(blocks(PART2))
        self.assertEqual(slots[BLOCKS[2]], ["lifecycle2", "lesson-qualitygates4", "types2", "laws2"])
        every = lesson_list(PART2, active_only=False)
        for left_out in ("gates2", "commands2", "verify2", "observe2", "drill2", "recipe2",
                         "product2", "meta2", "spec2", "lesson-qualitygates3"):
            self.assertNotIn(left_out, every)

    def test_types2_names_the_running_example(self):
        self.assertIn("`todo list --overdue`", slide(lesson_text("types2"), "## One rule, three wrong cases"))

    def test_review2(self):
        review = lesson_text("review2")
        self.assertIn("acceptance criteri", review)
        gate = slide(review, "## Proposal: every criterion has a test")
        self.assertIn("fails the build", gate)
        for term in ("v5.M1.AC3", "`JIRA-123`", "grep"):
            self.assertIn(term, gate)
        tiers = slide(review, "## Code a human still reads")
        for tier in ("Security", "Data migrations", "Public API", "quality gates"):
            self.assertIn(tier, tiers)
        once = slide(review, "## One review, on the spec").lower()
        for term in ("review burden", "spec", "milestone", "implementation details", "claims", "loop twice"):
            self.assertIn(term, once)

    def test_spec_driven2_covers_product2(self):
        # product2 merged into spec-driven2; the living-design proposal carries the PO thread.
        product = lesson_text("spec-driven2")
        for term in ("PO", "`DESIGN.md`", "Proposal", "acceptance criteria"):
            self.assertIn(term, product)


class HardeningM6(unittest.TestCase):
    def test_sandbox2(self):
        sandbox = lesson_text("sandbox2")
        self.assertIn("Plugin 1", sandbox)
        attacks = slide(sandbox, "## Attacks got cheap")
        self.assertEqual(len(re.findall(r"\]\(https://", attacks)), 3)
        # Plugin 1 shows s1ngularity and Clawsights right before; not repeated here.
        for shown in ("s1ngularity", "Clawsights"):
            self.assertNotIn(shown, attacks)
        yourself = slide(sandbox, "## Box yourself too")
        self.assertIn("`just sandbox`", yourself)
        # The worm that needed no agent: why you box yourself, not only the agent.
        self.assertIn("Shai-Hulud", yourself)
        for heading, command in (("## Box any command", "nono run --allow"),
                                 ("## Ask why it was denied", "nono why"),
                                 ("## Compare, undo, audit", "nono rollback")):
            self.assertIn(command, slide(sandbox, heading))
        # The two proposal slides show, with a TODO for what is still to write (Q17).
        for heading in SANDBOX2_PROPOSALS:
            self.assertIn("TODO", slide(sandbox, heading))
        cursor = slide(sandbox, "## Cursor")
        for option in ("Shared instance", "Isolated per project"):
            self.assertIn(option, cursor)
        exercise = slide(sandbox, "## 🛠️ Sandbox 2")
        for command in ("nono run", "nono why", "--rollback", "nono profile diff"):
            self.assertIn(command, exercise)
        # Outcomes row 4: each never-do rule cites the nono.json line enforcing it.
        never = slide(sandbox, "## Three things an agent must never do")
        self.assertEqual(len(bullets(never)), 3)
        for line in bullets(never):
            self.assertIn("`", line)
        # The payoff closes the never-do slide: inside the profile, approvals can go.
        self.assertIn("bypassPermissions", never)
        # The rules and the payoff close the theory, right before the exercise.
        order = ["## Compare, undo, audit", "## Three things an agent must never do",
                 "## 🛠️ Sandbox 2"]
        positions = [sandbox.index(h) for h in order]
        self.assertEqual(positions, sorted(positions))

    def test_three_blocks_in_order(self):
        self.assertEqual([title for title, _ in blocks(PART2)], BLOCKS)

    def test_active_lines_match_the_budget(self):
        plan, spine = budgets(), slots(PART2)
        self.assertEqual(spine, SLOTS)
        self.assertEqual([[i for i, _ in slot] for slot in plan], SLOTS)
        # Slots 1 to 3 keep 5 min for the check-in; slot 4 is 20 min of
        # content and 30 min of questions (Q32).
        for n, (slot, cap) in enumerate(zip(plan, (45, 45, 45, 20)), 1):
            self.assertLessEqual(sum(m for _, m in slot), cap, f"slot {n}")
        self.assertNotRegex(PART2.read_text(encoding="utf-8"), r"(?m)^[a-z0-9-]+\s+\d")

    def test_closing_slides(self):
        text = PART2.read_text(encoding="utf-8")
        tail = text[text.index("== Part 2"):]
        # The trainers go through the uncovered topics live, so no slide lists them.
        self.assertNotIn("## Not covered today", tail)
        self.assertGreater(tail.index("## Questions?"), tail.index("-->"))

    def test_lifecycle2_opens_beyond_traditional_code(self):
        self.assertEqual(dict(blocks(PART2))[BLOCKS[2]][0], "lifecycle2")
        lifecycle = lesson_text("lifecycle2")
        # The lesson is one topic, the lifecycle; sandbox topics live in sandbox2.
        for topic in ("never do", "bypassPermissions", "nono", "GitOps"):
            self.assertNotIn(topic, lifecycle)


def prepared_worktree(lesson: str) -> Path:
    """Build the participant's worktree for `lesson` in a temp dir.

    Material folders hold one lesson's delta only; the worktree is all deltas
    up to `lesson` stacked, so a claim about "the worktree" needs the stack.
    """
    tmp = Path(tempfile.mkdtemp())
    env = os.environ | {
        # just writes recipe scripts under XDG_RUNTIME_DIR; a private one keeps
        # the test runnable where /run/user is not writable (agent sandbox).
        "XDG_RUNTIME_DIR": str(tmp),
        # prepare commits once per lesson, which can start a detached
        # `git gc --auto`; it would still write objects while the test
        # deletes the worktree.
        "GIT_CONFIG_COUNT": "2",
        "GIT_CONFIG_KEY_0": "gc.auto",
        "GIT_CONFIG_VALUE_0": "0",
        "GIT_CONFIG_KEY_1": "maintenance.auto",
        "GIT_CONFIG_VALUE_1": "false",
        "PREPARE_WORK": str(tmp / "develop"),
        "PREPARE_RECORD": str(tmp / "prepared-lesson"),
        "GIT_AUTHOR_NAME": "Prepare",
        "GIT_AUTHOR_EMAIL": "prepare@example.com",
        "GIT_COMMITTER_NAME": "Prepare",
        "GIT_COMMITTER_EMAIL": "prepare@example.com",
    }
    result = subprocess.run(["just", "prepare", lesson], cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(f"just prepare {lesson} failed:\n{result.stdout}{result.stderr}")
    return tmp / "develop"


class ReviewFixesM7(unittest.TestCase):
    def test_blocks_carry_the_concept_journey_names(self):
        comment = re.search(r"<!-- lessons\b.*?-->", PART2.read_text(encoding="utf-8"), re.DOTALL).group(0)
        self.assertIn("CONCEPT.md", comment)
        self.assertIn("Beyond Traditional Code", slide(lesson_text("lifecycle2"), "## The lifecycle, named"))

    def test_sandbox2_names_gitops(self):
        # Operations without production credentials: the agent writes files, a reconciler applies them (Q19).
        # It follows the never-do rules, so `deny_credentials` leads to it.
        gitops = slide(lesson_text("sandbox2"), "## Beyond the laptop: GitOps")
        for term in ("deny_credentials", "gets none", "Files are the interface", "reconciler", "only reads"):
            self.assertIn(term, gitops)

    def test_review2_breaks_up_code_quality(self):
        # The trainers' thread on code quality and reviewable diffs (Q20).
        review = lesson_text("review2")
        for heading, terms in (("## Put the process in the repo", ("Direct prompt", "Process in the repo", "proposal")),
                               ("## Diffs by project stage", ("Early stage", "Maintenance", "PR 1", "Kent Beck")),
                               ("## The amount stays", ("Big feature, big diff", "one final review"))):
            for term in terms:
                self.assertIn(term, slide(review, heading), heading)

    def test_spec_driven2_states_a_living_design_proposal(self):
        # Interview slide is the MonkeyUser comic; the proposal lives on "One living design".
        living = slide(lesson_text("spec-driven2"), "## Proposal: one living design")
        self.assertIn("Proposal", living)
        self.assertIn("`DESIGN.md`", living)
        self.assertIn("`WOW.md`", living)
        self.assertNotIn("Open question", lesson_text("spec-driven2"))

    def test_overdue_runs_through_the_block(self):
        for lesson in ("types2", "laws2", "review2"):
            self.assertIn("overdue", lesson_text(lesson), lesson)
        self.assertIn("today: LocalDate", lesson_text("types2"))
        self.assertIn("overdue(open, today)", lesson_text("laws2"))

    def test_types_laws_review_are_theory(self):
        # Slot 3 ran no live build (Q31): each wrong case of the running
        # example is pinned by the lesson that names it.
        self.assertNotIn("feature2", lesson_list(PART2, active_only=False))
        self.assertNotIn("## Build the gate live", lesson_text("review2"))
        cases = slide(lesson_text("types2"), "## One rule, three wrong cases")
        for pin in ("a type (Types 2)", "a law (Laws 2)", "a test per criterion (Review 2"):
            self.assertIn(pin, cases)
        self.assertIn("second wrong case", slide(lesson_text("laws2"), "## Four laws of overdue"))
        # Review 2 runs in slot 1, before Types 2, so it states the criterion
        # alone and Types 2 points back to it (Q32).
        criterion = slide(lesson_text("review2"), "## Proposal: every criterion has a test")
        self.assertIn("without a due date", criterion)
        self.assertNotIn("Types 2", criterion.split("-->", 1)[1])

    def test_before_we_start_separates_clone_and_update(self):
        before = slide(PART2.read_text(encoding="utf-8"), "## Before we start")
        positions = [before.index(s) for s in ("New here", "git clone", "Back from Part 1", "git pull")]
        self.assertEqual(positions, sorted(positions))

    def test_laws2_claims_match_the_worktree(self):
        laws = lesson_text("laws2")
        self.assertNotIn("TodosPropertySuite", laws)
        self.assertIn("munit-scalacheck", laws)
        self.assertNotIn("no property suite", laws)
        work = prepared_worktree("quality-gates-4")
        try:
            self.assertIn("munit-scalacheck", (work / "build.sbt").read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(work.parent)


def built_part2() -> list[str]:
    """The assembled Part 2 deck, split into slides."""
    subprocess.run(["python3", str(BUILD_DECK), PART2.name], cwd=PRESENTATION,
                   capture_output=True, check=True)
    text = (PRESENTATION / ".build" / PART2.name).read_text(encoding="utf-8")
    return re.split(r"\n\n-{3,4}\n\n", text)


def agenda_cols(chunk: str) -> list[tuple[str, str, list[str]]]:
    """(column class, block label, done lessons) for each agenda column."""
    cols = re.findall(r'<div class="agenda-col ?([a-z]*)"><p class="agenda-block">(.*?)</p>(.*?)</div>', chunk)
    return [(cls, label, re.findall(r'<li class="done">(.*?)</li>', ul)) for cls, label, ul in cols]


def sentences(chunk: str) -> list[str]:
    # The agenda is a list of names, not prose.
    prose = re.sub(r"<[^>]*>|`[^`]*`", "", chunk.split('<div class="agenda', 1)[0])
    lines = [re.sub(r"^(?:#+|-)\s*", "", l) for l in prose.splitlines() if l.strip()]
    return [s for l in lines for s in re.split(r"(?<=[.?!:])\s+", l) if s.strip()]


class OrientationM9(unittest.TestCase):
    """Part 1 feedback: ground rules, where are we, decompression phases.

    SPEC.v19.M9.AC1–AC5 / v19.M9.AC-happy-timetable-frames-day-part-grey /
    v19.M9.AC-happy-asking-questions-states-rules-ask /
    v19.M9.AC-happy-every-block-divider-shows-part-agenda /
    v19.M9.AC-happy-spine-line-break-emits-check-in /
    v19.M9.AC-happy-no-sentence-four-slides-exceeds-words
    """

    def setUp(self):
        self.slides = built_part2()

    def find(self, start: str) -> list[int]:
        # Progress chrome (v24.M3a–e) may stamp <!-- .slide: data-* --> first.
        return [i for i, s in enumerate(self.slides) if slide_body_startswith(s, start)]

    def test_breaks_at_slot_ends(self):
        """SPEC.v19.M9.AC4 / AC-happy-spine-line-break-emits-check-in"""
        block = re.search(r"<!-- lessons\b.*?-->", PART2.read_text(encoding="utf-8"), re.DOTALL).group(0)
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        before = [lines[i - 1] for i, l in enumerate(lines) if l == "~~ Break"]
        self.assertEqual(before[0], "mcp1")
        # Slot 2 ends with the architecture lessons; until they land from the
        # architecture branch, a commented placeholder holds their place (Q32).
        self.assertRegex(before[1], r"^# architecture .*architecture branch")
        self.assertEqual(before[2], "lesson-qualitygates4")
        after = lines[lines.index("~~ Break", lines.index(before[1])) + 1]
        self.assertRegex(after, r"^# architecture, continued")

    def test_every_divider_shows_the_agenda_with_its_block_current(self):
        """SPEC.v19.M9.AC3 / AC-happy-every-block-divider-shows-part-agenda"""
        dividers = [s for s in self.slides if 'class="block-slide"' in s]
        self.assertEqual([re.search(r"(?m)^## (.+)$", d).group(1) for d in dividers], BLOCKS)
        for n, divider in enumerate(dividers):
            cols = agenda_cols(divider)
            self.assertEqual([label for _c, label, _d in cols], BLOCKS)
            self.assertEqual([c for c, _l, _d in cols],
                             ["done"] * n + ["current"] + [""] * (len(BLOCKS) - n - 1))

    def test_first_divider_carries_the_part(self):
        """SPEC.v19.M9.AC3 / AC-happy-every-block-divider-shows-part-agenda"""
        # The part used to open on its own agenda slide, followed by a first
        # divider with the same content.
        self.assertEqual(self.find("## Agentic Engineering: Part 2"), [])
        first = next(s for s in self.slides if 'class="block-slide"' in s)
        self.assertIn("Agentic Engineering: Part 2", first)

    def test_each_break_is_a_check_in_then_a_break(self):
        """SPEC.v19.M9.AC4 / AC-happy-spine-line-break-emits-check-in"""
        check_ins = self.find("## Check-in")
        self.assertEqual(len(check_ins), 3)
        breaks = [self.slides[i + 1] for i in check_ins]
        # A break slide holds its title and a coffee cup only; the agenda
        # lives on the dividers, so the two kinds of slide stay distinct.
        for b in breaks:
            self.assertIn("## Break", b)
            self.assertIn("☕", b)
            self.assertEqual(agenda_cols(b), [])

    def test_ground_rules(self):
        """SPEC.v19.M9.AC1 / AC-happy-timetable-frames-day-part-grey
        SPEC.v19.M9.AC2 / AC-happy-asking-questions-states-rules-ask"""
        # The timetable frames the day: Part 1 as known, today's four slots
        # as stops with a check-in and break between each two.
        table = self.slides[self.find("## Timetable")[0]]
        self.assertIn("Part 1, you know it", table)
        stops = re.findall(r'<li class="tt-stop"><b>(.+?)</b>', table)
        self.assertEqual(stops, ["Non-Determinism to Determinism / Local to Team",
                                 "Local to Team / Beyond Traditional Code",
                                 "Beyond Traditional Code", "Beyond Traditional Code"])
        self.assertEqual(table.count('class="tt-break">☕ check-in, break'), 3)
        self.assertIn("your questions", table)
        # A journey detail; it would crowd the plan of the day.
        self.assertNotIn("just prepare", table)
        ask = self.slides[self.find("## Asking questions")[0]]
        for word in ("any time", "chat", "Interrupt us"):
            self.assertIn(word, ask)

    def test_new_slides_use_short_sentences(self):
        """SPEC.v19.M9.AC5 / AC-happy-no-sentence-four-slides-exceeds-words"""
        for heading in ("## Asking questions", "## Check-in", "## Break"):
            for i in self.find(heading):
                for sentence in sentences(self.slides[i]):
                    self.assertLessEqual(len(sentence.split()), 10, sentence)


class BuildM1(unittest.TestCase):
    def test_lint_and_assemble_part2(self):
        for args in (["--lint"], [PART2.name]):
            result = subprocess.run(
                ["python3", str(BUILD_DECK), *args],
                cwd=PRESENTATION,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
