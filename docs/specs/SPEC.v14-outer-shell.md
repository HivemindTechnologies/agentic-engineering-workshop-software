# SPEC.v14: Outer harness shell

**Notation.** Milestones in this file are **outer.v14.M…** (e.g. `outer.v14.M1`), the same outer notation SPEC.v15 uses. SPEC.v15 names outer.v14 as the place that may change root `flake.nix`; this spec owns that change. The deeper quality-gate curriculum first sketched here moved to SPEC.v21.

The freeze on root `flake.nix` from SPEC.v13 is over: `flake.nix`, including `devShells.default`, may change. A change to `default`'s derivation makes every handout machine download the difference on its next online `nix develop`; that cost is accepted whenever a change needs it.

`flake.nix` holds two shells:

- `devShells.default`, entered with a bare `nix develop`, is the participant shell. This spec leaves it unchanged.
- `devShells.outer`, entered with `nix develop .#outer`, is the director shell for harness and `presentation/` work.

The harness (just recipes, `scripts/`, `presentation/`) needs three binaries `default` lacks: `python3`, `scala-cli` (`scripts/tocmd`, `scripts/slide-double-heading`) and `nodejs` 22 (`presentation/.nvmrc`, reveal-md). They go into `devShells.outer`, which builds on `default` via `inputsFrom`, so the harness also has `claude`, `nono`, `sbt` and `git` without a second package list. `inputsFrom` also merges `default`'s `shellHook`, so `outer` gets the same cache exports and banner without a copy. Any later change to `default` therefore reaches `outer` too.

Directors must enter `#outer` before harness recipes (`just test`, `just validate`, `just present`, …). M2 marks those recipes and fails closed outside that shell. A committed `.envrc` is still out of scope; an optional local `.envrc.example` is the only direnv affordance.

`systems` keeps all four entries, but x86_64-darwin is best-effort: the pinned nixpkgs (26.11) throws "Nixpkgs 26.11 has dropped support for x86_64-darwin" on evaluation, for the existing shell too.

Out of scope: the Chrome binary `presentation/.bin/export-pdf` fetches through puppeteer.

## M1: `flake.nix` grows a `devShells.outer` for directors (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] happy-flake-nix-defines-devshells-outer-mkshellnocc: `flake.nix` defines `devShells.outer` as `mkShellNoCC` with `inputsFrom = [ default ]` and `packages` exactly `python3`, `scala-cli` and `nodejs_22`; `systems` keeps all four entries.
- [x] happy-devshells-system-outer-drvpath-evaluates-x86: `devShells.<system>.outer.drvPath` evaluates for x86_64-linux, aarch64-linux and aarch64-darwin. The test skips x86_64-darwin with the reason that the 26.11 pin dropped it.
- [x] sad-inside-nix-develop-outer-ignore-environment: Inside `nix develop .#outer --ignore-environment`, `python3`, `scala-cli`, `node`, `claude`, `nono`, `sbt`, `jq` and `yq` resolve on `PATH` to `/nix/store` paths, and the major version `node --version` prints equals `presentation/.nvmrc`. `--ignore-environment` keeps host binaries out, so the test fails on the unchanged flake.
- [x] happy-documented-entry-path-directors-nix-develop: The documented entry path for directors is `nix develop .#outer`. No committed `.envrc` is added (M2 may ship a gitignored example only).
- [x] happy-readme-states-participants-handout-machines-use: README states that participants on handout machines use bare `nix develop` (`devShells.default`) and that directors use `nix develop .#outer` for harness and `presentation/` work.
- [x] happy-test-recipe-comment-justfile-names-nix: The `test` recipe comment in `justfile` names `nix develop .#outer` as the source of `python3`, and no longer says the host python. `tests/outer_just_test.py` drops `host_python` from its test name.
- [x] sad-tests-v14-outer-shell-test-py: `tests/v14_outer_shell_test.py` holds these checks: `nix eval` per system; `nix develop .#outer --ignore-environment -c` with `command -v` per binary and `node --version` against `presentation/.nvmrc`; README contains both `nix develop` lines; the `test` recipe comment names `.#outer`. It does not start Claude.

