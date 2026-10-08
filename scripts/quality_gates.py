#!/usr/bin/env python3
"""Quality gate runner: PRE_COMMIT_QUALITY / PRE_PUSH_QUALITY = min|base|max."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = ROOT / "hooks" / "quality-map.json"
LEVELS = ("min", "base", "max")


def load_map(path: Path | None = None) -> dict[str, Any]:
    data = json.loads((path or MAP_PATH).read_text())
    levels = tuple(data["levels"])
    if levels != LEVELS:
        raise SystemExit(f"quality-map levels must be {list(LEVELS)}, got {list(levels)}")
    return data


def level_index(level: str) -> int:
    try:
        return LEVELS.index(level)
    except ValueError as exc:
        raise SystemExit(
            f"invalid quality {level!r}; allowed: {', '.join(LEVELS)}"
        ) from exc


def resolve_quality(raw: str | None, default: str) -> str:
    if raw is None or raw == "":
        return default
    value = raw.strip().lower()
    level_index(value)
    return value


def gates_up_to(mapping: dict[str, Any], quality: str) -> list[dict[str, Any]]:
    cutoff = level_index(quality)
    return [g for g in mapping["gates"] if level_index(g["level"]) <= cutoff]


def gates_above(mapping: dict[str, Any], covered: str | None, target: str) -> list[dict[str, Any]]:
    """Gates in (covered, target] — skip levels already satisfied."""
    target_i = level_index(target)
    start = -1 if covered is None else level_index(covered)
    return [
        g
        for g in mapping["gates"]
        if start < level_index(g["level"]) <= target_i
    ]


def flatten_suite(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten_suite(item)
        else:
            yield item


def run_unittest_filter(root: Path, want_live: bool) -> int:
    # outer.v28.M1-python: parallel unit path (non-live); live stays serial filter.
    runner = root / "scripts" / "run_unit_tests.py"
    if runner.is_file() and not want_live:
        completed = subprocess.run(
            [sys.executable, str(runner)],
            cwd=root,
        )
        return completed.returncode
    loader = unittest.TestLoader()
    discovered = loader.discover(str(root / "tests"), pattern="*_test.py")
    selected = unittest.TestSuite()
    for test in flatten_suite(discovered):
        is_live = "live" in test.id().lower()
        if is_live == want_live:
            selected.addTest(test)
    result = unittest.TextTestRunner(verbosity=1).run(selected)
    return 0 if result.wasSuccessful() else 1


def run_spec_check(root: Path) -> int:
    specs = sorted((root / "docs" / "specs").glob("SPEC.*.md"))
    checker = root / "scripts" / "spec-check"
    for spec in specs:
        completed = subprocess.run([str(checker), str(spec)], cwd=root)
        if completed.returncode != 0:
            return completed.returncode
    return 0


def run_prompt_distance(root: Path) -> int:
    baseline = root / "workshop" / "prompt-distance-baseline.txt"
    if not baseline.is_file():
        return 0
    script = root / "scripts" / "prompt-distance"
    journey = root / "workshop" / "JOURNEY.md"
    completed = subprocess.run(
        [str(script), str(journey), "--check-baseline", str(baseline)],
        cwd=root,
        stdout=subprocess.DEVNULL,
    )
    return completed.returncode


def run_argv(root: Path, argv: list[str]) -> int:
    cmd = []
    for part in argv:
        if part.startswith("scripts/"):
            cmd.append(str(root / part))
        else:
            cmd.append(part)
    completed = subprocess.run(cmd, cwd=root)
    return completed.returncode


def run_gate(root: Path, gate: dict[str, Any]) -> int:
    kind = gate.get("type", "argv")
    if kind == "unit-tests":
        return run_unittest_filter(root, want_live=False)
    if kind == "live-tests":
        return run_unittest_filter(root, want_live=True)
    if kind == "spec-check":
        return run_spec_check(root)
    if kind == "prompt-distance":
        return run_prompt_distance(root)
    if kind == "argv":
        return run_argv(root, list(gate["argv"]))
    raise SystemExit(f"unknown gate type {kind!r} for {gate.get('id')}")


def receipt_path(root: Path, mapping: dict[str, Any]) -> Path:
    rel = mapping.get("receipt", ".git/quality-receipt")
    return root / rel


def git_output(root: Path, *args: str) -> str | None:
    completed = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def write_receipt(root: Path, mapping: dict[str, Any], quality: str) -> None:
    path = receipt_path(root, mapping)
    path.parent.mkdir(parents=True, exist_ok=True)
    tree = git_output(root, "write-tree")
    payload = {"quality": quality, "tree": tree, "sha": None}
    path.write_text(json.dumps(payload, indent=2) + "\n")


def stamp_receipt_sha(root: Path, mapping: dict[str, Any]) -> None:
    path = receipt_path(root, mapping)
    if not path.is_file():
        return
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return
    sha = git_output(root, "rev-parse", "HEAD")
    if not sha:
        return
    data["sha"] = sha
    path.write_text(json.dumps(data, indent=2) + "\n")


def load_receipt(root: Path, mapping: dict[str, Any]) -> dict[str, Any] | None:
    path = receipt_path(root, mapping)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    if "quality" not in data:
        return None
    try:
        level_index(data["quality"])
    except SystemExit:
        return None
    return data


def receipt_covers_tip(root: Path, tip: str, receipt: dict[str, Any]) -> bool:
    if receipt.get("sha") == tip:
        return True
    tip_tree = git_output(root, "rev-parse", f"{tip}^{{tree}}")
    if tip_tree and receipt.get("tree") == tip_tree:
        return True
    return False


def select_ids(gates: list[dict[str, Any]]) -> list[str]:
    return [g["id"] for g in gates]


def cmd_resolve(mapping: dict[str, Any], which: str) -> int:
    env_names = mapping["env"]
    defaults = mapping["defaults"]
    if which == "commit":
        quality = resolve_quality(os.environ.get(env_names["commit"]), defaults["commit"])
    elif which == "push":
        quality = resolve_quality(os.environ.get(env_names["push"]), defaults["push"])
    else:
        raise SystemExit(f"resolve which must be commit|push, got {which!r}")
    print(quality)
    return 0


def cmd_select(mapping: dict[str, Any], mode: str, quality: str | None, covered: str | None) -> int:
    if mode == "commit":
        q = quality or resolve_quality(
            os.environ.get(mapping["env"]["commit"]), mapping["defaults"]["commit"]
        )
        ids = select_ids(gates_up_to(mapping, q))
    elif mode == "push":
        target = quality or resolve_quality(
            os.environ.get(mapping["env"]["push"]), mapping["defaults"]["push"]
        )
        ids = select_ids(gates_above(mapping, covered, target))
    else:
        raise SystemExit(f"select mode must be commit|push, got {mode!r}")
    print("\n".join(ids))
    return 0


def cmd_commit(root: Path, mapping: dict[str, Any]) -> int:
    quality = resolve_quality(
        os.environ.get(mapping["env"]["commit"]), mapping["defaults"]["commit"]
    )
    for gate in gates_up_to(mapping, quality):
        code = run_gate(root, gate)
        if code != 0:
            return code
    write_receipt(root, mapping, quality)
    return 0


def cmd_push(root: Path, mapping: dict[str, Any]) -> int:
    target = resolve_quality(
        os.environ.get(mapping["env"]["push"]), mapping["defaults"]["push"]
    )
    tip = git_output(root, "rev-parse", "HEAD")
    covered = None
    receipt = load_receipt(root, mapping)
    if tip and receipt and receipt_covers_tip(root, tip, receipt):
        covered = receipt["quality"]
        if level_index(covered) >= level_index(target):
            return 0
    for gate in gates_above(mapping, covered, target):
        code = run_gate(root, gate)
        if code != 0:
            return code
    return 0


TRIGGERS = ("pre-commit", "pre-push")


def trigger_to_mode(trigger: str) -> str:
    if trigger == "pre-commit":
        return "commit"
    if trigger == "pre-push":
        return "push"
    raise SystemExit(
        f"invalid trigger {trigger!r}; allowed: {', '.join(TRIGGERS)}"
    )


def cmd_hint(mapping: dict[str, Any], level: str, trigger: str = "pre-commit") -> int:
    level_index(level)
    mode = trigger_to_mode(trigger)
    env_name = mapping["env"][mode]
    default = mapping["defaults"][mode]
    print(f"export {env_name}={level}")
    print(f"# {trigger} quality for this shell; unset to restore default {default}")
    other = "pre-push" if trigger == "pre-commit" else "pre-commit"
    other_env = mapping["env"][trigger_to_mode(other)]
    print(f"# other hook: export {other_env}=...  (or: just quality <level> trigger={other})")
    return 0


def usage() -> None:
    print(
        "usage: quality-gates resolve commit|push\n"
        "       quality-gates select commit [--quality LEVEL]\n"
        "       quality-gates select push [--quality LEVEL] [--covered LEVEL|none]\n"
        "       quality-gates commit\n"
        "       quality-gates push\n"
        "       quality-gates stamp-receipt\n"
        "       quality-gates hint LEVEL [--trigger pre-commit|pre-push]\n"
        "       quality-gates map\n"
        f"PRE_COMMIT_QUALITY={{{'|'.join(LEVELS)}}} (default base)\n"
        f"PRE_PUSH_QUALITY={{{'|'.join(LEVELS)}}} (default max)",
        file=sys.stderr,
    )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        usage()
        return 2
    cmd = args[0]
    root = Path(os.environ.get("QUALITY_ROOT", ROOT))
    map_path = Path(os.environ["QUALITY_MAP"]) if os.environ.get("QUALITY_MAP") else root / "hooks" / "quality-map.json"
    mapping = load_map(map_path) if cmd != "map" else None
    if cmd == "hint":
        if len(args) < 2:
            usage()
            return 2
        level = args[1]
        trigger = "pre-commit"
        i = 2
        while i < len(args):
            if args[i] == "--trigger" and i + 1 < len(args):
                trigger = args[i + 1]
                i += 2
            else:
                usage()
                return 2
        assert mapping is not None
        return cmd_hint(mapping, level, trigger)
    if cmd == "map":
        print(map_path)
        return 0
    assert mapping is not None
    if cmd == "resolve":
        if len(args) != 2:
            usage()
            return 2
        return cmd_resolve(mapping, args[1])
    if cmd == "select":
        if len(args) < 2:
            usage()
            return 2
        mode = args[1]
        quality = None
        covered = None
        i = 2
        while i < len(args):
            if args[i] == "--quality" and i + 1 < len(args):
                quality = args[i + 1]
                i += 2
            elif args[i] == "--covered" and i + 1 < len(args):
                raw = args[i + 1]
                covered = None if raw == "none" else raw
                i += 2
            else:
                usage()
                return 2
        return cmd_select(mapping, mode, quality, covered)
    if cmd == "commit":
        return cmd_commit(root, mapping)
    if cmd == "push":
        return cmd_push(root, mapping)
    if cmd == "stamp-receipt":
        stamp_receipt_sha(root, mapping)
        return 0
    usage()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
