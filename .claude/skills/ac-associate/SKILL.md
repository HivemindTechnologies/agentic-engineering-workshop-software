---
name: ac-associate
description: >
  Propose AC↔test links from soft coverage gaps (grep + heuristics), stop for
  human confirm, and loop until a pinned scope is clean or deferred. Use when
  associating acceptance criteria with tests, closing ac-bridge coverage gaps,
  wiring FQ description hits, or after M7 backfill leaves unfinished links.
---

# /ac-associate — Close AC↔test gaps (outer.v26.M8)

Reviewable loop between slugged ACs and greppable test descriptions.
Deterministic helper: `scripts/ac-associate`. Soft coverage:
`scripts/ac-bridge coverage`.

## Hard rules (do not violate)

- **Propose, then stop.** Show proposals; wait for human confirm before editing tests or fixtures.
- **Do not mark milestones `✅ DONE`** without explicit user confirmation.
- **Do not commit** (and do not `git commit --amend`) unless the user asked to commit.
- **Do not start Claude as a test oracle** — use `ac-bridge` / `ac-associate` / unittest.

## Scope

Pin a scope before proposing:

| Scope | Example |
| --- | --- |
| One spec | `docs/specs/SPEC.v21-advanced-quality-gates.md` |
| Version | `v21` (resolves to that outer SPEC file) |
| All outer | omit / `--all` (noisy; prefer a pinned file) |

Out of scope unless the user expands: `app/docs/specs/`.

## Deterministic propose

```sh
export HIVEMIND_SHELL=outer
# Soft gaps + heuristic suggestions (exit 0):
python3 scripts/ac-associate propose docs/specs/SPEC.v21-advanced-quality-gates.md
# Fail if any finished AC in scope still lacks a hit:
python3 scripts/ac-associate check docs/specs/SPEC.v21-advanced-quality-gates.md
```

Heuristics (in the script): for each missing FQ, tokenize the AC text and score
`tests/**/*.py` (and fixtures) by keyword overlap; print top candidates. Humans
choose which test gets the FQ docstring / which fixture line to add.

## Loop contract

Copy and track:

```
AC associate:
- [ ] 1. Pin scope (spec path or version)
- [ ] 2. Run propose (or ac-bridge coverage) — list gaps
- [ ] 3. Present proposals; STOP for human confirm
- [ ] 4. Apply only confirmed edits (FQ in test description or refs fixture)
- [ ] 5. Re-run check on the same scope
- [ ] 6. Repeat 2–5 until check is clean OR user explicitly defers remaining gaps
```

**Clean** means `ac-associate check <scope>` exits 0 (no missing finished-AC hits).
**Deferred** means the user named remaining gaps as out-of-scope for this pass;
record that in chat (and optionally Implementation Details) — do not silently drop them.

## After confirm

Typical edits (only after confirm):

1. Add `"""SPEC.vN.M….AC-<slug> / SPEC.vN.M….ACn"""` to an existing test docstring.
2. Or append the FQ to `tests/fixtures/ac_bridge/m7_vN_refs.txt` when fixture parity is the agreed bar.
3. Re-run `python3 scripts/ac-associate check <scope>` and `python3 -m unittest` for touched tests.

See SPEC.v26 **Reference: Description convention and tooling**.
