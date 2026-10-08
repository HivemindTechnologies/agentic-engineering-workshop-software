# SPEC.v30: Coverage-guided testing agent

Most of the harness peels non-determinism into **deterministic quality gates**. That remains the default. This spec adds a complementary, **opt-in** path: when exploration is what we want — especially inventing edge-case tests — an LLM may run repeatedly so that **the same brief yields different probes**, closing in on uncovered branches and statements over iterations.

Coverage scans supply the deterministic targeting signal. Scala already has a clear path to statement/branch metrics; Python must be pathfound and wired so both languages expose a comparable “uncovered spots” feed. Modes then split information: **whitebox** sees code, coverage, known edge cases, and failed attempts; **blackbox** is **shielded** from that extra knowledge and runs in simulation + sandbox isolation. A separate **howto-replay** mode only re-executes documented `**How to test:**` blocks — it does not invent tests.

**Scope.**

- **Coverage metrics:** Scala product suite (`app/`) and outer Python surfaces that matter for targeting (pathfind pins exact roots). Tiny helper sbt projects are inventory-only unless pathfind shows they dominate.
- **Agent:** a skill and/or recipe that runs modes `replay` | `whitebox` | `blackbox` against a pinned target (spec milestone, package, or CLI surface).
- **Out of scope:** replacing v22 quality profiles; weakening default gates; v26 AC↔test association (complementary — exploratory tests that land should still gain FQ refs under land hygiene); v28 parallel runners (consume them, do not redefine them).

**Design locks.**

- **Gates stay deterministic.** Default `just test` / pre-commit / pre-push do not call the exploratory agent. Exploration is explicit and opt-in.
- **Probabilistic on purpose.** For whitebox/blackbox explore loops, divergent outputs across iterations are a feature (new edge cases), not a flake to erase — provided each landed test itself is deterministic once accepted.
- **Coverage is the compass.** Agent targeting consumes a machine-readable uncovered-spot report from M1-*; it does not invent coverage numbers.
- **Howto-replay adds nothing new.** It only retests what specs already document under `**How to test:**`.
- **Whitebox is information-rich:** source (as allowed), coverage gaps, catalog of known edge cases, and history of failed attempts in the current explore session (and any pinned session store).
- **Blackbox is shielded:** no source tree, no coverage maps, no edge-case catalog, no failed-attempt memory from whitebox or prior blackbox runs unless a tiny **public brief** is explicitly pinned. Runs in **simulated mode + sandbox** so probes stay isolated from the operator’s main tree.
- **Human review before land.** Exploratory outputs do not auto-merge into `tests/` or product suites; M6 pins the accept path and FQ/AC hygiene.
- Prefer **stdlib / already-in-nix / stock sbt plugins** for coverage; new deps only when M0-* documents why.

**Notation.**

- **Uncovered spot** — a machine-readable unit (file/line/branch/statement id — exact schema pinned at implement time) the agent may target.
- **Explore session** — one opt-in run (or bounded iteration loop) of whitebox or blackbox mode.
- **Public brief** — the only optional blackbox context beyond the public CLI/API/docs contract (must not include source or coverage).
- **Howto block** — a `**How to test:**` section under a milestone in `docs/specs/SPEC.*.md` (and later product specs if scoped in).
- Milestone ids: `M0`, `M0-scala`, `M0-python`, `M1-scala`, `M1-python`, `M2-howto-replay`, `M3`, `M4-whitebox`, `M5-blackbox`, `M6` (FQ: `v30.M0`, …).

**Series.** M0 contract → M0-scala / M0-python pathfind → M1-scala / M1-python wire coverage → M2-howto-replay → M3 agent shell → M4-whitebox → M5-blackbox → M6 land hygiene.

## M0: Probabilistic-use contract (Status: IMPLEMENTED)

Pin when probabilistic exploration is allowed, what must stay deterministic, and how explore sessions stop — so later milestones do not blur gates with agents.

**Acceptance Criteria:**

- [x] happy-when-allowed: A checked-in contract note (path pinned at implement time under `docs/`) states that default quality gates remain deterministic and that whitebox/blackbox exploration is opt-in only (named entrypoints TBD in M3).
- [x] happy-when-forbidden: The same note forbids calling the exploratory agent from default pre-commit / pre-push / `unit-tests` gate paths unless an explicit future spec overturns that.
- [x] happy-stop-conditions: The note pins stop conditions for an explore session (at least: max iterations, human abort, and “no new uncovered spots” or equivalent plateau).
- [x] happy-land-requires-review: The note states that proposed tests do not land without human review (M6 owns the mechanics).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the contract note exists and contains the pinned keywords (opt-in, gates deterministic, stop conditions, review). It does not start Claude.

