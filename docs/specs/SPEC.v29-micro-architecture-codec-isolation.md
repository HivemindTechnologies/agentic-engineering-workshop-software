# SPEC.v29: Micro architecture — codec isolation (sbt modules vs ArchUnit)

v20/v27 taught **macro** architecture as code (Mermaid, Backstage catalog, catalog gates). This version switches to **micro** architecture on the Scala todo-list CLI: **encoding and decoding must not leak low-level codec APIs into application modules**.

Two enforcement styles, same rule:

1. **Strong (physical):** sbt multi-module build — codecs live in a separate subproject/artifact; application modules do not depend on the low-level library at all.
2. **Soft (logical):** single-module (or flat) layout closer to today’s app, with **ArchUnit** (or equivalent JVM package-rule checks in tests) asserting package A must never call package B.

Lessons run on the **existing** prepare / simulate / judge harness (`architecture-*` journey ids) — all verifiable in Scala/code, **no Backstage**.

**Why this app.** The product store already serializes via `org.virtuslab::scala-yaml` (not Circe). That library is the **real** low-level codec surface to isolate. Directors may still say “like Circe for JSON” in slides; acceptance tests pin **scala-yaml** as the forbidden dependency from app modules.

**Ownership.** Continues Isaias’s architecture track after v20/v27; odd version number is fine — topic is micro, not catalog.

**Scope.**

- Workshop material POCs prepared into `develop/` (`architecture-3` / `architecture-4`) — Part‑1 `app/` product journey left intact.
- Strong multi-module layout + soft ArchUnit twin.
- Journey lessons + expected observations; unit/fixture tests for gates (no live Claude in default CI).

**Out of scope.** Backstage / catalog.yaml gates (v27); Mermaid DFD rules (v20 mermaid skill); rewriting every historical workshop result stamp; full hexagonal ports/adapters redesign beyond the codec boundary.

**Notation.**

- **Low-level codec API** — `org.virtuslab::scala-yaml` / `org.virtuslab.yaml` (Circe analogy in prose only).
- **Codec module** — sbt subproject `codec` (strong) or package `todo.codec` (soft).
- **App module(s)** — `cli` / `todo.app`: must not import or depend on scala-yaml.
- **Physical isolation** — `scripts/micro-codec-check` (+ POC `just codec-isolation-check`).
- **Logical isolation** — ArchUnit `CodecIsolationArchSuite` / `noAppDependsOnYaml`.
- **Boundary facade** — `todo.codec.StoreCodec`.

**Design locks.**

- Prefer **physical** isolation when the app never needs the low-level API (strong POC).
- Prefer **ArchUnit** when teaching the softer twin on a near-monolith layout.
- Custom encode path stays behind `StoreCodec` (M4 facade choice **(a)**).
- Lessons use `just prepare` / `just simulate`; no `architecture-backstage-start`.

**Series.** M1 strong multi-module POC → M2 fail-closed proof → M3 soft ArchUnit twin → M4 facade boundary → M5 journey lessons (initial 7/8 ids) → M6 collapse architecture track to **four** lessons max.

## M1: Strong multi-module POC — codecs in a separate sbt subproject (Status: IMPLEMENTED)

Extract a small multi-module sbt setup from the todo-list CLI so encode/decode live in one subproject and application code cannot take a dependency on the low-level codec library.

**Acceptance Criteria:**

- [x] happy-multi-module-layout: A multi-module sbt build exists (path pinned at implement — e.g. under `workshop/material/architecture-3/` prepared into `develop/`, or another pinned tree) with at least a **codec** subproject and an **app** (or `cli`) subproject; root aggregates them.
- [x] happy-codec-owns-scala-yaml: Only the codec subproject declares `org.virtuslab::scala-yaml` (or the pinned low-level store library). App/cli subproject(s) depend on the codec project’s **public** API, not on scala-yaml directly.
- [x] happy-encode-decode-only-in-codec: Store read/write (or equivalent encode/decode entry points) are implemented in the codec module; app modules call those entry points and do not import `org.virtuslab.yaml` (or the pinned package).
- [x] sad-unit-or-fixture: A unit/fixture test asserts module layout (project ids / `build.sbt` structure), that scala-yaml appears only on the codec module’s dependencies, and that a greppable app source tree has no imports of the low-level package. It does not start Claude.

