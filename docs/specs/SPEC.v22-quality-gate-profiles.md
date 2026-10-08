# SPEC.v22: Quality gate profiles — craft, install, choose what runs

Operators already peel non-determinism into **quality gates** (scripts, fixtures, `spec-check`, unit tests). The missing control plane is **which installed gates run when**. Today everything sits on `hooks/pre-commit`, so every local commit pays the full suite. The intended split: **commit default is `base`** (turn down to `min` when rushing via `PRE_COMMIT_QUALITY`); **push targets `max`** (`PRE_PUSH_QUALITY`), skipping work the tip’s last successful commit already covered.

Git already supports this. With `core.hooksPath` pointing at `hooks/`, a tracked `hooks/pre-push` runs on `git push` the same way `hooks/pre-commit` runs on `git commit`. Turning commit quality down does not mean “skip quality forever” — it means “don’t make me wait on every commit”; the push hook still aims at `max`. Caveat: work that is committed and **never** pushed never hits `pre-push`.

This spec ties two complementary skills together: **gate-recipes** (find & craft from the catalog) and **check-profile** (select active quality). It also brings a workshop **skill-creator** and **structural skill validation** as a `min` gate.

**Notation.**

- **Quality gate** — a deterministic check (script, unittest module, fixture runner) with a clear pass/fail.
- **Quality** *(locked)* — the leveling concept. Enumerating values **`min` | `base` | `max`**.
  - `min` — always-on on commit: unit-tests (non-`live`), `spec-check`, `skill-check`.
  - `base` — day-to-day default: `min` plus ambiguity-check, prompt-distance (when baseline exists), lesson-status smooth.
  - `max` — everything including live/integration-style unittest ids containing `live`.
- **Commit quality** — which level `hooks/pre-commit` runs (monotonic). Env **`PRE_COMMIT_QUALITY`**. Default when unset: **`base`**.
- **Push quality** — which level `hooks/pre-push` aims to satisfy. Env **`PRE_PUSH_QUALITY`**. Default when unset: **`max`**.
- **Trigger** — `pre-commit` | `pre-push`; selects which hook’s quality `just quality` inspects or exports. Default **`pre-commit`**.
- **Gate receipt** — `.git/quality-receipt` (JSON): `{quality, tree, sha}` written after successful pre-commit (`tree` from `git write-tree`); `post-commit` stamps `sha`. Pre-push skips gates already covered when receipt matches the tip (by `sha` or `tree`).
- **Craft skill** *(locked)* — **`gate-recipes`** (formerly `deterministic-gates`): peel / find / compose gates from the catalog.
- **Profile skill** *(locked)* — **`check-profile`**: read/set active quality for commit/push.
- **Skill-creator** — workshop copy under `.claude/skills/skill-creator/` citing Anthropic’s skills guide.
- **Structural skill validation** — `scripts/skill-check` on skill folders (M2 baseline; M7-skill-check-pdf hardens to Anthropic PDF / `quick_validate` basics).

**Default hook binding:**

| Hook | Default quality | Intent |
|------|-----------------|--------|
| `hooks/pre-commit` | `base` | Day-to-day commits; `export PRE_COMMIT_QUALITY=min` when rushing. |
| `hooks/pre-push` | `max` | Push satisfies the deep bar; skip covered levels via receipt. |

## M1: Introduce skill-creator skill (Status: IMPLEMENTED)

Bring Anthropic’s skill-creator into the project skill set so directors can author and revise skills with a shared workflow (and so later structural validation has a known good shape to compare against).

**Acceptance Criteria:**

- [x] happy-skill-directory-exists-claude-skills-skill: A skill directory exists at `.claude/skills/skill-creator/` with a `SKILL.md` whose frontmatter `name` is `skill-creator` and whose description triggers on creating/updating Claude skills, skill anatomy, and progressive disclosure of references.
- [x] happy-skill-body-short-project-readme-beside: The skill body (or a short project README beside it) cites the Anthropic skills guide as the source of intent and states that this copy is for local workshop use (not a substitute for Anthropic’s current published skill if the operator prefers the marketplace/plugin version).
- [x] happy-least-one-existing-project-skill-claude: At least one existing project skill under `.claude/skills/` is listed in a fixture or doc table as a “shape example” the creator skill should preserve (frontmatter keys, trigger-oriented description).
- [x] sad-unit-fixture-test-asserts-skill-creator: A unit or fixture test asserts the skill-creator path and required frontmatter fields exist; it does not start Claude.

