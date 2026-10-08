# SPEC.v28: Parallel test execution (wall-clock)

Outer and product checks spend wall-clock time with the CPU mostly idle: Python `unittest` and sbt/munit run suites serially (or without an intentional parallel unit path). Pre-commit alone currently sits near **~150–175s** of serial unit work before a commit lands. This spec **captures that baseline first**, then pathfinds and wires unit-style tests to fan out across cores — capped at a documented max parallelism — while integration / live / shared-resource tests stay **serial** (or isolated).

**Why before v26.M7.** Migrating outer specs (AC slugs + test refs) means many commits and many full-suite waits. Parallel unit execution should land **before** that churn so each migration commit is cheaper to land.

**Scope.**

- **Python (outer harness):** `just test`, and the quality-gate runners that invoke unit tests (`scripts/quality_gates.py` `unit-tests` / related paths). Default target is the repo-root `tests/` tree discovered today.
- **Scala (product):** `app/` `sbt test` / `just check` in the develop sandbox. Tiny outer sbt helpers (e.g. `scripts/spec-check-scala`) are in scope for M0-scala inventory only; they need parallel wiring only if pathfind shows they dominate wall-clock.
- **Hook wall-clock (baseline only):** capture the human-facing wait for a green pre-commit unit-tests slice (or full pre-commit when that is the dominant wait). Wiring hook parallelism beyond the unit-tests gate is out of scope unless M0 pathfind proves otherwise.
- **Out of scope:** workshop `just validate` / participant-session fork parallelism (already decided serial elsewhere); changing which gates run (v22 profiles); AC↔test bridge / M7 backfill (v26).

**Design locks.**

- Goal metric is **wall-clock** for the default check paths humans wait on, not CPU-seconds.
- **Max parallelism started at 4; Python default is now 8.** M0/M1 used `min(4, available_cpus)`. M2-python-headroom raised the Python default to `min(8, available_cpus)` after a checked-in worker sweep. Override remains `HIVEMIND_TEST_WORKERS`. Scala product cap stays at 4.
- **Unit-style = parallel by default** (within the max). Tests that only use process-local state and unique temp dirs are parallel-safe.
- **Integration / live / shared-resource = serial.** Anything matching today’s quality-map `live` id rule, or that touches shared cwd, shared git state, fixed global paths, or non-unique env, stays in a serial bucket (or is explicitly isolated per worker). Pathfind may widen the serial set; it must not shrink the live rule without a tested replacement.
- **Baseline before wire.** Dedicated M0-baseline-* milestones check in reproducible serial timings first. Pathfind (M0-python / M0-scala) may refine methodology but must not erase the reference numbers. M1-* implement against those baselines — no speculative pytest migration or sbt plugin until pathfind records the decision.
- Prefer **stdlib / already-in-nix** tooling when it meets the wall-clock goal. Adding a Nix/Python or sbt dependency is allowed only when M0 documents why stdlib/sbt defaults are insufficient.

**Notation.**

- **Parallel-safe** — may run concurrently with other parallel-safe tests (up to the max worker count).
- **Serial-required** — must not overlap other tests that share its resource class (live suite, shared filesystem fixture, etc.).
- **Baseline artifact** — checked-in timing record in this file's **Reference: Baseline timings** section (pinned in M0-baseline-*).
- **Pathfind artifact** — short checked-in decision note in this file's **Reference: Pathfind decisions** section that M1 consumes.
- Milestone ids use kebab language tags: `M0-baseline-python`, `M0-baseline-scala`, `M0-baseline-hooks`, `M0-python`, `M0-scala`, `M1-python`, `M1-scala`, `M2-python-headroom`, `M3-python-shard-balance` (FQ: `v28.M0-baseline-python`, …).

**Series.** M0-baseline-* (capture serial reference) → M0-python / M0-scala pathfind → M1-python / M1-scala wire (max **4**) → M2-python-headroom (default **8** + sweep) → M3-python-shard-balance (beyond static sharding).

## M0-baseline-python: Capture serial outer unit-test wall-clock (Status: IMPLEMENTED)

Freeze a reproducible **before** number for the outer Python unit suite so later parallel work has something to beat — and so directors can see whether 4-way fan-out actually shortens the wait.

**Acceptance Criteria:**

