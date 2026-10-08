"""Shared uncovered-spot schema for SPEC.v30 coverage scans."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
REQUIRED_SPOT_KEYS = ("file", "line", "kind", "id")


def spot(
    *,
    file: str,
    line: int,
    kind: str = "statement",
    id: str | None = None,
    branch: str | None = None,
) -> dict[str, Any]:
    sid = id or f"{file}:{line}:{kind}"
    out: dict[str, Any] = {
        "file": file,
        "line": int(line),
        "kind": kind,
        "id": sid,
    }
    if branch is not None:
        out["branch"] = branch
    return out


def report(
    *,
    language: str,
    spots: list[dict[str, Any]],
    source: str = "",
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "version": SCHEMA_VERSION,
        "language": language,
        "spots": list(spots),
    }
    if source:
        payload["source"] = source
    if meta:
        payload["meta"] = meta
    return payload


def validate_report(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["report must be an object"]
    if data.get("version") != SCHEMA_VERSION:
        errors.append(f"version must be {SCHEMA_VERSION}")
    if data.get("language") not in ("python", "scala", "fixture"):
        errors.append("language must be python|scala|fixture")
    spots = data.get("spots")
    if not isinstance(spots, list):
        errors.append("spots must be a list")
        return errors
    for i, item in enumerate(spots):
        if not isinstance(item, dict):
            errors.append(f"spots[{i}] must be an object")
            continue
        for key in REQUIRED_SPOT_KEYS:
            if key not in item:
                errors.append(f"spots[{i}] missing {key}")
        if "line" in item and not isinstance(item["line"], int):
            errors.append(f"spots[{i}].line must be int")
    return errors


def load_report(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_report(data)
    if errors:
        raise ValueError("; ".join(errors))
    return data


def dump_report(data: dict[str, Any], path: Path | None = None) -> str:
    errors = validate_report(data)
    if errors:
        raise ValueError("; ".join(errors))
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return text


def parse_cobertura_xml(text: str, *, language: str, source: str = "cobertura") -> dict[str, Any]:
    """Parse Cobertura XML (scoverage / coverage.py compatible subset) into spots."""
    import xml.etree.ElementTree as ET

    root = ET.fromstring(text)
    spots: list[dict[str, Any]] = []
    for cls in root.iter("class"):
        filename = cls.attrib.get("filename") or cls.attrib.get("name") or "unknown"
        for line in cls.iter("line"):
            hits = int(line.attrib.get("hits", "0"))
            if hits > 0:
                continue
            num = int(line.attrib.get("number", "0"))
            branch = line.attrib.get("branch")
            kind = "branch" if branch == "true" else "statement"
            spots.append(
                spot(
                    file=filename,
                    line=num,
                    kind=kind,
                    branch=line.attrib.get("condition-coverage"),
                )
            )
    return report(language=language, spots=spots, source=source)