**Implementation Details:**

- `.claude/skills/skill-creator/SKILL.md` cites the Anthropic PDF guide; shape example `refine`.
- Test: `SkillCreatorM1` in `tests/v22_skills_and_profiles_test.py`.

**How to test:**

```sh
head -n 12 .claude/skills/skill-creator/SKILL.md
python3 -m unittest tests.v22_skills_and_profiles_test.SkillCreatorM1 -v
```

## M2: Structural skill validation as quality gates (Status: IMPLEMENTED)

Turn “does this skill folder look like a skill?” into installable, deterministic gates — first consumers of the craft → install → quality pipeline, and concrete follow-through on TODO “explore structural skill validation.”

**Acceptance Criteria:**

- [x] happy-script-path-pinned-implement-time-validates: A script (path pinned at implement time) validates every `.claude/skills/*/SKILL.md` for at least: file present, parseable YAML frontmatter, required keys `name` and `description`, non-empty description, and folder basename matching frontmatter `name`.
- [x] sad-validator-exits-non-zero-first-failing: The validator exits non-zero on the first failing skill (or reports all failures and then exits non-zero — behavior pinned) and prints which skill/rule failed.
- [x] sad-recipe-runs-validator-unittest-fixture-integration: A `just` recipe runs the validator; a unittest (or fixture integration test) covers pass and at least two failure modes (missing frontmatter key; name/folder mismatch) on a temporary tree. It does not start Claude.
- [x] happy-gate-classified-min-hooks-quality-map: The gate is classified as **`min`** in `hooks/quality-map.json`, so installing structural skill validation never leaves the always-on set.
- [x] happy-craft-skill-docs-today-deterministic-gates: Craft-skill docs (today `deterministic-gates`, or the M4 rename) gain a catalog recipe or short note that points at structural skill validation as an example gate you *install*, not only describe.

**Implementation Details:**

- Script: `scripts/skill-check` (reports **all** failures, then exits non-zero). Recipe: `just skill-check`.
- Map id `skill-check` at `min`. Catalog entry `skill-structure-check` under `gate-recipes`.
- Tests: `SkillCheckM2` in `tests/v22_skills_and_profiles_test.py`.

**How to test:**

```sh
just skill-check
python3 -m unittest tests.v22_skills_and_profiles_test.SkillCheckM2 -v
just quality min
```

## M3: Quality taxonomy and pre-commit vs pre-push wiring (Status: IMPLEMENTED)

Lock the leveling name and its three values, and split today’s single pre-commit pile so commit and push have separate defaults. Operator env/`just` control is M5; skip-already-covered is M6.

**Acceptance Criteria:**

- [x] happy-spec-notation-locks-leveling-term-quality: Spec **Notation** locks the leveling term **quality** and values **`min` / `base` / `max`** (replacing check profile / minimal|normal|all).
- [x] happy-profile-map-hooks-quality-map-json: A profile map (`hooks/quality-map.json`) assigns each gate to exactly one level; `spec-check` and unit-tests are `min`; live-tests are only `max`.
- [x] happy-tracked-hooks-pre-push-hooks-post: Tracked `hooks/pre-push` (and `hooks/post-commit` for receipt stamp) exist and use the same `just install-hooks` / `core.hooksPath=hooks` path as pre-commit.
- [x] happy-hooks-pre-commit-runs-gates-commit: `hooks/pre-commit` runs gates for commit quality and all lower levels (monotonic). Default when unset is **`base`**.
- [x] sad-hooks-pre-push-targets-push-quality: `hooks/pre-push` targets push quality (default **`max`**). Lowering commit quality does not change the push default.
- [x] sad-unit-fixture-test-asserts-selected-gate: A unit or fixture test asserts selected gate sets for each triad value (including defaults commit=`base`, push=`max`). It does not start Claude. It does not require a real `git push`.

**Implementation Details:**

- Runner: `scripts/quality_gates.py` (shim `scripts/quality-gates`). Map: `hooks/quality-map.json`.
- Hooks call `quality_gates.py commit|push|stamp-receipt`. Unit vs live split: unittest ids containing `live` → `max` only.
- Tests: `tests/v22_quality_gates_test.py` (`QualityTaxonomy`, `QualityHooksExist`); existing `tests/quality_gate_test.py` / `tests/known_ambiguities_gate_test.py` updated for the runner.