- [x] happy-procedure-pinned: A checked-in baseline artifact (path pinned at implement time in this file's **Reference: Baseline timings** section (formerly a sibling under `docs/`)) documents the exact commands, cwd, shell (`HIVEMIND_SHELL=outer` / `nix develop .#outer`), and machine caveats for measuring `just test` and/or the `unit-tests` quality-gate path **as they run today (serial)**.
- [x] happy-number-recorded: The same artifact records at least one measured wall-clock sample (seconds) for that path, with date/stamp and how many times it was run (single sample allowed if the procedure says so; prefer ≥2 samples with min/median when cheap).
- [x] happy-reference-contract: The artifact states that this number is the **optimization reference** for M1-python (success = wall-clock strictly below baseline under the same procedure, or a documented exception if hardware differs).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the artifact exists and contains pinned keywords (procedure, wall-clock, reference). It does not start Claude.

**Implementation Details:**

- Artifact: this file's **Reference: Baseline timings** section (Python).
- Samples (2026-10-07): `just test` / discover **159.52s**; unit-tests gate **157.37s**. Primary M1-python reference: **157.37s**.
- Tests: `tests/v28_parallel_baseline_test.py` (`BaselinePythonM0`).

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_baseline_test.BaselinePythonM0 -v
rg -n '159.52|157.37|optimization reference' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M0-baseline-scala: Capture serial app sbt-test wall-clock (Status: IMPLEMENTED)

Same idea for the product suite in `app/`.

**Acceptance Criteria:**

- [x] happy-procedure-pinned: The baseline artifact (same file with a clear Scala section, or a sibling path pinned at implement time) documents how to measure `sbt test` and/or `just check`’s test portion in `app/` under today’s settings (serial or stock sbt defaults).
- [x] happy-number-recorded: At least one measured wall-clock sample is recorded with date/stamp.
- [x] happy-reference-contract: The artifact states this number is the optimization reference for M1-scala.
- [x] happy-unit-or-fixture: A unit or fixture test asserts the Scala baseline section / keywords exist. It does not start Claude.

**Implementation Details:**

- Same artifact, Scala section: `sbt -batch test` in `app/` → **2.80s** real (2026-10-07).
- Tests: `BaselineScalaM0`.

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_baseline_test.BaselineScalaM0 -v
rg -n '2.80|M1-scala' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M0-baseline-hooks: Capture human-facing pre-commit wait (Status: IMPLEMENTED)

Commits are where directors feel the serial tax most. Capture the wait for the unit-tests slice of pre-commit (or full pre-commit if that is simpler and still attributable).

**Acceptance Criteria:**

- [x] happy-procedure-pinned: The baseline artifact documents how to measure the pre-commit **unit-tests** gate wall-clock (preferred), or full `git commit` hook time with a clear note of what else is included; cwd/shell pinned.
- [x] happy-number-recorded: At least one measured sample is recorded (the ~150–175s class of wait is expected today; exact number is whatever the procedure yields).
- [x] happy-ties-to-python-baseline: The artifact relates this number to M0-baseline-python (same suite vs broader hook) so M1-python improvements can be interpreted against commit wait.
- [x] happy-unit-or-fixture: A unit or fixture test asserts the hooks baseline section / keywords exist. It does not start Claude.

**Implementation Details:**

- Hooks section ties unit-tests gate **157.37s** to M0-baseline-python; full pre-commit observations **153–176s** the same evening.
- Tests: `BaselineHooksM0`.

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_baseline_test.BaselineHooksM0 -v
rg -n 'pre-commit|Tie to Python' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M0-python: Pathfind parallel unit tests for the outer harness (Status: IMPLEMENTED)

Inventory the Python suite, classify race risk, choose a parallel runner that fits `nix develop .#outer` (plain `python3` today), and bind the plan to the M0-baseline-python reference — including the **max parallelism = 4** starting policy.

**Acceptance Criteria:**

- [x] happy-inventory-and-classify: A checked-in pathfind artifact (path pinned at implement time under `docs/`) lists the outer discovery command (`unittest discover` / `just test`), a classification of modules or test-id patterns into **parallel-safe** vs **serial-required**, and explicitly keeps today’s `live`-in-id rule in the serial bucket unless a tested replacement is named.
- [x] happy-runner-decision: The same artifact pins one concrete parallel approach for unit tests (e.g. process-pool over discovered cases, or another stdlib-first option) and states why it fits the outer shell’s Python without a silent pytest dependency; if a new Nix/package dep is required, the artifact names it and why stdlib was insufficient.
- [x] happy-max-parallelism-4: The artifact pins default max workers to **4** (or `min(4, cpus)`) and names the env/flag that overrides it; raising the default above 4 is explicitly deferred.
- [x] happy-baseline-link: The artifact links to (or embeds) the M0-baseline-python reference number and restates the “beat this wall-clock” contract for M1-python.
- [x] happy-race-risks-named: The artifact names the shared-resource failure modes that force serial execution (at least: shared cwd mutation, fixed paths under the repo, overlapping env that is not worker-scoped).
- [x] happy-unit-or-fixture: A unit or fixture test asserts the artifact path exists and contains the required section headings / pinned keywords (inventory, classification, runner decision, max parallelism, baseline link, race risks). It does not start Claude.

**Implementation Details:**

- Artifact: this file's **Reference: Pathfind decisions** section (Python).
- Runner: stdlib process pool / `ProcessPoolExecutor` over modules; env `HIVEMIND_TEST_WORKERS`; default `min(4, cpu_count)`.
- Serial: substring `live` in test id (current gate rule) plus shared-resource risks listed in the artifact.
- Tests: `tests/v28_parallel_pathfind_test.py` (`PathfindPythonM0`).

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_pathfind_test.PathfindPythonM0 -v
rg -n 'HIVEMIND_TEST_WORKERS|157.37|ProcessPoolExecutor' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M0-scala: Pathfind parallel unit tests for the Scala product suite (Status: IMPLEMENTED)

Inventory `app/` (and any other sbt suites that matter for check time), learn what sbt/munit already do for concurrency, and pin how unit suites become parallel (within max 4) while integration-style suites stay serial or forked.

**Acceptance Criteria:**

- [x] happy-inventory-and-classify: A checked-in pathfind artifact (path pinned at implement time under `docs/`, may be the same file as M0-python with a clear Scala section, or a sibling) lists the Scala check entrypoints (`app` `sbt test` / `just check`), the test frameworks in use (munit / munit-cats-effect / …), and a classification of suites (or tags) into **parallel-safe** vs **serial-required**.
- [x] happy-runner-decision: The same artifact pins the sbt/munit knobs to use (e.g. `Test / parallelExecution`, fork settings, munit tags/serial suites) and notes current defaults if already parallel-but-underused; any plugin or extra dependency is justified against stock sbt/munit.
- [x] happy-max-parallelism-4: The artifact pins how the **4**-worker (or equivalent) cap is expressed for Scala/sbt and the override mechanism; raising the default above 4 is deferred.
- [x] happy-baseline-link: The artifact links to the M0-baseline-scala reference and restates the beat-baseline contract for M1-scala.
- [x] happy-outer-sbt-scope: The artifact states whether outer helper projects (e.g. `scripts/spec-check-scala`) need parallel wiring in M1-scala or are explicitly deferred as non-dominant.
- [x] happy-unit-or-fixture: A unit or fixture test asserts the Scala pathfind sections / pinned keywords exist. It does not start Claude.

**Implementation Details:**

- Same pathfind file, Scala section: stock `Test / parallelExecution`, cap at 4; `scripts/spec-check-scala` deferred.
- Baseline link: beat **2.80s** real.
- Tests: `PathfindScalaM0`.

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_pathfind_test.PathfindScalaM0 -v
rg -n 'parallelExecution|spec-check-scala|2.80' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M1-python: Wire parallel unit tests into outer checks (Status: IMPLEMENTED)

Implement the M0-python decision so default unit runs use up to **4** workers, serial/live tests do not overlap unsafe peers, and quality gates / `just test` pick up the faster path.

**Acceptance Criteria:**

- [x] happy-default-unit-parallel: The default outer unit-test entrypoints (`just test` and the `unit-tests` quality-gate path) run parallel-safe tests concurrently per the M0-python runner decision, with default max parallelism **4**, without requiring the operator to pass a worker count.
- [x] happy-serial-live-bucket: Tests classified serial-required (including ids containing `live` under today’s rule, plus any extra patterns pinned by M0-python) run without overlapping other serial-required tests; parallel workers do not race them.
- [x] happy-worker-override: An env var or flag (name pinned at implement time) overrides worker count (including values above 4 for experiments); invalid values fail closed with a clear error.
- [x] happy-beats-baseline: Re-measure wall-clock with the M0-baseline-python procedure; record the new number next to the baseline (artifact update or Implementation Details). The new number is strictly lower than the baseline under the same procedure, or a documented hardware/exception note explains why not.
- [x] happy-wallclock-or-concurrency-proof: A deterministic test proves concurrent execution of at least two parallel-safe fixtures (e.g. overlapping lifetimes or a concurrency probe), and documents how an operator re-measures wall-clock against the baseline. It does not start Claude.
- [x] sad-shared-resource-stays-serial: A fixture or unit test shows a serial-marked / live-style case is not scheduled onto the parallel unit pool in a way that would overlap another serial peer (scheduling assertion or equivalent). It does not start Claude.

**Implementation Details:**

- Runner: `scripts/run_unit_tests.py` (+ `scripts/run-unit-tests` shim). `just test` → `--all`; `quality_gates` unit-tests → default (non-live) parallel path.
- Env: `HIVEMIND_TEST_WORKERS` (default `min(4, cpus)`).
- Re-measure: **48.53s** vs baseline **157.37s** (~3.2×) recorded in this file's corresponding **Reference** section.
- Probes: `tests/v28_parallel_probe_{a,b}_test.py`; tests: `tests/v28_parallel_runner_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v28_parallel_runner_test.ParallelRunnerM1 -v
/usr/bin/time -p python3 scripts/run_unit_tests.py
rg -n '48.53|157.37' docs/specs/SPEC.v28-parallel-test-execution.md
```

## M1-scala: Wire parallel unit tests into the product check (Status: IMPLEMENTED)

Implement the M0-scala decision in `app/` (and any suites M0-scala did not defer) so `sbt test` / `just check` use parallel unit execution (capped per M0-scala, starting at 4) without racing serial suites.

**Acceptance Criteria:**

- [x] happy-default-unit-parallel: `app` test settings apply the M0-scala parallel knobs so parallel-safe suites may run concurrently under `sbt test` / `just check` without an extra operator flag, respecting the pinned max parallelism (start at 4).
- [x] happy-serial-suites-honored: Suites (or tags) marked serial-required by M0-scala do not run overlapping each other; the marker mechanism is documented in the pathfind artifact or a short adjacent note updated by this milestone.
- [x] happy-beats-baseline: Re-measure with the M0-baseline-scala procedure; record the new number; strictly below baseline or documented exception.
- [x] happy-wallclock-or-concurrency-proof: A deterministic test or checked config fixture proves the parallel settings are active (config assertion and/or a concurrency-safe probe suite), and documents how to re-measure wall-clock against the baseline. It does not start Claude.
- [x] happy-deferred-outer-helpers: If M0-scala deferred outer helper sbt projects, this milestone either leaves them untouched with a cited deferral sentence still true, or wires them only when M0-scala required it — no silent scope creep.
- [x] sad-no-silent-global-race: A fixture or unit test covers at least one failure mode called out in M0-scala (e.g. missing serial tag on a shared-temp suite) so the serial contract cannot be dropped unnoticed. It does not start Claude.

**Implementation Details:**

- `app/build.sbt`: `Test / parallelExecution := true`, `Global / concurrentRestrictions += Tags.limit(Tags.Test, 4)`.
- Serial marker pinned in pathfind: prefer unique temps; else `Tags.Exclusive` / custom tag limit 1. No serial-required suites today.
- Re-measure: warm real **2.80 / 2.89 / 2.93s** vs baseline **2.80s** — **startup dominates** exception recorded in this file's corresponding **Reference** section; sbt-reported test Total time stays ~1s; no real regression.
- Outer helpers: `scripts/spec-check-scala` left untouched (deferred).
- Tests: `tests/v28_scala_parallel_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v28_scala_parallel_test.ScalaParallelM1 -v
cd app && sbt -batch 'show Test / parallelExecution' 'show Global / concurrentRestrictions'
/usr/bin/time -p sbt -batch test
rg -n 'M1-scala re-measure|startup dominates|Tags.limit' docs/specs/SPEC.v28-parallel-test-execution.md app/build.sbt
```

## M2-python-headroom: Raise default workers and record the sweep (Status: IMPLEMENTED)

Document that sharding is **static** round-robin, check in the 4/6/8 worker sweep, and raise the Python default to **8** now that headroom is measured. Record that further gains need better balance — not only a higher N.

**Acceptance Criteria:**

- [x] happy-sharding-named-static: Pathfind (or baseline) states the current strategy is **static** round-robin module sharding (not dynamic / work-stealing), naming the runner.
- [x] happy-worker-sweep-recorded: Baseline artifact records wall-clock for workers **4**, **6**, and **8** under the unit-tests gate procedure, with date and machine CPU count.
- [x] happy-default-raised-to-8: Default `HIVEMIND_TEST_WORKERS` / `DEFAULT_MAX_WORKERS` is **8** (`min(8, cpus)`); override and fail-closed invalid values still work.
- [x] happy-intent-for-further-gains: Spec or pathfind states that ~6× vs the 157.37s baseline is not yet reached and points at M3-python-shard-balance for balance / fat-module work.
- [x] happy-unit-or-fixture: A unit test asserts default max workers is 8 and the sweep table keywords exist in the baseline artifact. It does not start Claude.

**Implementation Details:**

- Runner: `DEFAULT_MAX_WORKERS = 8`; docstring names static round-robin.
- Sweep (2026-10-07, 12 CPUs): 4→46.00s, 6→51.14s, 8→32.60s vs 157.37s (~4.8× at 8).
- Docs: this file's corresponding **Reference** section (M2 section), this file's corresponding **Reference** section (sharding + default 8).
- Tests: `tests/v28_python_headroom_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v28_python_headroom_test.PythonHeadroomM2 -v
rg -n 'static|32.60|DEFAULT_MAX_WORKERS|M3-python-shard-balance' docs/specs/SPEC.v28-parallel-test-execution.md scripts/run_unit_tests.py
```

## M3-python-shard-balance: Improve beyond static round-robin (Status: IMPLEMENTED)

Static module round-robin leaves wall-clock on the slowest shard (6 workers can regress vs 4). Improve assignment or suite shape so default-8 (or similar) moves closer to the ~6× class without raising the default again as the first lever.

**Acceptance Criteria:**

- [x] happy-strategy-beyond-static: Pathfind (or Implementation Details) pins a replacement or augmentation — e.g. duration-aware packing, work-stealing / dynamic queue, and/or splitting fat modules — and states why it beats static round-robin for this suite.
- [x] happy-beats-static-eight: Re-measure the unit-tests gate at the then-default worker count; record the number; it is strictly below the M2 **32.60s** eight-worker sample under the same procedure, or a documented exception explains why not.
- [x] happy-skew-visible: Runner or tests expose per-shard (or per-module) timing so operators can see imbalance without starting Claude.
- [x] happy-default-policy-unchanged-or-justified: Default max stays **8** unless a new sweep justifies a change; any default change is recorded next to the M2 table.
- [x] sad-no-silent-serial-shrink: Live / serial-required bucketing is not weakened to chase wall-clock; a test still keeps a known `live` module out of the parallel pool.
- [x] happy-unit-or-fixture: A unit or fixture test covers the new strategy pin and the beat-M2 contract keywords. It does not start Claude.

**Implementation Details:**

- Strategy: `SHARD_STRATEGY = "dynamic-per-module"` — one ProcessPoolExecutor task per module; idle workers pull next (work-stealing style). `shard()` kept for comparison.
- Skew: default quiet summary (`slowest modules:`); `HIVEMIND_TEST_VERBOSE=1` for per-module `finished in …s` lines.
- Re-measure (8 workers): **31.13 / 31.90 / 32.01s** — below M2 **32.60s**. Bound by `store_name_test` ~30s; default remains **8**.
- Tests: `tests/v28_python_shard_balance_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v28_python_shard_balance_test.PythonShardBalanceM3 -v
/usr/bin/time -p python3 scripts/run_unit_tests.py
rg -n 'dynamic-per-module|M3-python-shard-balance re-measure|below M2|slowest modules' docs/specs/SPEC.v28-parallel-test-execution.md scripts/run_unit_tests.py
```

## Reference: Baseline timings

Serial wall-clock **optimization reference** for outer.v28. Capture date: **2026-10-07**.
Machine: developer laptop (darwin); shell: `HIVEMIND_SHELL=outer` (or `nix develop .#outer`).
Times are wall-clock (`/usr/bin/time -p` → `real`). Cool cache assumed (no cold coursier/nix).

These numbers are the **reference** M1-python / M1-scala must beat under the same procedure
(or document a hardware/exception note). Default max workers started at **4** (M1);
raised to **8** after the worker sweep in M2-python-headroom.

---

### Python (outer.v28.M0-baseline-python)

#### Procedure

1. `cd` to the outer repo root.
2. Ensure director shell: `export HIVEMIND_SHELL=outer` (or enter `nix develop .#outer`).
3. Measure **serial** unit discovery (same command as `just test`):

```sh
/usr/bin/time -p python3 -m unittest discover -s tests -p '*_test.py'
```

4. Optionally measure the pre-commit **unit-tests** gate (excludes ids containing `live`):

```sh
/usr/bin/time -p python3 <<'PY'
import importlib.util, sys
from pathlib import Path
root = Path('.').resolve()
path = root / 'scripts' / 'quality_gates.py'
spec = importlib.util.spec_from_file_location('quality_gates', path)
mod = importlib.util.module_from_spec(spec)
sys.modules['quality_gates'] = mod
spec.loader.exec_module(mod)
sys.exit(mod.run_unittest_filter(root, want_live=False))
PY
```

#### Wall-clock samples (2026-10-07)

| path | samples (real s) | notes |
| --- | --- | --- |
| `unittest discover` (`just test`) | **159.52** (n=1) | 488 tests, 2 skipped |
| `unit-tests` gate (`want_live=False`) | **157.37** (n=1) | same suite class; live ids filtered out |

**Optimization reference for M1-python:** beat **157.37s** on the unit-tests gate procedure (primary), and/or **159.52s** on `just test`, under the same shell and a warm tree.

#### M1-python re-measure (2026-10-07)

| path | samples (real s) | notes |
| --- | --- | --- |
| `python3 scripts/run_unit_tests.py` (unit-tests gate, 4 workers) | **48.53** (n=1) | beat baseline 157.37s (~3.2× wall-clock) |

#### M2-python-headroom worker sweep (2026-10-07)

Same procedure as the unit-tests gate (`python3 scripts/run_unit_tests.py`), warm tree,
`HIVEMIND_SHELL=outer`, machine with **12** CPUs. Sharding = **static** round-robin of
the 51 parallel modules (`index % workers`); wall-clock ≈ slowest shard.

| `HIVEMIND_TEST_WORKERS` | real (s) | slowest shard (s) | vs 157.37s | notes |
| --- | --- | --- | --- | --- |
| 4 | **46.00** | 45.8 | ~3.4× | prior default |
| 6 | **51.14** | 50.9 | ~3.1× | skew regression vs 4 |
| 8 | **32.60** | 32.3 | ~4.8× | new default (M2) |

**Readout:** not CPU-capped at 4 on this machine. Raising to 8 helps; 6 can lose to
shard imbalance. ~6× (~26s) is not reached yet — static sharding + fat modules dominate.
Further gains tracked in `v28.M3-python-shard-balance`.

#### M3-python-shard-balance re-measure (2026-10-07)

Same unit-tests gate procedure; **dynamic-per-module** scheduling; default remains **8**.

| path | samples (real s) | notes |
| --- | --- | --- |
| `python3 scripts/run_unit_tests.py` (8 workers, dynamic) | **31.13**, **31.90**, **32.01** (n=3) | strictly **below M2** **32.60s** (~4.9–5.0× vs 157.37s) |

Slowest modules (typical): `store_name_test` ~30s, `tocmd_test` ~21s, `v14_outer_shell_test` ~15s.
Wall-clock is now bounded by the fattest module, not shard packing — further ~6× needs
splitting those modules, not a higher worker default.

---

### Scala (outer.v28.M0-baseline-scala)

#### Procedure

1. `cd app` (product tree).
2. Warm sbt once if needed, then measure:

```sh
/usr/bin/time -p sbt -batch test
```

(`just check` in the sandbox also runs tests; this baseline pins bare `sbt test` so the test portion is attributable.)

#### Wall-clock samples (2026-10-07)

| path | samples (real s) | notes |
| --- | --- | --- |
| `app` `sbt -batch test` | **2.80** (n=1) | 41 passed; sbt reported ~1s test time, rest startup |

**Optimization reference for M1-scala:** beat **2.80s** real under the same procedure (or document why startup dominates and what metric replaces it).

#### M1-scala re-measure (2026-10-07)

| path | samples (real s) | notes |
| --- | --- | --- |
| `app` `sbt -batch test` (warm) | **2.80**, **2.89**, **2.93** (n=3) | 41 passed; sbt reported **Total time: 1 s** for tests |

**Exception (startup dominates):** wall-clock stays in the **~2.8–2.9s** class — matching baseline **2.80s**, not strictly below. Almost all real time is sbt JVM/startup; suite work stays ~1s. Parallel settings (`Test / parallelExecution := true`, `Tags.limit(Tags.Test, 4)`) are wired for growth; the replacement metric while the suite is this small is **sbt-reported test Total time** (still ~1s) plus a **no-regression** check on real wall-clock under the same warm procedure.

---

### Hooks (outer.v28.M0-baseline-hooks)

#### Procedure

Prefer measuring the **unit-tests** gate alone (same as Python § procedure step 4) — that is the dominant slice of pre-commit today.

Full pre-commit also runs other gates (spec-check, skill-check, …). When quoting full `git commit` wall-clock, note that extras are included.

```sh
# Dominant slice (preferred):
# same unit-tests gate block as M0-baseline-python

# Full human-facing wait (broader):
# time a no-op content commit that still triggers hooks, or use recent commit logs
```

#### Wall-clock samples (2026-10-07)

| path | samples (real s) | notes |
| --- | --- | --- |
| unit-tests gate | **157.37** (n=1) | same measurement as Python baseline |
| full pre-commit (observed) | **153.09**, **155.97**, **173.52**, **176.33** | from consecutive `git commit` hook runs on this machine the same evening; includes unit-tests + other gates |

**Tie to Python baseline:** the unit-tests gate number **is** the M0-baseline-python primary reference. Full pre-commit is typically within a few seconds of that when unit tests dominate (~150–175s class). M1-python improvements should shrink both.

---

### Keywords for fixtures

procedure · wall-clock · reference · unit-tests · sbt test · pre-commit · optimization reference

## Reference: Pathfind decisions

Decisions for wiring parallel unit tests. Baseline numbers live in
[Reference: Baseline timings](#reference-baseline-timings).

**Default max parallelism: 8** (overrideable via `HIVEMIND_TEST_WORKERS`).
M0/M1 started at **4**; M2-python-headroom raised the default after a worker sweep.
Scala product cap remains **4** (suite too small for wall-clock wins).

---

### Python (outer.v28.M0-python)

#### Inventory

| Item | Pin |
| --- | --- |
| Discovery | `python3 -m unittest discover -s tests -p '*_test.py'` (`just test`) |
| Pre-commit unit slice | `quality_gates.run_unittest_filter(root, want_live=False)` |
| Approx size (2026-10-07) | ~510 cases / ~56 modules; 2 skipped |

#### Classification

| Bucket | Rule | Notes |
| --- | --- | --- |
| **serial-required** | test id contains substring `live` (case-insensitive) — today’s quality-map / `unit-tests` vs `live-tests` split | Keep this rule unless a tested replacement lands. Some ids match accidentally (`lives_under`, `…_gate_live`); still serial under the current rule. |
| **serial-required (extra)** | tests that mutate shared cwd, fixed repo paths, or global env without isolation | Flag during M1 if a parallel run flakes; widen this set rather than shrinking `live`. |
| **parallel-safe** | everything else in the unit-tests gate | Process-local state + unique temp dirs assumed. |

The `live-tests` gate (pre-push / max profile) stays out of the parallel unit pool.

#### Runner decision

**Approach:** stdlib **process pool** over **test modules** via `concurrent.futures.ProcessPoolExecutor`. Merge exit codes and stream per-module timings.

**Sharding strategy (M2 / historical):** **static** round-robin of sorted module names
(`shard()` → `buckets[index % workers]` in `scripts/run_unit_tests.py`). Assignment was
fixed before the pool started — **not** dynamic / work-stealing. Wall-clock ≈ max shard
time; uneven module durations caused skew (see M2 worker sweep in the baseline artifact).

**Sharding strategy (current, M3-python-shard-balance):** **dynamic-per-module** — each
module is one pool task; idle workers pull the next module (`as_completed` /
ProcessPoolExecutor queue = work-stealing style). Beats static round-robin because a
worker that finishes a short module is not stuck waiting behind a fat sibling on the same
pre-baked shard. Default output is quiet (header + `slowest modules:` summary; failure
output only on fail). Set `HIVEMIND_TEST_VERBOSE=1` for per-module `finished in …s`
lines and streamed unittest chatter. `shard()` remains for comparison.

**Why not pytest-xdist (yet):** outer shell is plain `python3` in Nix; adding pytest is a new dep. Stdlib meets the wall-clock goal if module-level sharding cuts ~157s toward something nearer 157/N plus overhead.

**Env / flag (pinned names for M1-python; default raised in M2):**

| Name | Role |
| --- | --- |
| `HIVEMIND_TEST_WORKERS` | Override worker count (int ≥ 1). Default: `min(8, cpu_count)` (was `min(4, …)` at M0/M1). |
| `HIVEMIND_TEST_VERBOSE` | `1` / `true` / `yes` → noisy per-module progress. Default quiet. |
| Invalid values | Fail closed with a clear error (non-zero exit). |

#### Max parallelism

**Current default: 8** (`min(8, available_cpus)`) after M2-python-headroom; M3 kept it
(no further default bump). M0 pathfind pin was **Default max parallelism: 4** / `min(4, cpus)`.
Post-M3, wall-clock is fat-module-bound (`store_name_test` ~30s); raising N further is the
wrong lever until those modules are split.

#### Baseline link

Beat **157.37s** on the unit-tests gate procedure in this file's corresponding **Reference** section (M0-baseline-python). Also track `just test` **159.52s**.

#### Race risks (force serial)

1. Shared cwd mutation (two tests writing the same relative path).
2. Fixed paths under the repo (e.g. writing into `presentation/.build` without unique dirs).
3. Overlapping env that is not worker-scoped (`os.environ` global changes).
4. Live / integration ids (substring `live`) — kept serial by policy.

---

### Scala (outer.v28.M0-scala)

#### Inventory

| Item | Pin |
| --- | --- |
| Entrypoint | `cd app && sbt -batch test` (also reached via sandbox `just check`) |
| Frameworks | munit (+ property / cats-effect suites as present in `app/`) |
| Size (2026-10-07) | 41 tests; ~2.8s real (mostly sbt startup) |

#### Classification

| Bucket | Rule |
| --- | --- |
| **parallel-safe** | Pure/unit suites under `todo.*` that do not share mutable files without unique temp dirs |
| **serial-required** | Suites that touch a fixed store path or shared temp without isolation — mark with munit serial / sbt fork as needed during M1 |

#### Runner decision

Use stock sbt/munit knobs first (pinned at M1-scala in `app/build.sbt`):

- `Test / parallelExecution := true`
- Cap: `Global / concurrentRestrictions += Tags.limit(Tags.Test, 4)`
- Prefer not adding plugins until stock settings prove insufficient

Override: sbt setting only for now (no `HIVEMIND_TEST_WORKERS` analogue); change the `Tags.limit(Tags.Test, 4)` literal to experiment above 4.

#### Serial-required marker (M1-scala)

Within a munit suite, tests already run sequentially. Across suites, **serial-required** suites that share a fixed store/temp path must not overlap:

1. Prefer unique temp dirs so the suite stays **parallel-safe**.
2. If isolation is impossible, tag the suite exclusive for sbt: `Tags.Exclusive` (or a custom tag with `Tags.limit(tag, 1)`), documented next to the suite.
3. Outer regression: `tests/v28_scala_parallel_test.py` asserts the pathfind still names this `serial-required` contract and that `Tags.limit(Tags.Test, 4)` remains in `app/build.sbt` (unbounded Test concurrency cannot land unnoticed).

No app suite is serial-required today; add a tag when one appears.

#### Max parallelism

Start at **4** concurrent test tasks (`Tags.limit(Tags.Test, 4)`). Raising the default deferred.

#### Baseline link

Beat **2.80s** real for `sbt -batch test` per this file's corresponding **Reference** section. Note: if startup dominates, M1 may record both “sbt reported test time” and real wall-clock; still must not regress real without a documented exception. M1-scala recorded the startup-dominates exception in the baseline artifact.

#### Outer sbt helpers

`scripts/spec-check-scala` is **deferred** for parallel wiring — non-dominant vs the ~157s Python suite. M1-scala leaves it untouched unless a later measurement reverses this.

#### Race risks

Missing serial tag on a shared-temp suite; parallel file store writes; non-unique temp paths across forks.