**Implementation Details:**

- Contract: this file's **Reference: Probabilistic-use contract and pathfind** section (M0 section).
- Tests: `tests/v30_coverage_agent_test.py` (`ContractM0`).

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.ContractM0 -v
rg -n 'opt-in|pre-commit|max iterations|human review' docs/specs/SPEC.v30-coverage-guided-testing-agent.md
```

## M0-scala: Pathfind Scala coverage metrics (Status: IMPLEMENTED)

Inventory how to get statement/branch (or equivalent) coverage for `app/` with stock or pinned sbt tooling, and record a baseline report shape for M1-scala.

**Acceptance Criteria:**

- [x] happy-inventory-and-tool: A pathfind artifact (path pinned under `docs/`) names the Scala coverage tool/plugin choice (e.g. scoverage or justified alternative), entrypoints (`sbt` tasks / `just` recipes), and metric kinds available (statement/branch/…).
- [x] happy-baseline-sample: The artifact includes at least one sample coverage summary (or fixture-captured sample) for `app/` under a reproducible procedure.
- [x] happy-uncovered-feed-shape: The artifact sketches the machine-readable uncovered-spot fields M1-scala must emit for the agent (enough for targeting; exact schema may tighten at M1).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the Scala pathfind sections / pinned keywords exist. It does not start Claude.

**Implementation Details:**

- Pathfind in this file's **Reference: Probabilistic-use contract and pathfind** section (Scala section): **sbt-scoverage**, Cobertura → JSON spots; outer helpers deferred.
- Sample: `tests/fixtures/v30/scala-spots-sample.json`.
- Tests: `PathfindScalaM0`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.PathfindScalaM0 -v
```

## M0-python: Pathfind Python coverage metrics (Status: IMPLEMENTED)

Python needs an explicit pathfind: outer `nix develop .#outer` is plain `python3` today, so the tool, Nix dep story, and roots under test must be decided before wiring.

**Acceptance Criteria:**

- [x] happy-inventory-and-tool: A pathfind artifact (same file with a Python section or a sibling) names the coverage tool choice, whether a Nix/package dep is required, and why stdlib alone is insufficient if a dep is added.
- [x] happy-roots-pinned: The artifact pins which trees are in scope for targeting (e.g. `scripts/`, selected packages — not necessarily every workshop path) and which are deferred.
- [x] happy-baseline-sample: At least one sample coverage summary (or fixture-captured sample) under a reproducible procedure.
- [x] happy-uncovered-feed-shape: The artifact sketches uncovered-spot fields aligned enough with M0-scala that M3 can consume one agent-facing format (adapters allowed).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the Python pathfind sections / pinned keywords exist. It does not start Claude.

**Implementation Details:**

- Pathfind: prefer coverage.py when importable; else stdlib AST inventory fallback. Roots: `scripts/`.
- Sample: `tests/fixtures/v30/python-spots-sample.json`.
- Tests: `PathfindPythonM0`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.PathfindPythonM0 -v
```

## M1-scala: Wire Scala coverage scan (Status: IMPLEMENTED)

Implement the M0-scala decision so a deterministic command produces an uncovered-spot report the agent can read.

**Acceptance Criteria:**

- [x] happy-scan-command: A documented command or `just` recipe (path pinned at implement time) runs coverage for `app/` and exits non-zero only on tool failure (soft uncovered reporting by default — not a quality-gate hard fail unless opted in later).
- [x] happy-machine-readable-spots: The scan writes or prints a machine-readable uncovered-spot list matching the M0-scala feed shape (schema pinned at implement time).
- [x] happy-deterministic-fixture: A fixture or unit test runs the scanner against a tiny pinned Scala sample (or recorded fixture output) and asserts spot fields parse. It does not start Claude.
- [x] happy-no-default-gate: The default quality map / pre-commit path does not invoke this scan as a hard gate unless an explicit opt-in is documented.

**Implementation Details:**

- Plugin: `app/project/plugins.sbt` → `sbt-scoverage` 2.2.2; `coverageFailOnMinimum := false` in `app/build.sbt`.
- CLI: `scripts/coverage-scan scala` / `just coverage-scan-scala`; schema in `scripts/uncovered_spots.py`.
- Fixtures: `tests/fixtures/v30/scala-spots-sample.json`, `cobertura-sample.xml`.
- Tests: `ScanScalaM1`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.ScanScalaM1 -v
scripts/coverage-scan scala --fixture tests/fixtures/v30/scala-spots-sample.json | head
```

