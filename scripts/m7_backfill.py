#!/usr/bin/env python3
"""Backfill outer SPEC.vN AC slugs + FQ ref fixtures for v26.M7-v*.

Usage:
  python3 scripts/m7_backfill.py                 # all M7 targets
  python3 scripts/m7_backfill.py 3 4 5           # selected versions
  python3 scripts/m7_backfill.py --dry-run
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ac_identity  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPEC_DIR = ROOT / "docs" / "specs"
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "ac_bridge"
STOP = frozenset(
    """
    the a an and or of to for in on with that this is are be as by from at it its
    just when every each all any not no nor if then than so such via into onto
    under over after before while during without within between against about
    also only same other into over out up down off own both few more most other
    some such than too very can will may must should could would does did done
    has have had been being was were am i you we they them their there here
    """.split()
)
CHECKBOX = re.compile(r"^(- \[[ x]\] )(.+)$")
SLUGGED = ac_identity.AC_LINE
HEADING = ac_identity.HEADING_LINE
M7_VERSIONS = [
    *range(1, 23),
    24,
]


def spec_path(version: int) -> Path | None:
    matches = sorted(SPEC_DIR.glob(f"SPEC.v{version}-*.md"))
    return matches[0] if matches else None


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOP and len(w) > 1]


def classifier(text: str) -> str:
    low = text.lower()
    if any(
        k in low
        for k in (
            "fail",
            "missing",
            "reject",
            "error",
            "absent",
            "invalid",
            "unknown",
            "without",
            "does not",
            "cannot",
            "must not",
        )
    ):
        return "sad"
    if "edge" in low or "optional" in low:
        return "edge"
    return "happy"


def make_slug(text: str, used: set[str]) -> str:
    words = tokens(text)[:6]
    if not words:
        words = ["criterion"]
    body = "-".join(words)
    # Avoid duplicating classifier if text already started that way.
    prefix = classifier(text)
    if body.split("-", 1)[0] in {"happy", "sad", "edge"}:
        slug = body
    else:
        slug = f"{prefix}-{body}"
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not ac_identity.slug_ok(slug):
        slug = f"{prefix}-ac"
    base = slug
    n = 2
    while slug in used:
        slug = f"{base}-{n}"
        n += 1
    used.add(slug)
    return slug


def backfill_text(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    used: set[str] = set()
    in_criteria = False
    for line in lines:
        if line.startswith("## "):
            used = set()
            in_criteria = False
            out.append(line)
            continue
        if line.strip() == "**Acceptance Criteria:**":
            in_criteria = True
            out.append(line)
            continue
        if in_criteria and line.strip() in (
            "**Implementation Details:**",
            "**How to test:**",
        ):
            in_criteria = False
            out.append(line)
            continue
        if in_criteria and line.startswith("## "):
            in_criteria = False
        if in_criteria:
            m = CHECKBOX.match(line)
            if m is not None:
                prefix, body = m.group(1), m.group(2)
                if SLUGGED.fullmatch(line) is None:
                    slug = make_slug(body, used)
                    out.append(f"{prefix}{slug}: {body}")
                    continue
                # Already slugged — reserve the slug.
                parsed = ac_identity.parse_ac_line(line, 1)
                if parsed and parsed.slug:
                    used.add(parsed.slug)
        out.append(line)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def write_refs(version: int, path: Path) -> Path:
    text = path.read_text(encoding="utf-8")
    lines: list[str] = []
    for milestone in ac_identity.parse_milestones(text):
        if milestone.status not in ac_identity.FINISHED_STATUSES:
            continue
        for criterion in milestone.criteria:
            if criterion.slug is None:
                continue
            lines.append(
                ac_identity.fq_ac(
                    version, milestone.milestone_id, slug=criterion.slug, spec_prefix=True
                )
            )
            lines.append(
                ac_identity.fq_ac(version, milestone.milestone_id, index=criterion.index)
            )
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    out = FIXTURE_DIR / f"m7_v{version}_refs.txt"
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("versions", nargs="*", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    versions = args.versions or list(M7_VERSIONS)
    for ver in versions:
        path = spec_path(ver)
        if path is None:
            print(f"skip v{ver}: no spec file", file=sys.stderr)
            continue
        original = path.read_text(encoding="utf-8")
        updated = backfill_text(original)
        bare_before = sum(
            1
            for m in ac_identity.parse_milestones(original)
            for c in m.criteria
            if c.slug is None
        )
        if not args.dry_run:
            if updated != original:
                path.write_text(updated, encoding="utf-8")
            refs = write_refs(ver, path)
        else:
            refs = FIXTURE_DIR / f"m7_v{ver}_refs.txt"
        bare_after = sum(
            1
            for m in ac_identity.parse_milestones(updated)
            for c in m.criteria
            if c.slug is None
        )
        print(
            f"v{ver}: {path.name} bare {bare_before}->{bare_after} refs->{refs.name}"
        )
        if bare_after:
            print(f"  ERROR: still unslugged ACs in v{ver}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
