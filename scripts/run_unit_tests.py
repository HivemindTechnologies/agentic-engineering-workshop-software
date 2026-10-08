#!/usr/bin/env python3
"""Parallel outer unit-test runner (SPEC.v28.M1-python / M3-python-shard-balance).

Default: min(8, cpu_count) workers via ProcessPoolExecutor over test modules.
Sharding (M3): **dynamic** per-module queue — each module is one pool task;
idle workers pull the next module (work-stealing style). M2 used static
round-robin shards; that remains available as shard() for comparison.

Serial-required: any test id containing substring 'live' (case-insensitive),
plus any module that contains such a test — those modules run one-at-a-time
after the parallel pool (or alone if everything is serial).

Env:
  HIVEMIND_TEST_WORKERS  int >= 1; overrides default max parallelism.
  HIVEMIND_TEST_VERBOSE  if 1/true/yes: stream per-module progress + unittest
                         verbosity=1 (noisy). Default is quiet: dots suppressed
                         in workers; one header, failures (if any), slowest summary.
"""
from __future__ import annotations

import io
import os
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
DEFAULT_MAX_WORKERS = 8
SHARD_STRATEGY = "dynamic-per-module"


def worker_count() -> int:
    raw = os.environ.get("HIVEMIND_TEST_WORKERS")
    if raw is None or raw.strip() == "":
        cpus = os.cpu_count() or 1
        return max(1, min(DEFAULT_MAX_WORKERS, cpus))
    try:
        value = int(raw)
    except ValueError as exc:
        raise SystemExit(
            f"HIVEMIND_TEST_WORKERS must be an integer >= 1, got {raw!r}"
        ) from exc
    if value < 1:
        raise SystemExit(
            f"HIVEMIND_TEST_WORKERS must be an integer >= 1, got {raw!r}"
        )
    return value


def verbose() -> bool:
    raw = os.environ.get("HIVEMIND_TEST_VERBOSE", "").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def flatten(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def is_serial_id(test_id: str) -> bool:
    return "live" in test_id.lower()


def module_name_for(test: unittest.TestCase) -> str:
    return test.id().rsplit(".", 2)[0]


def discover_modules() -> tuple[list[str], list[str]]:
    """Return (parallel_modules, serial_modules) sorted uniquely."""
    loader = unittest.TestLoader()
    suite = loader.discover(str(TESTS), pattern="*_test.py")
    parallel: set[str] = set()
    serial: set[str] = set()
    for test in flatten(suite):
        mod = module_name_for(test)
        if is_serial_id(test.id()):
            serial.add(mod)
        else:
            parallel.add(mod)
    # A module with any serial test is wholly serial.
    parallel -= serial
    return sorted(parallel), sorted(serial)


def _run_modules(modules: list[str], *, verbosity: int) -> int:
    if not modules:
        return 0
    if str(TESTS) not in sys.path:
        sys.path.insert(0, str(TESTS))
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in modules:
        suite.addTests(loader.loadTestsFromName(mod))
    result = unittest.TextTestRunner(verbosity=verbosity).run(suite)
    return 0 if result.wasSuccessful() else 1


def run_shard(modules: list[str]) -> tuple[int, float]:
    """Worker entry: run a list of module names; return (exit_code, wall_s)."""
    started = time.perf_counter()
    os.chdir(ROOT)
    sys.path.insert(0, str(TESTS))
    code = _run_modules(modules, verbosity=1 if verbose() else 0)
    return code, time.perf_counter() - started


def run_module(mod: str) -> tuple[str, int, float, str]:
    """Worker entry: run one module; return (name, exit_code, wall_s, captured)."""
    started = time.perf_counter()
    os.chdir(ROOT)
    sys.path.insert(0, str(TESTS))
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(buf):
        code = _run_modules([mod], verbosity=1 if verbose() else 0)
    return mod, code, time.perf_counter() - started, buf.getvalue()


def shard(modules: list[str], workers: int) -> list[list[str]]:
    """Static round-robin (M1/M2). Kept for comparison; default path is dynamic."""
    if not modules:
        return []
    workers = max(1, min(workers, len(modules)))
    buckets: list[list[str]] = [[] for _ in range(workers)]
    for index, mod in enumerate(modules):
        buckets[index % workers].append(mod)
    return [b for b in buckets if b]


def format_slowest(timings: list[tuple[str, float]], n: int = 8) -> str:
    ordered = sorted(timings, key=lambda item: item[1], reverse=True)[:n]
    return ", ".join(f"{name} {elapsed:.1f}s" for name, elapsed in ordered)


def run_parallel(*, want_live: bool | None = False) -> int:
    """Run unit tests. want_live=False → non-live (default unit-tests gate).

    want_live=True → only live ids (serial). want_live=None → all modules
    with parallel/serial split (just test).
    """
    workers = worker_count()
    noisy = verbose()
    parallel_mods, serial_mods = discover_modules()

    if want_live is True:
        loader = unittest.TestLoader()
        suite = loader.discover(str(TESTS), pattern="*_test.py")
        selected = unittest.TestSuite()
        for test in flatten(suite):
            if is_serial_id(test.id()):
                selected.addTest(test)
        result = unittest.TextTestRunner(verbosity=1 if noisy else 0).run(selected)
        return 0 if result.wasSuccessful() else 1

    if want_live is False:
        run_parallel_mods = parallel_mods
        run_serial_mods = []
    else:
        run_parallel_mods = parallel_mods
        run_serial_mods = serial_mods

    codes: list[int] = []
    if len(run_parallel_mods) <= 1 or workers <= 1:
        codes.append(
            _run_modules(run_parallel_mods, verbosity=1 if noisy else 0)
        )
    else:
        use_workers = min(workers, len(run_parallel_mods))
        print(
            f"run-unit-tests: {len(run_parallel_mods)} parallel modules "
            f"across {use_workers} workers "
            f"(strategy={SHARD_STRATEGY}, HIVEMIND_TEST_WORKERS→{workers})",
            flush=True,
        )
        timings: list[tuple[str, float]] = []
        failures: list[tuple[str, str]] = []
        with ProcessPoolExecutor(max_workers=use_workers) as pool:
            futures = [
                pool.submit(run_module, mod) for mod in run_parallel_mods
            ]
            for fut in as_completed(futures):
                mod, code, elapsed, captured = fut.result()
                codes.append(code)
                timings.append((mod, elapsed))
                if noisy:
                    if captured:
                        sys.stdout.write(captured)
                        sys.stdout.flush()
                    print(
                        f"run-unit-tests: module {mod} finished in "
                        f"{elapsed:.1f}s code={code}",
                        flush=True,
                    )
                elif code != 0:
                    failures.append((mod, captured))
        for mod, captured in failures:
            print(f"run-unit-tests: FAIL {mod}", flush=True)
            if captured:
                sys.stdout.write(captured)
                sys.stdout.flush()
        if timings:
            print(
                f"run-unit-tests: slowest modules: {format_slowest(timings)}",
                flush=True,
            )

    if run_serial_mods:
        print(
            f"run-unit-tests: {len(run_serial_mods)} serial modules",
            flush=True,
        )
        codes.append(_run_modules(run_serial_mods, verbosity=1 if noisy else 0))

    return 0 if all(c == 0 for c in codes) else 1


def main(argv: list[str]) -> int:
    mode = "unit"
    if "--all" in argv:
        mode = "all"
    elif "--live" in argv:
        mode = "live"
    if mode == "live":
        return run_parallel(want_live=True)
    if mode == "all":
        return run_parallel(want_live=None)
    return run_parallel(want_live=False)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
