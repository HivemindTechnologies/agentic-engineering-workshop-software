---
name: gate-recipes
description: >
  Peel non-determinism by finding and composing deterministic quality gates from
  the recipe catalog, then installing them into the repo. Use when designing
  evals, CI checks, skill acceptance, reducing judge flake, freezing invariants,
  or moving probabilistic judgment into code and fixtures. Formerly
  deterministic-gates.
---

# /gate-recipes — Peel until it is a check

We do not eliminate non-determinism. We peel it until enough of it is a check.
Hard problems stay hard. Slice them so subproblems become inspectable.

**Goal:** deterministic surface goes up; probabilistic remainder goes down.

**Control plane:** after you install a gate, assign it a quality level in
`hooks/quality-map.json` (`min` / `base` / `max`). Operators switch which levels
run on commit/push with the **check-profile** skill (`PRE_COMMIT_QUALITY` /
`PRE_PUSH_QUALITY`, `just quality`).

> Redirect: this skill was previously named `deterministic-gates`.

## Resources (required)

Read before inventing anything. Do not invent catalog fields.

| File | Role |
|------|------|
| [catalog.yaml](catalog.yaml) | Recipe registry (`entries[]`) |
| [catalog.schema.yaml](catalog.schema.yaml) | Exact keys every entry uses |

Pedagogy in the catalog: **look → dig → peel → freeze → repeat.**

## Installed-gate example — structural skill validation

Recipe idea → install: `scripts/skill-check` validates every
`.claude/skills/*/SKILL.md` (Anthropic PDF / `quick_validate` basics: kebab name,
description bounds, allowed keys, no in-skill README — see v22.M7-skill-check-pdf).
Mapped as **`min`** in `hooks/quality-map.json` so **pre-commit / `quality_gates.py
commit` always runs it** with `unit-tests` and `spec-check`. Manual: `just skill-check`.

## When to use

- A quality claim is still a vibe, a prompt hope, or an LLM judge with no floor
- CI / skill evals flake and the flake has no name yet
- The user asks for gates, evals, invariants, fixtures, or to “make it deterministic”
- A stack is too judge-heavy and needs cheaper layers first

## Workflow

Copy and track:

```
Peel progress:
```

1. **Look** — name the control plane (schema, invariant, baseline, corpus).
2. **Dig** — find a catalog recipe that freezes that plane.
3. **Peel** — install a concrete check (script + test and/or hook/`just`).
4. **Freeze** — put it on `hooks/quality-map.json` at the right quality level.
5. **Repeat** — what remains stochastic stays named, not pretended away.

## Do not

- Confuse this skill with **running** the hook profile — that is **check-profile**
- Invent catalog keys; extend `catalog.yaml` using `catalog.schema.yaml`