**Implementation Details:**

- Path: `workshop/material/architecture-3/micro-poc/` (`codec` + `cli` + aggregate `root`).
- Facade: `todo.codec.StoreCodec` / `TodoDto`; cli uses `todo.cli.Todo` + `Main`.
- Tests: `tests/v29_micro_architecture_test.py` (`MicroArchitectureM1`).

**How to test:**

```sh
just micro-codec-check workshop/material/architecture-3/micro-poc
cd workshop/material/architecture-3/micro-poc && sbt -batch "cli/test"
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM1 -v
```

## M2: Fail-closed proof of the physical cut (Status: IMPLEMENTED)

Make the strong rule demonstrably broken when someone reintroduces the low-level dependency on an app module — compile or a dedicated gate fails.

**Acceptance Criteria:**

- [x] happy-documented-proof: Implementation Details (or a short README beside the POC) document how the physical cut is proven: either `dependsOn` / classpath inspection, an sbt task, or a fixture that temporarily adds scala-yaml to the app module and shows failure.
- [x] sad-deliberate-violation-fails: A checked-in **fixture** or scripted check (path pinned) demonstrates that an app module with a direct scala-yaml dependency (or a forbidden import compiled in a throwaway snippet) fails the gate; the green multi-module tree passes.
- [x] happy-just-or-check-path: A `just` recipe and/or `just check`-adjacent command in the POC tree (name pinned) runs the green proof in one shot for directors and participants.
- [x] sad-unit-or-fixture: Outer or POC-local tests cover green pass + violation fail without starting Claude.

**Implementation Details:**

- Script: `scripts/micro-codec-check` (+ bundled `micro-poc/scripts/codec-isolation-check`).
- Recipes: `just micro-codec-check` (outer), `just codec-isolation-check` (inside POC).
- Violation fixture: `micro-poc/fixtures/violation/` (yaml on cli + forbidden import); use `--expect-fail`.
- Tests: `MicroArchitectureM2`.

**How to test:**

```sh
just micro-codec-check workshop/material/architecture-3/micro-poc
just micro-codec-check workshop/material/architecture-3/micro-poc/fixtures/violation --expect-fail
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM2 -v
```

## M3: Soft twin — ArchUnit (or equivalent) on a flatter layout (Status: IMPLEMENTED)

Prepare a softer version that stays closer to the original single-module todo-list CLI, enforcing the same “app must not call codec-impl / low-level API” rule via tests.

**Acceptance Criteria:**

- [x] happy-soft-layout: A soft-layout tree (path pinned — may share sources with M1 via packages, or a second material delta) keeps a **single** sbt project (or flat modules without a scala-yaml dependency cut) and organizes packages so codec implementation and app code are separable by package name.
- [x] happy-archunit-rule: An ArchUnit (or pinned JVM package-rule) test asserts that application packages must not depend on the low-level codec package (`org.virtuslab.yaml` or the pinned impl package). The green soft tree’s tests pass.
- [x] sad-violation-test-fails: A fixture or deliberately broken package reference fails the ArchUnit test (documented how directors re-run it).
- [x] sad-unit-or-fixture: Outer/POC tests assert the ArchUnit (or equivalent) dependency is present and the rule class/name is pinned. It does not start Claude.

**Implementation Details:**

- Path: `workshop/material/architecture-4/micro-poc-soft/` (single module; packages `todo.app` / `todo.codec`).
- ArchUnit 1.3.0; suite `CodecIsolationArchSuite`, test id `noAppDependsOnYaml`.
- Directors re-break by importing `org.virtuslab.yaml` under `todo.app` and running `just check`.
- Tests: `MicroArchitectureM3`.

**How to test:**

```sh
cd workshop/material/architecture-4/micro-poc-soft && sbt -batch test
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM3 -v
```

## M4: Boundary when the low-level API cannot be fully hidden (Status: IMPLEMENTED)

Capture the case where custom encoders/decoders still need the low-level library: either a facade exported from the codec module, or an explicit decision that only logical (ArchUnit) enforcement applies.

**Acceptance Criteria:**

