# SPEC.v27: Backstage architecture gates and skill

v20 gave the workshop a **navigable Backstage catalog** (vendored POC, Mermaid ↔ YAML lessons). This version adds **macro-architecture quality gates** on that catalog as code: unique entity inventory, filename ↔ entity correspondence, a last/desired snapshot pair that paves Terraform-like conflict handling, and a broken-relation detector. An outer **`backstage-architecture` skill** documents the minimal system model and the naming / `catalog.yaml` build rules the gates enforce. A simplified lesson fixture then proves an agent can adjust the catalog from a prompt **without** starting Backstage; simulation collects the resulting YAML diffs.

**Scope.**

- **Catalog root (default):** `third_party/backstage-poc/catalog-entities/` — entity YAML files plus the Location `catalog.yaml`.
- **Outer skill:** `.claude/skills/backstage-architecture/` (repo-root / director `.claude`, not `develop/` or `app/`).
- **Gates:** `just architecture-check` (script `scripts/architecture-check`) operating on the catalog root or a fixture tree.
- **Lesson / sim:** `architecture-1` with the ELFRIDE fraud-API prompt; `just simulate` collects catalog changes. **Does not** require `architecture-backstage-start`.

**Out of scope.** Live Backstage boot in CI; full OpenTelemetry / runtime “observed” reconciliation; teaching Group/User/System/Domain as exercise kinds (skill may mention them as reference-only); rewriting the Scala todo-list product journey.

**Notation.**

- **Entity file** — one Backstage entity document per file under the catalog root (excluding `catalog.yaml` and `docs/`).
- **Filename contract** — `{Kind}:{metadata.name}.yaml` (exact Kind capitalization as in the YAML `kind:` field). Example: `Component:cart-service.yaml`, `API:cart-service-TO-inventory-service.yaml`.
- **Named inventory** — the set of `(kind, namespace, name)` triples loaded from entity files listed by `catalog.yaml` `spec.targets` (default namespace `default` when omitted). Uniqueness is required inside that set.
- **Desired state** — the working-tree catalog root (entity files + `catalog.yaml`) under edit.
- **Last state** — snapshot at `docs/architecture/poc/last-state/` after the last accepted green check.
- **Relation ref** — a string such as `api:default/…`, `resource:default/…`, `component:default/…` appearing in fields like `consumesApis`, `providesApis`, `dependsOn`, `consumesFrom`, `producesTo`, `owner`, `system`.
- **Broken relation** — a relation ref that does not resolve to any entity in the named inventory (or that points at a kind/name mismatch).

**Design locks.**

- Core exercise kinds remain **Component**, **API**, **Resource** (aligned with v20 / `SYSTEM-MODEL.md`). Advanced kinds may appear in the vendored POC and in last/desired snapshots but are not required in the simplified M6 fixture beyond Group/System for owner/system links.
- `catalog.yaml` is the **only** Location entrypoint the check trusts: every entity file in scope must be listed under `spec.targets`, and every target must exist as a file matching the filename contract.
- Gates are **deterministic** (M1–M3). M6/M7 are the **non-deterministic** agent path; unit tests for M6 assert fixture + journey wording without starting Claude; M7 registers simulate paths and a collector — live `just simulate architecture-1` is director-run (not default CI).

**Series.** M1 uniqueness + filename ↔ `catalog.yaml` → M2 last/desired snapshot → M3 broken-relation detector → M4 skill docs → M5 skill-creator / `skill-check` validation → M6 simplified ELFRIDE lesson fixture → M7 simulate + collect catalog changes.

## M1: `just architecture-check` — uniqueness and filename correspondence (Status: ✅ DONE)

Introduce a deterministic macro-architecture gate that fails closed when the named inventory clashes or when filenames / `catalog.yaml` targets disagree.

**Acceptance Criteria:**

