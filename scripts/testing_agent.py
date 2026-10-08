"""Testing-agent shell (SPEC.v30.M3 / M4-whitebox / M5-blackbox / M6)."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
SESSION_ROOT = ROOT / ".cache" / "testing-agent" / "sessions"
MODES = ("replay", "whitebox", "blackbox")
# Consolidated into SPEC.v30 Reference sections (no separate docs/ orphans).
V30_SPEC = ROOT / "docs" / "specs" / "SPEC.v30-coverage-guided-testing-agent.md"
EDGE_CASES_PATH = V30_SPEC
CONTRACT_PATH = V30_SPEC
EDGE_CASES_HEADING = "## Reference: Known edge cases (whitebox)"
DEFAULT_MAX_ITERATIONS = 3
WHITEBOX_SOURCE_ROOTS = ("scripts/", "app/src/main/scala/")
SANDBOX_ROOT = ROOT / ".cache" / "testing-agent" / "blackbox-sandbox"

# Paths / tokens blackbox must never receive.
WHITEBOX_BLEED_MARKERS = (
    "uncovered",
    "coverage",
    "failed-attempts",
    "edge-cases",
    "source_roots",
    str(EDGE_CASES_PATH),
)


@dataclass
class SessionState:
    mode: str
    session_id: str
    max_iterations: int
    iteration: int = 0
    aimed_spots: list[str] = field(default_factory=list)
    failed_attempts: list[dict[str, Any]] = field(default_factory=list)
    log_dir: Path = field(default_factory=Path)

    def persist(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "mode": self.mode,
            "session_id": self.session_id,
            "max_iterations": self.max_iterations,
            "iteration": self.iteration,
            "aimed_spots": self.aimed_spots,
            "failed_attempts": self.failed_attempts,
        }
        (self.log_dir / "session.json").write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8"
        )


def new_session(mode: str, max_iterations: int = DEFAULT_MAX_ITERATIONS) -> SessionState:
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; want one of {', '.join(MODES)}")
    if max_iterations < 1:
        raise ValueError("max iterations must be >= 1")
    sid = time.strftime("%Y%m%d-%H%M%S")
    log_dir = SESSION_ROOT / mode / sid
    state = SessionState(
        mode=mode,
        session_id=sid,
        max_iterations=max_iterations,
        log_dir=log_dir,
    )
    state.persist()
    return state


def load_spots(path: Path | None) -> list[dict[str, Any]]:
    if path is None or not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return list(data.get("spots") or [])


def whitebox_context(
    *,
    spots_path: Path | None,
    session: SessionState,
    edge_cases_path: Path = EDGE_CASES_PATH,
) -> dict[str, Any]:
    spots = load_spots(spots_path)
    edge = ""
    if edge_cases_path.is_file():
        raw = edge_cases_path.read_text(encoding="utf-8")
        # Prefer the Reference section when the path is the full SPEC.v30 file.
        if EDGE_CASES_HEADING in raw:
            edge = raw.split(EDGE_CASES_HEADING, 1)[1].strip()
        else:
            edge = raw
    return {
        "mode": "whitebox",
        "source_roots": list(WHITEBOX_SOURCE_ROOTS),
        "uncovered_spots": spots,
        "edge_cases_path": str(edge_cases_path.relative_to(ROOT))
        if edge_cases_path.is_relative_to(ROOT)
        else str(edge_cases_path),
        "edge_cases": edge,
        "failed_attempts": list(session.failed_attempts),
        "session_id": session.session_id,
    }


def blackbox_context(
    *,
    public_brief: str = "",
    retain_failures: bool = False,
    session: SessionState | None = None,
    inject: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble shielded context. Strips or rejects whitebox bleed."""
    try:
        sandbox_rel = str(SANDBOX_ROOT.relative_to(ROOT))
    except ValueError:
        sandbox_rel = str(SANDBOX_ROOT)
    ctx: dict[str, Any] = {
        "mode": "blackbox",
        "public_contract": "CLI/API/docs surface only; no source or coverage",
        "public_brief": public_brief,
        "sandbox": sandbox_rel,
        "sim": True,
        "fresh_session": not retain_failures,
    }
    if retain_failures and session is not None:
        ctx["failed_attempts"] = list(session.failed_attempts)
        ctx["retention"] = "explicit --retain-failures breaks default shield"
    if inject:
        # Fail closed on whitebox keys; strip marker-bearing string values.
        for key, value in inject.items():
            key_l = key.lower()
            if key_l in (
                "uncovered_spots",
                "source_roots",
                "edge_cases",
                "edge_cases_path",
                "failed_attempts",
            ) and not retain_failures:
                raise ValueError(
                    f"blackbox rejects whitebox injection key {key!r}"
                )
            if isinstance(value, str) and any(
                m in value for m in WHITEBOX_BLEED_MARKERS
            ):
                raise ValueError(
                    f"blackbox rejects whitebox injection in {key!r}"
                )
            ctx[key] = value
    # Hard guarantee: never include these keys on the default path.
    for banned in (
        "uncovered_spots",
        "source_roots",
        "edge_cases",
        "edge_cases_path",
    ):
        if banned in ctx and not (banned == "failed_attempts" and retain_failures):
            if banned != "failed_attempts":
                raise ValueError(f"blackbox context must not include {banned}")
    return ctx