- [x] happy-decision-recorded: A short checked-in note (POC README section or `docs/architecture/…` path pinned) states when to choose **physical** vs **ArchUnit** vs **facade**, using scala-yaml/custom codec as the example (Circe analogy allowed in prose).
- [x] happy-facade-or-archunit-only: The POC demonstrates **one** of: (a) a boundary interface/types in the codec module that app code uses without importing the low-level API, with at least one “custom” encode path implemented behind that boundary; **or** (b) a documented scenario where the facade is insufficient and ArchUnit is the enforcement (with the soft tree’s rule covering it). Choice pinned in Implementation Details.
- [x] sad-app-still-clean: In the chosen demonstration, app modules still have no direct scala-yaml (or low-level) imports; tests assert that.
- [x] sad-unit-or-fixture: Tests cover the note’s existence and the chosen demonstration’s package/import invariants. It does not start Claude.

**Implementation Details:**

- Note: `docs/architecture/micro/CODEC-ISOLATION.md`.
- Choice **(a):** `StoreCodec` facade with custom empty-list encode path inside `YamlStoreCodec` (scala-yaml decode stays private to codec).
- Tests: `MicroArchitectureM4`.

**How to test:**

```sh
rg -n 'Physical|ArchUnit|Facade' docs/architecture/micro/CODEC-ISOLATION.md
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM4 -v
```

## M5: Journey lessons on the existing harness (Status: IMPLEMENTED)

Wire participant-facing lessons so the strong and soft stories are runnable via `just prepare` / `just simulate` like prior architecture lessons.

**Acceptance Criteria:**

- [x] happy-lesson-strong: At least one journey lesson (id pinned, e.g. `architecture-3`) prepares the **strong** multi-module POC, with a `*PROMPT TO TEST*` that asks the agent to respect or extend the codec boundary (without adding scala-yaml to the app module), and `*EXPECTED OBSERVATIONS*` that mention modules / codec isolation / no low-level imports in app.
- [x] happy-lesson-soft: At least one journey lesson (id pinned, e.g. `architecture-4`) covers the **soft** ArchUnit twin (prompt may ask to add or fix a package rule / observe a failing ArchUnit test), with expected observations naming ArchUnit (or the pinned tool) and package rules.
- [x] happy-harness-wiring: `_delta-<lesson>` recipes, material dirs, and (where simulate is used) `scripts/lesson-forks` expected paths are registered; lessons do **not** require Backstage.
- [x] sad-deterministic-guards: Unit tests assert journey headings, prompt keywords (codec / module / ArchUnit as appropriate), and material paths exist. Live simulate remains director-optional. Tests do not start Claude unless marked live.

**Implementation Details:**

- Lessons: `architecture-3` (strong), `architecture-4` (soft) after M6 remap.
- Deltas: `_delta-architecture-3` / `_delta-architecture-4`; PATHS in `scripts/lesson-forks`.
- Tests: `MicroArchitectureM5`.

**How to test:**

```sh
rg -n 'architecture-3|architecture-4|ArchUnit|StoreCodec' workshop/JOURNEY.md
scripts/lesson-forks paths architecture-3
scripts/lesson-forks paths architecture-4
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM5 -v
# optional live: just simulate architecture-3
```

## M6: Collapse architecture journey to four lessons (Status: IMPLEMENTED)

The architecture track grew to eight lesson ids (`architecture-1` … `architecture-8`). Directors want **at most four** lessons on the prepare/simulate harness, remapped as:

| Lesson id | Intent |
|-----------|--------|
| **architecture-1** | **ELFRIDE** — prompt-driven catalog change: add an external fraud-detection API entity to the software-catalog graph (cart-service consumes ELFRIDE). No Backstage boot required for the lesson bar. |
| **architecture-2** | **Mermaid** — prompt-driven change to architecture markdown / Mermaid diagrams (dataflow landscape). |
| **architecture-3** | **Physical micro architecture** — sbt multi-module codec isolation (`micro-poc` / `StoreCodec`; scala-yaml only in `codec`). |
| **architecture-4** | **Soft micro architecture** — ArchUnit package rule on the flatter twin (`micro-poc-soft` / `noAppDependsOnYaml`). |

Retired from the live journey (material deleted): former Backstage-nav / MCP-only / duplicate Mermaid / intermediate catalog lessons, and the transitional `architecture-5` … `architecture-8` ids once content moved into 1–4.

**Acceptance Criteria:**