- [x] happy-recipe-architecture-check: A `just architecture-check` recipe (and underlying script path pinned in Implementation Details) runs against the default catalog root `third_party/backstage-poc/catalog-entities/` and exits 0 on the current green POC tree.
- [x] happy-unique-inventory: The check fails (exit non-zero, stderr names the clash) when two entity files declare the same `(kind, namespace, name)` or when two different `metadata.name` values would collide under the filename contract.
- [x] happy-filename-correspondence: For every `spec.targets` entry in `catalog.yaml`, the file exists and its basename equals `{Kind}:{metadata.name}.yaml` for the entity inside; kind and name in the file must match the basename. Orphan entity YAML files under the catalog root that are not listed in `catalog.yaml` fail the check (or a documented allowlist path pinned at implement — default is fail).
- [x] sad-fixture-unit-test: A unit/fixture test covers: green tree passes; duplicate name fails; wrong filename vs `metadata.name` fails; missing target file fails; unlisted entity file fails (or matches the pinned allowlist rule). It does not start Claude or Backstage.

**Implementation Details:**

- Script: `scripts/architecture-check` (`check` subcommand; default dir `third_party/backstage-poc/catalog-entities/`).
- Recipes: `just architecture-check` (outer). Orphans fail by default (no allowlist).
- Relations are on by default (M3); M1 sad fixtures use `--skip-relations` when isolating uniqueness/filename.
- Tests: `tests/v27_architecture_check_test.py` (`ArchitectureCheckM1`).

**How to test:**

```sh
just architecture-check
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM1 -v
```

## M2: Last state + desired state snapshot (Status: ✅ DONE)

Pave a Terraform-like three-way story by making **last** and **desired** first-class artifacts the tooling can diff — without yet implementing full merge/apply or an observed runtime side.

**Acceptance Criteria:**

- [x] happy-desired-is-working-tree: Desired state is defined as the working-tree catalog root (same default path as M1); the architecture-check docs/skill language use the term “desired state” for that tree.
- [x] happy-last-state-path: A last-state snapshot location is pinned (directory or archive under a documented path such as `docs/architecture/poc/last-state/` or `.cache/…` — choice in Implementation Details) and a recipe or subcommand can **write/update last state from the current desired tree** after a successful M1 check (or an explicit operator flag).
- [x] happy-diff-last-desired: A recipe or flag prints a readable desired-vs-last diff (added/removed/changed entity files and/or inventory keys) and exits 0 when only reporting; an optional `--fail-on-drift` (name pinned) exits non-zero when they differ.
- [x] sad-fixture-unit-test: A fixture test asserts last-state write, diff detects an intentional entity change, and matching trees report no drift. It does not start Claude. Full three-way merge / conflict apply is **not** required here — only the last+desired pair and diff surface.

**Implementation Details:**

- Last state: `docs/architecture/poc/last-state/` (initial snapshot of the POC catalog committed with this implement).
- Subcommands: `write-last`, `diff` / `diff --fail-on-drift`; recipes `architecture-write-last`, `architecture-diff`, `architecture-diff-fail`.
- Tests: `ArchitectureCheckM2`.

**How to test:**

```sh
just architecture-write-last
just architecture-diff
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM2 -v
```

## M3: Broken-relation detector (Status: ✅ DONE)

Extend architecture-check (or a sibling mode) so dangling catalog links fail before Backstage UI/MCP would show empty edges.

**Acceptance Criteria:**

- [x] happy-resolves-core-relation-fields: The detector resolves at least `consumesApis`, `providesApis`, `dependsOn`, and the POC extensions `consumesFrom` / `producesTo` against the named inventory; unresolved refs fail the check with the source entity and the bad ref on stderr.
- [x] happy-owner-system-links: `spec.owner` and `spec.system` (when present) are checked against inventory entities the skill treats as valid targets (Group/System when present in the tree, or a documented subset); broken owner/system refs fail the same way.
- [x] edge-integrated-or-flagged: Broken-relation checking runs as part of `just architecture-check` by default **or** as an explicit flag/subcommand that M1’s recipe documents; either way, one documented command covers uniqueness + filename + relations for the default catalog root.
- [x] sad-fixture-unit-test: A fixture with a deliberate dangling `consumesApis` (or `dependsOn`) fails; fixing the ref or adding the target entity passes. It does not start Claude or Backstage.

