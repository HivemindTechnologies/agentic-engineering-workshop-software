#!/usr/bin/env python3
"""AC identity contract (SPEC.v26.M1 / M1a).

Pinned shapes for acceptance-criteria lines and fully-qualified citations.
Classifier prefixes (happy/sad/edge) are human preference only — not an enum
enforced by validation. Each AC maps to at least one test; 1:1 is not required.

M1a pins the complex kebab grammar for AC slugs and documents the milestone-id
postfix forms already accepted by scripts/spec-check (v16 + versioned series
like M7-v24). Strict slug *presence* on every AC remains opt-in (v26.M2).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Preferred classifier prefixes for searchability (convention, not enforced).
CLASSIFIER_PREFIXES: tuple[str, ...] = ("happy", "sad", "edge")

# Kebab slug: lowercase alnum segments joined by single hyphens. No length cap
# (3–5 segments is preference only). Digits allowed in segments.
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# First-line AC: `- [ ] slug: text` or `- [x] slug: text`.
AC_LINE = re.compile(
    r"^- \[(?P<box>[ x])\] (?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*): (?P<text>.+)$"
)

# Loose checkbox without requiring a slug (legacy / pre-migration).
CHECKBOX_ANY = re.compile(r"^- \[[ x]\] (.+)$")

# Milestone id body — same union as scripts/spec-check HEADING.
# Letter postfix (M1a) OR one-or-more -<slug> (M7-v24, M2-implement-1b).
MILESTONE_ID = re.compile(
    r"^M[0-9]+(([A-Za-z][A-Za-z0-9_-]*)|(-[A-Za-z0-9][A-Za-z0-9_-]*)+)?$"
)

MILESTONE_ID_ACCEPT: tuple[str, ...] = (
    "M1",
    "M1a",
    "M2a",
    "M2-implement-1",
    "M2-implement-1b",
    "M2-quality-gates-3",
    "M7-v1",
    "M7-v24",
)

MILESTONE_ID_REJECT: tuple[str, ...] = ("M2-", "M-", "M2--x", "m1")

SLUG_ACCEPT: tuple[str, ...] = (
    "happy-empty-list",
    "sad-missing-file",
    "edge-case-2b",
    "fq-and-index-aliases",
    "a",
    "ab-c-d-e-f-g",
)

SLUG_REJECT: tuple[str, ...] = (
    "",
    "Happy-Case",
    "happy_case",
    "happy case",
    "-happy",
    "happy-",
    "happy--case",
)


@dataclass(frozen=True)
class AcceptanceCriterion:
    index: int  # 1-based AC1…
    slug: str | None
    text: str
    checked: bool

    @property
    def acn(self) -> str:
        return f"AC{self.index}"


def parse_ac_line(line: str, index: int) -> AcceptanceCriterion | None:
    """Parse one checkbox line. Returns None if it is not a checkbox."""
    match = AC_LINE.fullmatch(line)
    if match is not None:
        return AcceptanceCriterion(
            index=index,
            slug=match.group("slug"),
            text=match.group("text"),
            checked=match.group("box") == "x",
        )
    loose = CHECKBOX_ANY.fullmatch(line)
    if loose is None:
        return None
    return AcceptanceCriterion(
        index=index,
        slug=None,
        text=loose.group(1),
        checked=line.startswith("- [x] "),
    )


def parse_criteria_block(lines: list[str]) -> list[AcceptanceCriterion]:
    """Parse checkbox lines; blank lines skipped. Index is document order."""
    out: list[AcceptanceCriterion] = []
    for line in lines:
        if line == "":
            continue
        item = parse_ac_line(line, index=len(out) + 1)
        if item is None:
            continue
        out.append(item)
    return out


def slug_unique(criteria: list[AcceptanceCriterion]) -> bool:
    """True when every present slug appears at most once."""
    seen: set[str] = set()
    for item in criteria:
        if item.slug is None:
            continue
        if item.slug in seen:
            return False
        seen.add(item.slug)
    return True


def prefers_classifier(slug: str) -> bool:
    """Whether the slug starts with a preferred classifier prefix."""
    head = slug.split("-", 1)[0]
    return head in CLASSIFIER_PREFIXES


def slug_ok(slug: str) -> bool:
    """True when slug matches the M1a kebab grammar (no length/classifier rules)."""
    return SLUG.fullmatch(slug) is not None


def milestone_id_ok(milestone_id: str) -> bool:
    """True when milestone id matches scripts/spec-check HEADING id grammar."""
    return MILESTONE_ID.fullmatch(milestone_id) is not None


def fq_ac(
    version: int | str,
    milestone_id: str,
    *,
    index: int | None = None,
    slug: str | None = None,
    spec_prefix: bool = False,
) -> str:
    """Build a fully-qualified AC citation.

    Examples: v26.M1.AC1, v26.M1.AC-happy-line-shape, SPEC.v26.M1.AC1
    """
    mid = milestone_id if milestone_id.startswith("M") else f"M{milestone_id}"
    ver = str(version).removeprefix("v")
    base = f"SPEC.v{ver}.{mid}" if spec_prefix else f"v{ver}.{mid}"
    if slug is not None:
        return f"{base}.AC-{slug}"
    if index is None:
        raise ValueError("fq_ac requires index= or slug=")
    return f"{base}.AC{index}"


def contract_phrases() -> dict[str, str]:
    """Key contract sentences tests (and humans) can search for."""
    return {
        "line_shape": "- [ ] <slug>: <text>",
        "classifier_convention": "classifier-first",
        "not_enum": "not a closed enum",
        "acn_alias": "AC1",
        "ge_one_test": "at least one",
        "not_one_to_one": "not a forced 1:1",
    }


HEADING_LINE = re.compile(
    r"^## (?P<mid>M[0-9]+(?:(?:[A-Za-z][A-Za-z0-9_-]*)|(?:-[A-Za-z0-9][A-Za-z0-9_-]*)+)?): "
    r".+ \(Status: (?P<status>PENDING|IMPLEMENTING|IMPLEMENTED|PARTIALLY_DONE|SKIPPED|POSTPONED|✅ DONE)\)$"
)
VERSION_FROM_NAME = re.compile(r"^SPEC\.v(?P<ver>\d+)")


@dataclass(frozen=True)
class MilestoneBlock:
    milestone_id: str
    status: str
    criteria: list[AcceptanceCriterion]
    heading_line: int  # 1-based


def version_from_spec_path(path: str | Path) -> str | None:
    match = VERSION_FROM_NAME.match(Path(path).name)
    return match.group("ver") if match else None


def parse_milestones(text: str) -> list[MilestoneBlock]:
    """Parse flat ## M… milestones that own Acceptance Criteria."""
    lines = text.splitlines()
    out: list[MilestoneBlock] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        heading = HEADING_LINE.fullmatch(line)
        if heading is None:
            index += 1
            continue
        end = index + 1
        while end < len(lines) and not lines[end].startswith("## "):
            end += 1
        body = lines[index + 1 : end]
        if "**Acceptance Criteria:**" not in body:
            index = end
            continue
        start = body.index("**Acceptance Criteria:**") + 1
        stop = next(
            (
                i
                for i in range(start, len(body))
                if body[i] in ("**Implementation Details:**", "**How to test:**")
            ),
            len(body),
        )
        criteria = parse_criteria_block(body[start:stop])
        out.append(
            MilestoneBlock(
                milestone_id=heading.group("mid"),
                status=heading.group("status"),
                criteria=criteria,
                heading_line=index + 1,
            )
        )
        index = end
    return out


def fq_forms_for(
    version: str,
    milestone_id: str,
    criterion: AcceptanceCriterion,
) -> list[str]:
    """All greppable FQ strings that count as a link for this AC."""
    forms = [
        fq_ac(version, milestone_id, index=criterion.index),
        fq_ac(version, milestone_id, index=criterion.index, spec_prefix=True),
    ]
    if criterion.slug is not None:
        forms.extend(
            [
                fq_ac(version, milestone_id, slug=criterion.slug),
                fq_ac(version, milestone_id, slug=criterion.slug, spec_prefix=True),
            ]
        )
    return forms


FINISHED_STATUSES = frozenset({"IMPLEMENTED", "✅ DONE"})


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--grammar":
        print(slug_ok("edge-case-2b"), milestone_id_ok("M7-v24"))
    else:
        slug = sys.argv[1] if len(sys.argv) > 1 else "happy-line-shape"
        print(fq_ac(26, "M1", slug=slug))