- [x] happy-exactly-four-architecture-lessons: `scripts/lesson-order` / `workshop/JOURNEY.md` list **exactly four** architecture lessons (`architecture-1` … `architecture-4`) and **no** `architecture-5` or higher.
- [x] happy-architecture-1-elfride: `architecture-1` prompt and expected observations require adding **ELFRIDE** (External Live Fraud Identification) as a catalog API entity consumed by cart-service (catalog YAML under the lesson’s pinned path); no `architecture-backstage-start` in the lesson’s prepare/prompt bar.
- [x] happy-architecture-2-mermaid: `architecture-2` prompt asks the agent to change a Mermaid architecture diagram / `ARCHITECTURE.md` (or pinned equivalent); expected observations stay macroscopic diagram connectivity.
- [x] happy-architecture-3-physical-sbt: `architecture-3` prepares the **strong** multi-module POC (content from today’s `architecture-7` / `micro-poc`); prompt/observations name codec module isolation / no low-level YAML imports in `cli`.
- [x] happy-architecture-4-archunit: `architecture-4` prepares the **soft** ArchUnit twin (content from today’s `architecture-8` / `micro-poc-soft`); prompt/observations name ArchUnit / `noAppDependsOnYaml` (or pinned rule id).
- [x] happy-harness-rewired: `_delta-architecture-1` … `_delta-architecture-4`, `workshop/material/architecture-{1..4}/`, `scripts/lesson-forks` PATHS, `tests/lesson_order_test.py`, and prompt-distance baseline match the four-lesson map; stale deltas/PATHS for retired ids are removed or no-op-documented.
- [x] sad-deterministic-guards: Unit tests assert the four headings, ELFRIDE / Mermaid / sbt-module / ArchUnit keywords in the right lessons, and absence of architecture-5 (and higher) headings in `JOURNEY.md`. Tests do not start Claude unless marked live.


**Implementation Details:**

- Remap: `architecture-1` ELFRIDE (ex-6), `architecture-2` Mermaid (ex-1), `architecture-3` sbt micro-poc (ex-7), `architecture-4` ArchUnit soft (ex-8).
- Retired live ids `architecture-5`…`architecture-8`; material folders removed; deltas/PATHS/status trimmed to four.
- Unit coverage: `tests/v29_micro_architecture_test.py` (`MicroArchitectureM6`); v20/v27/lesson_order/path pins updated.

**How to test:**

```sh
python3 -m unittest tests.v29_micro_architecture_test.MicroArchitectureM6 -v
python3 -m unittest tests.lesson_order_test -v
scripts/lesson-order workshop/JOURNEY.md | grep architecture
# optional (outer shell): just prompt-distance-freeze && just prompt-drift-check
```

## Decision: defer outer-shell + richer nono into the sandbox (workshop timing)

**Idea (not in this version).** Point participant `develop/` / sandbox at a richer **nono** profile and have prepare also enter (or reuse) the **outer** flake so every machine gets the same complex Nix toolchain for architecture POCs (sbt multi-module, ArchUnit, catalog tools) without hand-rolling per laptop.

**Decision for this workshop.** **Do not** implement that integration now. The live session is hours away; wiring outer flake + advanced nono into prepare/sandbox correctly is high-risk (portability across director machines, flake eval, nono grants, lesson regressions). Shipping a half-ported shell would make architecture-1…4 harder to run and explain in the grand scheme.

**Track for later.** Record as a follow-up (odd/even outer spec TBD): prepare/sandbox reuse of outer `devShell` + shared nono profile so architecture micro-POCs are one `just prepare` away on any machine. Until then, lessons stay on the **existing** harness; directors run POC `sbt` / checks from material paths or prepared trees with today’s develop/outer split.

## Non-goals

- Replacing v27 catalog gates or requiring Backstage for these four lessons’ acceptance bars (Backstage UI/MCP may remain director demos outside the four-lesson journey).
- Mandating Circe in the product app (scala-yaml remains the store library unless implement deliberately adds a teaching-only Circe sample behind the same boundary).
- Full Clean/Hexagonal rewrite of every domain type.
- Auto-marking journey lessons PASS without director judge/simulate review.
- Keeping eight architecture lesson ids after M6 lands.
- Integrating outer flake / advanced nono into participant prepare/sandbox for this workshop (see **Decision** above).