**How to test:**

```sh
python3 -m unittest tests.v22_quality_gates_test.QualityTaxonomy tests.v22_quality_gates_test.QualityHooksExist -v
ls -la hooks/pre-commit hooks/pre-push hooks/post-commit
just quality
```

## M4: Rename craft skill and name the profile skill (Status: IMPLEMENTED)

`deterministic-gates` is vague about *finding* vs *running*. Lock two skill names that make the craft/control split obvious, rename/move the existing skill, and add the quality skill as a thin operator-facing shell over M3–M6.

**Acceptance Criteria:**

- [x] happy-spec-notation-locks-final-pair-skill: Spec Notation locks the final pair of skill directory names (replacing the candidate table once chosen). Preferred default under review: `gate-recipes` (craft) + `check-profile` (control) — or a name aligned with `QUALITY`.
- [x] happy-former-claude-skills-deterministic-gates-tree: The former `.claude/skills/deterministic-gates/` tree is moved/renamed to the craft name; `SKILL.md` frontmatter `name` and description triggers are updated; any in-repo references (workshop material, other skills, docs) that pointed at `deterministic-gates` are updated or given a one-line redirect note in the new skill.
- [x] happy-new-skill-directory-exists-quality-skill: A new skill directory exists for the quality skill: explains `min`/`base`/`max`, commit vs push defaults (`base` vs `max`), how to read/set **`PRE_COMMIT_QUALITY`** / **`PRE_PUSH_QUALITY`** (M5), gate receipts / skip-on-push (M6), and that installing a gate (craft skill) should also assign quality membership.
- [x] happy-skills-cross-link-one-sentence-craft: Both skills cross-link each other in one sentence each (craft → “then set PRE_COMMIT_QUALITY with …”; quality skill → “to add gates use …”).
- [x] sad-unittest-fixture-check-asserts-skill-paths: A unittest or fixture check asserts both skill paths exist with matching frontmatter `name` values. It does not start Claude.

**Implementation Details:**

- Locked names: **`gate-recipes`** + **`check-profile`**. Redirect note in craft skill; v17 Part 2 wording updated.
- Test: `GateRecipesRenameM4` in `tests/v22_skills_and_profiles_test.py`.

**How to test:**

```sh
ls .claude/skills/gate-recipes .claude/skills/check-profile
python3 -m unittest tests.v22_skills_and_profiles_test.GateRecipesRenameM4 -v
just quality
```

## M5: Easy commit-quality control via env (and just) (Status: IMPLEMENTED)

Rushing should be one env assignment (or one `just` call), not a hunt through docs. Persist optional; env wins for the current shell.

**Acceptance Criteria:**

- [x] sad-environment-variable-pre-commit-quality-sets: Environment variable **`PRE_COMMIT_QUALITY`** sets commit quality for hooks and the runner when present; invalid values fail closed with a clear error listing `min`, `base`, `max`.
- [x] happy-unset-commit-quality-base-push-override: When unset, commit quality is **`base`**. Push override **`PRE_PUSH_QUALITY`** exists; it is not required for the “go faster on commit” path.
- [x] happy-quality-prints-resolved-levels-selected-gates: `just quality` prints resolved levels and selected gates for `trigger=pre-commit` (default); `just quality trigger=pre-push` focuses the gate list on push; `just quality min` / `just quality min trigger=pre-push` print the matching `export PRE_*_QUALITY=...` line.
- [x] sad-unit-fixture-test-asserts-env-override: A unit or fixture test asserts env override selection: unset → `base`; `min` / `base` / `max` each resolve; garbage value exits non-zero; hint respects `--trigger`. It does not start Claude.

**Implementation Details:**

- `PRE_COMMIT_QUALITY` / `PRE_PUSH_QUALITY` read in `scripts/quality_gates.py` (`resolve`, `commit`, `push`, `hint --trigger`).
- Recipe: `[positional-arguments] just quality` with optional `min|base|max` and `trigger=pre-commit|pre-push` (default pre-commit).
- Tests: `QualityEnvControl` in `tests/v22_quality_gates_test.py`.

**How to test:**

```sh
just quality
just quality min
just quality min trigger=pre-push
python3 -m unittest tests.v22_quality_gates_test.QualityEnvControl -v
```

## M6: Pre-push skips gates already covered by the tip’s commit (Status: IMPLEMENTED)

