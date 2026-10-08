---
name: check-profile
description: >
  Read or set which quality gates run on git hooks: PRE_COMMIT_QUALITY and
  PRE_PUSH_QUALITY (min|base|max). Use when rushing commits, switching hook
  depth, explaining gate receipts, just quality, pre-commit vs pre-push, or
  which installed gates are active.
---

# /check-profile — Which installed gates run

This skill is the **control** half of the quality-gate pair. Finding and
crafting gates is **gate-recipes**; deciding depth for the next stretch of
commits is **check-profile**.

## Levels (locked)

| Value | Meaning |
|-------|---------|
| `min` | Always-on: unit-tests (non-live), spec-check, skill-check |
| `base` | Default commit bar: `min` + ambiguity / prompt-distance / lesson-status |
| `max` | Includes live/integration unittest ids |

Monotonic: higher includes lower.

## Defaults

| Hook | Env | Default |
|------|-----|---------|
| `hooks/pre-commit` | `PRE_COMMIT_QUALITY` | `base` |
| `hooks/pre-push` | `PRE_PUSH_QUALITY` | `max` |

Lowering commit quality does **not** lower the push target. After a successful
commit, `.git/quality-receipt` records what passed so push can **skip** already
covered levels for the same tip.

## Operator commands

```sh
just quality                          # show resolved levels + commit gates
just quality min                      # print: export PRE_COMMIT_QUALITY=min
just quality min trigger=pre-push     # print: export PRE_PUSH_QUALITY=min
eval "$(just quality min)"            # apply in this shell
```

Map of installed gates: `hooks/quality-map.json`. Runner: `scripts/quality_gates.py`.

## When installing a new gate

Use **gate-recipes** to choose/peel the check, then add it to `quality-map.json`
with a level (`min` / `base` / `max`). Then come back here only if the operator
needs a different active profile for a while.
