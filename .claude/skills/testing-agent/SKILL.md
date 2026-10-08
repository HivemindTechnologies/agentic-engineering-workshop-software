---
name: testing-agent
description: >
  Opt-in coverage-guided exploratory testing: replay How-to-test blocks,
  whitebox (code + coverage + edge cases + failed attempts), or shielded
  blackbox in a sim sandbox. Use when hunting edge cases with coverage scans,
  retesting documented How to test sections, or running the v30 testing agent.
---

# /testing-agent — Coverage-guided explore (outer.v30)

Deterministic helpers first; LLM exploration is **opt-in** and never part of
default quality gates. Contract: SPEC.v30 **Reference: Probabilistic-use contract and pathfind**.

## Modes

| Mode | Command | Notes |
| --- | --- | --- |
| `replay` | `scripts/testing-agent replay SPEC.md` | Re-runs documented `**How to test:**` only — **adds nothing** |
| `whitebox` | `scripts/testing-agent whitebox --spots FILE` | Sees source roots, uncovered spots, edge catalog, failed attempts |
| `blackbox` | `scripts/testing-agent blackbox` | Shielded; sim sandbox under `.cache/testing-agent/blackbox-sandbox/` |

```sh
export HIVEMIND_SHELL=outer
scripts/testing-agent modes
scripts/coverage-scan python --fixture tests/fixtures/v30/python-spots-sample.json
scripts/howto-replay extract docs/specs/SPEC.v28-parallel-test-execution.md
just testing-agent replay docs/specs/SPEC.v28-parallel-test-execution.md
```

## Hard rules

- Do **not** call this from pre-commit / pre-push / `unit-tests`.
- Do **not** auto-land tests into `tests/` or `app/src/test` — **human accept** required (M6).
- Landed tests must be **deterministic** (**no live LLM** inside the test).
- When linking ACs, use v26 **FQ** description hits.
- Blackbox must not receive whitebox artifacts (coverage, edge catalog, failure stores).

## Loop

Stop on max iterations, human abort, or no new uncovered spots (plateau).