If pre-commit just satisfied `min`, `base`, or even `max` for the tip about to be pushed, pre-push must not re-run those gates. Push still guarantees the push-quality *target*; it only omits work already proven for that same tip.

**Acceptance Criteria:**

- [x] happy-successful-hooks-pre-commit-gate-receipt: After a successful `hooks/pre-commit`, a **gate receipt** is written under `.git/quality-receipt` recording at least: index `tree` SHA and the quality that passed; `hooks/post-commit` stamps `sha` to `HEAD`.
- [x] sad-hooks-pre-push-loads-receipt-matches: `hooks/pre-push` loads the receipt. If it matches the tip (`sha` or `tree`) and receipt quality already covers a gate’s level, those gates are **skipped**; only the gap up to push quality is run. If receipt quality ≥ push quality, pre-push exits 0 without re-running gates.
- [x] happy-receipt-sha-tree-mismatch-corrupt-receipt: No receipt, SHA/tree mismatch, or corrupt receipt → treat as uncovered: run the full push-quality set.
- [x] sad-unit-fixture-test-covers-least-covered: A unit or fixture test covers at least: (1) covered=`base` → push=`max` selects only `live-tests`; (2) covered=`max` → empty set; (3) SHA mismatch → full push set. It does not start Claude. It does not require a real network `git push`.

**Implementation Details:**

- Receipt JSON: `{"quality","tree","sha"}`. Match: `sha == HEAD` or `tree == HEAD^{tree}`.
- Gap selection: `gates_above(covered, target)` in `quality_gates.py`.
- Tests: `QualityPushSkip` in `tests/v22_quality_gates_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v22_quality_gates_test.QualityPushSkip -v
# After a successful commit: inspect `.git/quality-receipt`, then push (or run
# `python3 scripts/quality_gates.py push`) and confirm only the gap runs.
```

## M7-skill-check-pdf: Harden skill-check to Anthropic PDF basics (Status: IMPLEMENTED)

M2 installed a `min` structural gate. This milestone documents (posteriori) hardening that gate to the **basic structural rules** from Anthropic’s [Complete Guide to Building Skills for Claude](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) and upstream `skill-creator` `quick_validate.py` — without turning qualitative checklist items (trigger evals, “examples provided”) into hard fails.

**Acceptance Criteria:**

- [x] happy-pdf-name-rules: `scripts/skill-check` rejects non-kebab `name` / folder names, names longer than 64 characters, names with reserved tokens `claude` or `anthropic`, and name↔folder mismatches (M2 mismatch rule kept).
- [x] happy-pdf-description-bounds: The same command rejects empty descriptions, descriptions longer than 1024 characters, and descriptions containing XML angle brackets (`<` / `>`).
- [x] happy-pdf-allowed-keys-and-readme: Frontmatter keys outside `{name, description, license, allowed-tools, metadata, compatibility}` fail; a `README.md` inside the skill folder fails; optional `compatibility` longer than 500 characters fails.
- [x] happy-skill-creator-documents-table: `.claude/skills/skill-creator/SKILL.md` cites the PDF and documents the structural table that `skill-check` enforces.
- [x] happy-unit-or-fixture: Fixtures cover pass on the live `.claude/skills/` tree and fail modes for brackets, reserved name, in-skill README, and unexpected keys. It does not start Claude.

**Implementation Details:**

- Landed in working tree with this milestone’s docs: expanded `scripts/skill-check` (docstring cites PDF / quick_validate); skill-creator “Structural validation” section; tests in `SkillCheckM2` (`test_pdf_basics_…`, `test_skill_creator_documents_pdf_validation_table`) plus existing repo-pass / mismatch cases.
- **Already a quality gate:** map id `skill-check` at **`min`** (`hooks/quality-map.json`, type `argv` → `scripts/skill-check`). Every `hooks/pre-commit` / `quality_gates.py commit` run that includes `min` (default `base`, rush `min`, and push gap that still owes `min`) executes it alongside `unit-tests` and `spec-check`. No new gate id.
- Deferred (not hard-fail here): WHAT+WHEN trigger-phrase heuristic; soft SKILL.md size caps; typed checks beyond string lengths for `metadata` / `allowed-tools`.

**How to test:**

```sh
just skill-check
python3 -m unittest tests.v22_skills_and_profiles_test.SkillCheckM2 -v
rg -n 'quick_validate|angle brackets|1024' .claude/skills/skill-creator/SKILL.md scripts/skill-check
```
