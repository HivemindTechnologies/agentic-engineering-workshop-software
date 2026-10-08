"""Extract and replay **How to test:** blocks (SPEC.v30.M2-howto-replay)."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

HOWTO_LABEL = re.compile(r"^\*\*How to test:\*\*\s*$", re.MULTILINE)
HEADING = re.compile(
    r"^## (M\d+(?:[A-Za-z][A-Za-z0-9_-]*|-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)?): "
    r"(.+?) \(Status: .+\)\s*$",
    re.MULTILINE,
)
FENCE = re.compile(r"```(?:sh|bash|shell)?\n(.*?)```", re.DOTALL)


@dataclass
class HowtoBlock:
    milestone_id: str
    title: str
    commands: list[str] = field(default_factory=list)
    start_line: int = 0


@dataclass
class ReplayResult:
    milestone_id: str
    status: str  # pass | fail | skip | miss
    detail: str = ""
    commands: list[str] = field(default_factory=list)


def _milestone_map(text: str) -> list[tuple[int, str, str]]:
    """Return (start_offset, id, title) for each milestone heading."""
    found: list[tuple[int, str, str]] = []
    for match in HEADING.finditer(text):
        found.append((match.start(), match.group(1), match.group(2)))
    return found


def _owning_milestone(text: str, pos: int) -> tuple[str, str]:
    owner = ("?", "?")
    for start, mid, title in _milestone_map(text):
        if start <= pos:
            owner = (mid, title)
        else:
            break
    return owner


def extract_howto_blocks(text: str) -> list[HowtoBlock]:
    blocks: list[HowtoBlock] = []
    for label in HOWTO_LABEL.finditer(text):
        mid, title = _owning_milestone(text, label.start())
        # Slice until next heading or next How to test.
        rest = text[label.end() :]
        end_rel = len(rest)
        next_h = re.search(r"^## ", rest, re.MULTILINE)
        next_ht = HOWTO_LABEL.search(rest)
        if next_h:
            end_rel = min(end_rel, next_h.start())
        if next_ht:
            end_rel = min(end_rel, next_ht.start())
        section = rest[:end_rel]
        commands: list[str] = []
        for fence in FENCE.finditer(section):
            for raw in fence.group(1).splitlines():
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                commands.append(line)
        line_no = text.count("\n", 0, label.start()) + 1
        blocks.append(
            HowtoBlock(
                milestone_id=mid,
                title=title,
                commands=commands,
                start_line=line_no,
            )
        )
    return blocks


def milestones_without_howto(text: str) -> list[str]:
    with_howto = {b.milestone_id for b in extract_howto_blocks(text)}
    return [mid for _, mid, _ in _milestone_map(text) if mid not in with_howto]


def replay_block(
    block: HowtoBlock,
    *,
    cwd: Path,
    execute: bool,
    runner=None,
) -> ReplayResult:
    if not block.commands:
        return ReplayResult(
            milestone_id=block.milestone_id,
            status="skip",
            detail="howto block has no fenced commands",
            commands=[],
        )
    if not execute:
        return ReplayResult(
            milestone_id=block.milestone_id,
            status="pass",
            detail="dry-run",
            commands=list(block.commands),
        )
    run = runner or subprocess.run
    for cmd in block.commands:
        completed = run(
            ["bash", "-lc", cmd],
            cwd=str(cwd),
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            err = (completed.stderr or completed.stdout or "").strip()[:500]
            return ReplayResult(
                milestone_id=block.milestone_id,
                status="fail",
                detail=f"{cmd!r} → {completed.returncode}: {err}",
                commands=list(block.commands),
            )
    return ReplayResult(
        milestone_id=block.milestone_id,
        status="pass",
        detail="executed",
        commands=list(block.commands),
    )


def replay_spec(
    path: Path,
    *,
    cwd: Path,
    execute: bool,
    milestone: str | None = None,
    runner=None,
) -> list[ReplayResult]:
    text = path.read_text(encoding="utf-8")
    blocks = extract_howto_blocks(text)
    results: list[ReplayResult] = []
    if milestone:
        matched = [b for b in blocks if b.milestone_id == milestone]
        if not matched:
            # miss: milestone exists but no howto, or unknown id
            ids = {mid for _, mid, _ in _milestone_map(text)}
            if milestone in ids:
                results.append(
                    ReplayResult(
                        milestone_id=milestone,
                        status="miss",
                        detail="no How to test block",
                    )
                )
            else:
                results.append(
                    ReplayResult(
                        milestone_id=milestone,
                        status="miss",
                        detail="unknown milestone id",
                    )
                )
            return results
        blocks = matched
    for block in blocks:
        results.append(
            replay_block(block, cwd=cwd, execute=execute, runner=runner)
        )
    return results