## M1-python: Wire Python coverage scan (Status: IMPLEMENTED)

Same for Python per M0-python.

**Acceptance Criteria:**

- [x] happy-scan-command: A documented command or `just` recipe runs coverage for the pinned Python roots and soft-reports uncovered spots by default.
- [x] happy-machine-readable-spots: Emits a machine-readable uncovered-spot list (adapter to the shared agent-facing format if needed).
- [x] happy-deterministic-fixture: A fixture or unit test covers parse/shape (and a tiny sample tree or fixture output). It does not start Claude.
- [x] happy-no-default-gate: Default quality gates do not hard-fail on uncovered spots unless explicitly opted in.

**Implementation Details:**

- CLI: `scripts/coverage-scan python` / `just coverage-scan-python` (coverage.py or AST inventory fallback).
- Tests: `ScanPythonM1`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.ScanPythonM1 -v
scripts/coverage-scan python --fixture tests/fixtures/v30/python-spots-sample.json | head
```

## M2-howto-replay: Retest documented How-to-test blocks (Status: IMPLEMENTED)

Re-execute (or dry-validate then execute under a safe profile) what milestones already document under `**How to test:**`. This mode **does not add** new tests or edge cases; it only checks that documented recipes still work.

**Acceptance Criteria:**

- [x] happy-extract-howto: A deterministic helper extracts fenced shell commands from `**How to test:**` blocks in a pinned spec scope (`docs/specs/SPEC.*.md` at minimum).
- [x] happy-replay-runs: A documented entrypoint replays those commands (cwd/rules pinned) and reports pass/fail per milestone or block.
- [x] happy-adds-nothing: The contract/docs for this mode state that replay does not invent tests, does not consult coverage for new targets, and does not write new test files.
- [x] happy-unit-or-fixture: Fixtures cover extraction of a sample howto block and a fake replay pass/fail; the automated test does not start Claude.
- [x] sad-missing-howto: When a targeted milestone has no `**How to test:**` block, replay reports a clear skip/miss (behavior pinned) rather than inventing commands.

**Implementation Details:**

- `scripts/howto_replay.py`, CLI `scripts/howto-replay` / `just howto-replay`; default dry-run, `--execute` to run.
- Missing howto → status `miss`.
- Tests: `HowtoReplayM2` + `tests/fixtures/v30/sample-spec.md`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.HowtoReplayM2 -v
scripts/howto-replay extract tests/fixtures/v30/sample-spec.md
scripts/howto-replay run tests/fixtures/v30/sample-spec.md --milestone M1; echo exit:$?
```

## M3: Testing-agent shell — modes and loop (Status: IMPLEMENTED)

Ship the operator-facing skill and/or recipe that selects `replay` | `whitebox` | `blackbox`, bounds the loop, and stops per M0 — without yet requiring full whitebox/blackbox intelligence (those specialize in M4/M5).

**Acceptance Criteria:**

- [x] happy-mode-entrypoint: A skill and/or `just` recipe exposes modes `replay`, `whitebox`, and `blackbox` (names pinned) and documents that exploration is opt-in.
- [x] happy-loop-bounds: The shell enforces M0 stop conditions (max iterations at minimum) and records iteration count in a session log path pinned at implement time.
- [x] happy-replay-delegates: `replay` mode delegates to M2-howto-replay behavior (no coverage-driven invention).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the skill/recipe surface and mode names exist; loop-bound parsing is tested without starting Claude.
- [x] sad-unknown-mode: An unknown mode fails closed with a clear error.

**Implementation Details:**

