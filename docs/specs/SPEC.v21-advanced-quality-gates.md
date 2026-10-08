# SPEC.v21: Advanced quality gates and domain modelling

**Notation.** Milestones in this file are **outer.v21.M…** (e.g. `outer.v21.M2`), the outer notation of SPEC.v15. Product specs inside a sandbox stay **develop_<lesson>.vM**.

The workshop runs out of material after `quality-gates-4`. SPEC.v15 already shipped the advanced codebase (`app/`, tags `app-v1` … `app-v4`), a deterministic duplication gate (PMD CPD 7.28.0, `just check-redundancies`, outer.v15.M4a) and the lesson that drives duplication to zero (`quality-gates-4`, outer.v15.M5b), ending at the quiet baseline `app/snapshots/redundancy-baseline.json`. This spec continues from there: a ladder of further **deterministic** gates (complexity, dead code, wartremover, stricter scalac, architectural package rules), then domain modelling (opaque types, smart constructors) that fixes smells by making illegal states unrepresentable.

Gates use Scala / JVM / sbt tooling. Node is already in `devShells.outer` (outer.v14.M1) for `presentation/`; no lesson here needs it.

## M1: Flawed material with a smell-to-gate table (Status: PENDING)

The starting point is the `app/` tree at the quiet CPD baseline (the state `quality-gates-4` ends in). Duplication is already taught, so the new material injects other smells, each one caught by exactly one new gate.

**Acceptance Criteria:**

- [ ] sad-workshop-material-quality-gates-holds-copy: `workshop/material/quality-gates-5/` holds a copy of the quiet-baseline `app/` sources with injected smells; `sbt test` passes on it and `just check-redundancies --fail-on-findings` still exits 0.
- [ ] happy-workshop-material-quality-gates-smells-md: `workshop/material/quality-gates-5/SMELLS.md` is a table with one row per injected smell and columns: smell, file and symbol, catching gate (an outer.v21.M2 or outer.v21.M3 gate), minimal fix. The table has at least three rows, each naming a different gate, and at least one row names the outer.v21.M3 architecture gate.
- [ ] sad-test-parses-smells-md-asserts-named: The test parses `SMELLS.md`, asserts each named file and symbol exists in the material, and asserts each named gate is one that outer.v21.M2 or outer.v21.M3 defines. It does not start Claude.

## M2: JVM and sbt quality gates, lesson `quality-gates-5` (Status: PENDING)

**Acceptance Criteria:**

- [ ] happy-material-check-runs-least-three-gates: The material's `just check` runs at least three gates beyond the existing CPD gate, chosen from: cyclomatic-complexity limit, unused-code detection, wartremover, scalafix lint, stricter scalac options. Implementation Details pin each tool and version.
- [ ] sad-gate-fails-message-naming-file-rule: Each gate fails with a message naming the file and rule on the unfixed material, and passes after the `SMELLS.md` fix for its row.
- [ ] happy-gates-deterministic-tree-exit-code-llm: Gates are deterministic: same tree, same exit code. No LLM inside a gate.
- [ ] happy-gate-plugins-libraries-resolve-repo-cache: Gate plugins and libraries resolve from the repo's `.cache/coursier`. `just prepare quality-gates-5` warms that cache, and afterwards `just check` in the sandbox passes with coursier in offline mode (`COURSIER_MODE=offline`).
- [ ] sad-journey-lesson-quality-gates-follows-quality: Journey lesson `quality-gates-5` follows `quality-gates-4` and asks the participant to make `just check` pass; its expected observations name the gates that failed and passed.
- [ ] sad-test-runs-gate-material-expect-fail: The test runs each gate on the material (expect fail), applies the row's fix to a fixture copy (expect pass), and runs the offline check after warming. It does not start Claude.

## M3: Architectural constraint gate, lesson `quality-gates-6` (Status: PENDING)

Package rules enforced by the compiler or a small checker, not by prose.

**Acceptance Criteria:**

- [ ] sad-least-one-package-rule-enforced-material: At least one package rule is enforced on the material (for example: the rendering package must not import the store package; domain types are constructed only inside their companion's smart constructors). Implementation Details name the rule and the mechanism.
- [ ] sad-violation-fails-check-message-naming-rule: A violation fails `just check` with a message naming the rule and the offending file and symbol.
- [ ] sad-smells-md-row-gate-fails-unfixed: The `SMELLS.md` row for this gate fails it on the unfixed material and passes after its fix.
- [ ] happy-journey-lesson-quality-gates-follows-quality: Journey lesson `quality-gates-6` follows `quality-gates-5` and asks the participant to fix the violation.
- [ ] sad-test-covers-failing-passing-fixture-start: The test covers a failing and a passing fixture. It does not start Claude.

## M4: Domain-modelling lesson `modelling-1` (Status: PENDING)

**Acceptance Criteria:**

- [ ] happy-journey-lesson-modelling-follows-quality-gates: Journey lesson `modelling-1` follows `quality-gates-6` and asks the participant to replace one `SMELLS.md` smell with an opaque type and a smart constructor.
- [ ] edge-lesson-uses-sbt-scalac-devshells-default: The lesson uses only sbt and scalac from `devShells.default`. Refined types, if mentioned, are an optional extension using an sbt library dependency.
- [ ] sad-expected-observations-state-constructing-type-outside: Expected observations state that constructing the type outside its smart constructor no longer compiles, so a compile failure or an outer.v21.M3 gate shows success without an LLM.
- [ ] sad-test-searches-journey-lesson-id-opaque: The test searches the journey for the lesson id and the opaque-type and smart-constructor wording, and compiles a fixture that bypasses the constructor (expect failure). It does not start Claude.

## M5: Optional jscpd recipe (Status: PENDING)

Cross-language duplication detection with jscpd, using the Node already in `devShells.outer`.

**Acceptance Criteria:**

- [ ] happy-check-jscpd-runs-pinned-jscpd-version: `just check-jscpd` runs a pinned jscpd version over `app/src`.
- [ ] happy-material-check-journey-lesson-invokes-jscpd: No material `just check` and no journey lesson invokes jscpd.
- [ ] sad-test-asserts-recipe-exists-check-recipe: The test asserts the recipe exists and that no `just check` recipe or journey lesson references jscpd. It does not start Claude.