**Implementation Details:**

- Relations run by default on `check`; opt out with `--skip-relations`.
- Owner → Group by name; system → System by name.
- Tests: `ArchitectureCheckM3`.

**How to test:**

```sh
just architecture-check
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM3 -v
```

## M4: `backstage-architecture` skill documents the system model and usage rules (Status: ✅ DONE)

Agents editing the catalog need a minimal, triggerable skill that states the Backstage core model **and** this repo’s naming / `catalog.yaml` / gate conventions.

**Acceptance Criteria:**

- [x] happy-skill-path: Skill lives at `.claude/skills/backstage-architecture/SKILL.md` with frontmatter `name: backstage-architecture` and a description that triggers on Backstage / software catalog / system model / `catalog.yaml` / architecture-check language.
- [x] happy-minimal-system-model: The skill body (or a `references/` file it points to) describes Component, API, and Resource in a few sentences, notes that dependencies are native and dataflow/lineage is out-of-band (Mermaid DFDs), and points at `docs/architecture/poc/SYSTEM-MODEL.md` and/or the official Backstage system-model URL.
- [x] happy-usage-rules: The skill defines the filename contract `{Kind}:{metadata.name}.yaml`, how `catalog.yaml` `spec.targets` must list every entity file, uniqueness of the named inventory, and that agents should run `just architecture-check` after catalog edits.
- [x] sad-test-asserts-skill-content: A unit test asserts skill path, frontmatter name, and required phrases (Component/API/Resource, filename contract, `catalog.yaml`, `architecture-check`). It does not start a live Claude session.

**Implementation Details:**

- Skill: `.claude/skills/backstage-architecture/SKILL.md` (body only; no `references/` yet).
- Tests: `ArchitectureCheckM4`.

**How to test:**

```sh
rg -n 'architecture-check|Component|catalog.yaml' .claude/skills/backstage-architecture/SKILL.md
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM4 -v
```

## M5: Validate the skill with skill-creator / `skill-check` (Status: ✅ DONE)

Confirm the new skill passes the same structural bar as other outer skills before relying on it in lessons.

**Acceptance Criteria:**

- [x] happy-skill-check-passes: `just skill-check` (or `scripts/skill-check`) exits 0 with `.claude/skills/backstage-architecture/SKILL.md` present; the skill satisfies the skill-creator structural rules already enforced in-repo (exact `SKILL.md`, kebab-case folder/`name` match, description length/charset, no forbidden tokens).
- [x] happy-skill-creator-alignment: The skill’s shape matches `.claude/skills/skill-creator/SKILL.md` guidance (progressive disclosure via `references/` only when needed; description states WHAT + WHEN; no angle brackets in description).
- [x] sad-unit-or-fixture: A unit/fixture test fails closed if the skill is missing or if a mutated copy would violate a pinned `skill-check` rule (or reuses the existing skill-check suite coverage with an assertion that this skill is in the scanned set). It does not start Claude.

**Implementation Details:**

- Covered by existing `scripts/skill-check` scan of `.claude/skills/*/SKILL.md`.
- Tests: `ArchitectureCheckM5`.

**How to test:**

```sh
just skill-check
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM5 -v
```

## M6: Non-deterministic ELFRIDE lesson fixture (no Backstage runtime) (Status: ✅ DONE)

Prove catalog editing under the skill + gates with a **simplified** catalog setup in lesson material and a concrete prompt — without starting the Backstage server.

**Acceptance Criteria:**