- Skill: `.claude/skills/testing-agent/SKILL.md`.
- CLI: `scripts/testing-agent` / `just testing-agent`; sessions under `.cache/testing-agent/sessions/`.
- Tests: `AgentShellM3`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.AgentShellM3 -v
scripts/testing-agent modes
just skill-check
```

## M4-whitebox: Whitebox explore mode (Status: IMPLEMENTED)

Whitebox may see **all** useful internal context: code (as allowed by the sandbox grant), coverage uncovered spots, known edge cases, and failed attempts — so each iteration can aim at a new gap.

**Acceptance Criteria:**

- [x] happy-context-bundle: Whitebox mode supplies the agent context bundle including source roots (pinned), current uncovered-spot feed from M1-*, a known-edge-case list (source pinned), and failed-attempt history for the current session.
- [x] happy-targets-coverage: Each iteration records which uncovered spot(s) it aimed at; the session log shows diversity across iterations when multiple spots exist (fixture with a fake agent allowed).
- [x] happy-failed-attempts-visible: A failed probe remains visible to later iterations in the same session (fixture proves the history file/API is consulted).
- [x] happy-unit-or-fixture: Fixtures cover context-bundle shape and history accumulation without starting Claude.
- [x] sad-no-silent-blackbox-bleed: A test asserts whitebox session artifacts are not the default input path for blackbox mode (M5).

**Implementation Details:**

- Context assembly in `scripts/testing_agent.py` (`whitebox_context`, `whitebox_iteration`).
- Edge catalog: this file's **Reference: Known edge cases (whitebox)** section.
- Tests: `WhiteboxM4`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.WhiteboxM4 -v
scripts/testing-agent whitebox --spots tests/fixtures/v30/python-spots-sample.json --max-iter 2 --once
```

## M5-blackbox: Shielded blackbox explore in sim + sandbox (Status: IMPLEMENTED)

Blackbox must **not** receive whitebox’s extra knowledge. It probes the public surface inside **simulation + sandbox** isolation so failures are observable without racing the main working tree.

**Acceptance Criteria:**

- [x] happy-shielded-context: Blackbox mode’s allowed context is only the public contract (CLI/API/docs brief) plus optional public brief; fixtures assert absence of source trees, coverage feeds, edge-case catalogs, and whitebox failed-attempt stores from the prompt/context assembly.
- [x] happy-sim-sandbox: Blackbox runs under a documented simulated/sandbox path (reuse or adapt v2 simulation / nono isolation — exact entrypoint pinned) so the operator’s primary tree is not the mutable workspace.
- [x] happy-fresh-session: By default each blackbox session starts without prior explore failure memory; any retention requires an explicit flag documented as breaking the default shield.
- [x] happy-unit-or-fixture: Fixtures cover shielded context assembly and sandbox cwd/config; they do not start Claude.
- [x] sad-reject-whitebox-injection: If whitebox artifact paths are passed into blackbox context assembly, the mode fails closed or strips them (behavior pinned) and a test covers that case.

**Implementation Details:**