**Implementation Details:**

- `devShells` uses `rec { ... }` so `outer` can name `default` in `inputsFrom`.
- `tests/v14_outer_shell_test.py` checks the `outer` block in `flake.nix` as text, because `mkShellNoCC` drops `inputsFrom` from the derivation. The PATH check prints a marker first, so the `shellHook` banner on stdout does not mix with the `command -v` output.
- `tests/spec_check_test.py` asserted that `scala-cli` appears nowhere in `flake.nix` (the SPEC.v13 freeze). The test is now `test_root_flake_default_shell_keeps_jdk_sbt_without_scala_cli` and checks only the `default` block.
- The `test` recipe comment now reads "Harness tests. `nix develop .#outer` provides python3."
- In this sandbox about 100 harness tests fail on `main` too (for example `just` cannot write `/run/user/1000/just`). The set of failing tests is the same on this branch as on `main`, except for the renamed tests.

## M2: Mark and gate director recipes for the outer shell (Status: ✅ DONE)

After M1, host `just` and bare `nix develop` still looked usable for harness recipes until macOS bash 3.2 (`mapfile`) or a missing `nono` failed late. This milestone records the intended director setup: one root justfile, `[group('outer')]` labels, a fail-closed gate, Nix bash on PATH inside the shells, and an optional local direnv example — without committing `.envrc` or splitting into two root justfiles.

**Acceptance Criteria:**

- [x] happy-devshells-default-devshells-outer-shellhooks-export: `devShells.default` and `devShells.outer` shellHooks export `HIVEMIND_SHELL=default` and `HIVEMIND_SHELL=outer` respectively (`outer` overrides after `inputsFrom` merges hooks). Both prepend Nix `bash` on `PATH` so just shebang recipes get bash 5+ (mapfile).
- [x] happy-scripts-require-outer-shell-exits-hivemind: `scripts/require-outer-shell` exits 0 when `HIVEMIND_SHELL=outer` (or when `scala-cli` resolves under `/nix/store`); otherwise exits non-zero and names `nix develop .#outer` and `.envrc.example`. The script stays bash-3.2-safe (no bash-4+ array builtins).
- [x] happy-harness-recipes-need-director-shell-carry: Harness recipes that need the director shell carry `[group('outer')]` and depend on a private `_require-outer` that runs that script. `just --group outer --list` lists them. Participant-adjacent recipes stay ungated: at least `prepare`, `restore`, `tree`, `sandbox`, `claude`, `status`, `status-write`.
- [x] happy-first-recipe-root-justfile-remains-default: The first recipe in the root justfile remains `default` (bare `just` runs the first recipe), so listing recipes still works outside the outer shell.
- [x] edge-committed-envrc-envrc-example-documents-use: No committed `.envrc`. `.envrc.example` documents `use flake .#outer`; `.gitignore` ignores `.envrc` (and keeps `.direnv/`). README points directors at `#outer`, `just --group outer`, the optional example, and this spec.
- [x] sad-tests-require-outer-shell-test-py: `tests/require_outer_shell_test.py` and extended `tests/v14_outer_shell_test.py` cover the marker, group listing, fail-closed host `just validate`, example/gitignore, and Nix bash/mapfile in `#outer`. They do not start Claude.

**Implementation Details:**

- Private `_require-outer` sits after `default` so bare `just` still invokes the banner + `--list`.
- Gate is just-recipe only; git hooks still call `python3 scripts/quality_gates.py` directly and do not go through `_require-outer`.
- Official shared entry remains `nix develop .#outer`. Local direnv is personal (copy example → `.envrc`, `direnv allow` with nix-direnv); not required for Johannes or handout machines.

**How to test:**

```sh
nix develop .#outer -c bash -c 'python3 -m unittest tests.require_outer_shell_test tests.v14_outer_shell_test'
nix develop .#outer -c bash -c 'printf %s "$HIVEMIND_SHELL"; just --group outer --list | head'
HIVEMIND_SHELL=default PATH="$(command -v just | xargs dirname):/usr/bin:/bin" just validate refine-3 max=2   # expect require-outer failure
just   # expect recipe list (default first)
```