def whitebox_iteration(
    session: SessionState,
    spots: list[dict[str, Any]],
    *,
    probe: Callable[[dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """One whitebox iteration: aim at a spot, record success/failure."""
    if session.iteration >= session.max_iterations:
        return {"stopped": True, "reason": "max iterations"}
    session.iteration += 1
    # Prefer a spot not yet aimed at (diversity).
    aimed = set(session.aimed_spots)
    choice = None
    for spot in spots:
        sid = spot.get("id") or f"{spot.get('file')}:{spot.get('line')}"
        if sid not in aimed:
            choice = spot
            break
    if choice is None and spots:
        choice = spots[(session.iteration - 1) % len(spots)]
    if choice is None:
        session.persist()
        return {"stopped": True, "reason": "no uncovered spots"}
    sid = choice.get("id") or f"{choice.get('file')}:{choice.get('line')}"
    session.aimed_spots.append(sid)
    ok = True if probe is None else bool(probe(choice))
    record = {"iteration": session.iteration, "spot": sid, "ok": ok}
    if not ok:
        session.failed_attempts.append(record)
    session.persist()
    (session.log_dir / f"iter-{session.iteration}.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    return record


def ensure_sandbox() -> Path:
    SANDBOX_ROOT.mkdir(parents=True, exist_ok=True)
    marker = SANDBOX_ROOT / "README.md"
    if not marker.is_file():
        marker.write_text(
            "# Blackbox sandbox (SPEC.v30.M5-blackbox)\n\n"
            "Isolated workspace for shielded probes. Not the operator primary tree.\n",
            encoding="utf-8",
        )
    return SANDBOX_ROOT


def land_checklist_text() -> str:
    return CONTRACT_PATH.read_text(encoding="utf-8") if CONTRACT_PATH.is_file() else ""


def assert_land_rules(text: str) -> list[str]:
    needed = [
        "human accept",
        "deterministic",
        "no live LLM",
        "FQ",
        "quality-map",
    ]
    missing = [k for k in needed if k.lower() not in text.lower()]
    # Allow "FQ" via "fq" / "fully-qualified"
    if "FQ" in missing and (
        "fq" in text.lower() or "fully-qualified" in text.lower()
    ):
        missing = [k for k in missing if k != "FQ"]
    if "no live LLM" in missing and "live llm" in text.lower():
        missing = [k for k in missing if k != "no live LLM"]
    if "human accept" in missing and "human review" in text.lower():
        missing = [k for k in missing if k != "human accept"]
    return missing


def quality_map_gate_ids(path: Path | None = None) -> list[str]:
    import json as _json

    p = path or (ROOT / "hooks" / "quality-map.json")
    data = _json.loads(p.read_text(encoding="utf-8"))
    return [g["id"] for g in data["gates"]]