- Shielded `blackbox_context`; sandbox `.cache/testing-agent/blackbox-sandbox/`; `--retain-failures` opt-in.
- Injection of whitebox keys fails closed.
- Tests: `BlackboxM5`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.BlackboxM5 -v
scripts/testing-agent blackbox --brief 'list todos'
```

## M6: Land and gate hygiene (Status: IMPLEMENTED)

Accepted exploratory tests enter the suite only through a reviewed path that preserves deterministic gates and v26-style identity links where applicable.

**Acceptance Criteria:**

- [x] happy-review-before-land: Documented land steps require human accept; no recipe auto-copies agent output into `tests/` or `app/src/test` without that step.
- [x] happy-deterministic-once-landed: The land docs state that a landed test must be deterministic (no live LLM call inside the test).
- [x] happy-fq-hygiene: When the landed test claims a spec AC, it follows the v26 description/FQ convention (or documents deferral until the owning milestone exists).
- [x] happy-gates-unchanged-by-default: Landing docs / tests assert default quality-map gate ids are unchanged by this spec’s explore path (no silent new hard coverage gate).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the land checklist / skill text contains the pinned rules. It does not start Claude.

**Implementation Details:**

- Land rules in this file's **Reference: Probabilistic-use contract and pathfind** section (M6) and skill hard rules.
- Quality-map gate ids asserted unchanged in `LandM6`.
- Tests: `LandM6`.

**How to test:**

```sh
python3 -m unittest tests.v30_coverage_agent_test.LandM6 -v
scripts/spec-check docs/specs/SPEC.v30-coverage-guided-testing-agent.md
```

## Reference: Probabilistic-use contract and pathfind

Opt-in exploration beside deterministic quality gates. Default `just test`,
pre-commit, pre-push, and the `unit-tests` gate **must not** call this agent.

### Probabilistic-use contract (M0)

| Rule | Pin |
| --- | --- |
| Gates stay **deterministic** | quality-map runners never invoke `scripts/testing-agent` |
| Exploration is **opt-in** | entrypoints: `just testing-agent …`, `scripts/testing-agent`, skill `testing-agent` (M3) |
| Forbidden from default hooks | pre-commit / pre-push / `unit-tests` must not call the exploratory agent unless a future spec overturns this |
| Stop conditions | **max iterations** (default 3, `--max-iter`), **human abort**, **plateau** when no new uncovered spots remain |
| Land requires **human review** | proposed tests do not land without human accept (M6) |

### Scala coverage pathfind (M0-scala)

| Item | Pin |
| --- | --- |
| Tool | **sbt-scoverage** (`org.scoverage` plugin) on `app/` |
| Entrypoints | `sbt -batch coverage test coverageReport` in `app/`; outer wrapper `scripts/coverage-scan scala` / `just coverage-scan-scala` |
| Metrics | statement (+ branch when Cobertura marks `branch=true`) |
| Outer helpers | `scripts/spec-check-scala` **deferred** (non-dominant wall-clock) |
| Uncovered feed | JSON `{version:1, language:"scala", spots:[{file,line,kind,id}]}` |

#### Baseline sample (fixture-captured)

See `tests/fixtures/v30/scala-spots-sample.json` — 2 uncovered statement spots under a toy path. Live `app/` scans write the same shape via Cobertura parse after scoverage.

### Python coverage pathfind (M0-python)

| Item | Pin |
| --- | --- |
| Tool | Prefer **coverage.py** when `import coverage` works; else **stdlib AST inventory** fallback (lists executable lines as soft candidates) |
| Nix | `coverage` is optional in `.#outer`; stdlib fallback keeps the shell usable without a new hard dep. Prefer adding `python3Packages.coverage` when operators want real hit maps. |
| Why not stdlib alone for hits | CPython has no built-in statement coverage report; AST inventory cannot know which lines ran. |
| Roots in scope | `scripts/` (outer harness). Deferred: `workshop/`, `presentation/`, full `tests/` as *source under test*. |
| Uncovered feed | same JSON shape with `language:"python"` (adapters unnecessary if both emit `spots`) |

#### Baseline sample (fixture-captured)

See `tests/fixtures/v30/python-spots-sample.json`.

### Shared uncovered-spot schema

```json
{
  "version": 1,
  "language": "python|scala|fixture",
  "source": "optional collector id",
  "spots": [
    {"file": "scripts/foo.py", "line": 10, "kind": "statement", "id": "scripts/foo.py:10:statement"}
  ]
}
```

Soft by default: uncovered spots never hard-fail quality gates.

### Howto-replay (M2)

- Extract / dry-run / `--execute` via `scripts/howto-replay` and `testing-agent replay`.
- **Adds nothing:** does not invent tests, does not consult coverage for new targets, does not write new test files.
- Missing howto for a targeted milestone → status `miss` (not invented commands).

### Modes (M3+)

| Mode | Context |
| --- | --- |
| `replay` | howto blocks only |
| `whitebox` | source roots, uncovered spots, edge-case catalog, failed attempts |
| `blackbox` | public brief + sim sandbox only; **shielded** from whitebox knowledge |

Session logs: `.cache/testing-agent/sessions/<mode>/<id>/` (gitignored via `.cache/`).

Blackbox sandbox: `.cache/testing-agent/blackbox-sandbox/` (isolated; not the primary tree).

Default blackbox sessions are **fresh** (no failure memory). `--retain-failures` explicitly breaks that shield.

### Land and gate hygiene (M6)

1. **Human accept** / human review before any copy into `tests/` or `app/src/test`.
2. Landed tests must be **deterministic** — **no live LLM** call inside the test.
3. When claiming a spec AC, follow v26 **FQ** / description convention (or document deferral).
4. Default **quality-map** gate ids stay unchanged — no silent new hard coverage gate from this explore path.
5. No recipe auto-lands agent output without the human accept step.

## Reference: Known edge cases (whitebox)

Whitebox sessions may read this file. Blackbox must not.

- empty input
- unicode paths
- concurrent writers on the same store path
- missing config file