- [x] happy-simplified-fixture: Lesson material (journey lesson id pinned at implement — new id or a narrowed `architecture-*` lesson) includes a **simplified** catalog tree (subset of Component/API/Resource files + `catalog.yaml`) sufficient for the prompt, documented as the sandbox/working catalog path for that lesson (may live under `workshop/material/<lesson>/` and/or be copied into the prepare worktree — path pinned).
- [x] happy-elfride-prompt: The lesson `*PROMPT TO TEST*` asks the agent to make **cart-service** consume a public external API for fraud detection called **ELFRIDE** (External Live Fraud Identification) — i.e. add the appropriate API entity and `consumesApis` (or equivalent) wiring on cart-service — without requiring `architecture-backstage-start` or a live UI.
- [x] happy-expected-observations: `*EXPECTED OBSERVATIONS*` require the catalog YAML to show an ELFRIDE (or `elfride`) API entity and cart-service consuming it; macroscopic architecture only (no app Scala changes required).
- [x] sad-deterministic-guards: A unit test asserts journey/material wording (ELFRIDE, cart-service, catalog path, no requirement to start Backstage) and that the simplified fixture’s `catalog.yaml` + cart-service file exist for prepare. It does not start Claude. Live agent success is owned by M7.

**Implementation Details:**

- Lesson id: `architecture-1`.
- Fixture: `workshop/material/architecture-1/catalog-entities/` (prepare copies into sandbox `catalog-entities/` via `_delta-architecture-1`).
- Journey section + prompt for ELFRIDE; no Backstage start.
- Tests: `ArchitectureCheckM6`.

**How to test:**

```sh
just architecture-check workshop/material/architecture-1/catalog-entities
rg -n 'architecture-1|ELFRIDE' workshop/JOURNEY.md
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM6 -v
```

## M7: Simulate the lesson and collect catalog changes (Status: ✅ DONE)

Use existing workshop simulation tooling to run the M6 lesson and retain the resulting catalog diff for directors.

**Acceptance Criteria:**

- [x] happy-simulate-runs-lesson: `just simulate <pinned-lesson-id>` (prep default as today) can run against the M6 lesson; expected paths include the simplified catalog files (or a documented glob/list under the catalog root) so a successful run copies them into `workshop/results/<lesson>/<stamp>/`.
- [x] happy-collect-catalog-changes: Tooling or documented post-sim steps collect **catalog changes** (diff vs the lesson’s starting fixture / last state — command pinned) into the stamp tree or a sibling artefact directors can open without re-running Claude.
- [x] edge-architecture-check-on-result: After a successful sim (or in the judge/expected path), `just architecture-check` (pointed at the resulting catalog tree) is runnable and is the deterministic bar for “ELFRIDE wiring did not break uniqueness/relations”; CI may keep this behind an optional/live path if full simulate is `max`-only — pin the choice in Implementation Details.
- [x] sad-unit-or-fixture: A unit/fixture test asserts the lesson is registered for simulate (expected paths / collector contract) without requiring a live Claude run in default unit tests. A live simulate demonstration may be recorded under `workshop/results/` when directors run it; the test does not start Claude unless marked live.

**Implementation Details:**

- `scripts/lesson-forks` PATHS for `architecture-1`: `catalog-entities/catalog.yaml`, `Component:cart-service.yaml`, `API:elfride.yaml`.
- Collector: `scripts/architecture-check collect <desired> <baseline> [--out FILE] [--check]`; recipe `just architecture-collect`.
- Live `just simulate architecture-1` is director-only (not default unit/CI); unit tests cover registration + collect on a synthetic ELFRIDE tree.
- Tests: `ArchitectureCheckM7`.

**How to test:**

```sh
scripts/lesson-forks paths architecture-1
just architecture-collect workshop/material/architecture-1/catalog-entities workshop/material/architecture-1/catalog-entities
python3 -m unittest tests.v27_architecture_check_test.ArchitectureCheckM7 -v
# director (optional live): just simulate architecture-1
```

## Non-goals

- Starting Backstage or MCP in M1–M6 acceptance tests.
- Implementing full Terraform-style three-way merge / apply / lock against a live cluster (M2 only paves last + desired + diff).
- Expanding exercise scope to Domain/User lifecycle management.
- Replacing Mermaid DFD checks (v20 / mermaid-architecture skill) with catalog gates — both remain.
- Auto-committing simulate stamps or marking journey lessons PASS without director review.
