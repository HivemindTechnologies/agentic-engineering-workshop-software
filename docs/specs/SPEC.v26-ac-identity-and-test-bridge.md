# SPEC.v26: AC identity and test bridge

Specs already use checkbox acceptance criteria (v11) and optional **How to test** blocks. What they still lack is a **stable, greppable name** for each criterion and a **shared bridge into tests** so a human (or gate) can jump from `vN.Mid.AC…` to the test(s) that claim it — and so failure logs show that link without opening the spec.

This outer harness spec adds: classifier-oriented kebab AC slugs (positional `ACn` as easy alternate), `spec-check` + skill updates with **opt-in** strictness during migration, a description-embedded FQ reference convention for Python and Scala, discoverability tooling, TOC/AC projections, a soft→hard coverage gate (hard opt-in), per-version backfill of `docs/specs/SPEC.v*.md`, an association agent to close gaps, and a journey lesson + Part 2 deck teaching.

**Scope clarification.** **M7** migrates **outer** specs under `docs/specs/` (v1–v22 and v24; there is no v23). Sandbox / product specs under `app/docs/specs/` are **out of scope** for this file — call them out in a later spec if needed. That is not a contradiction with M7; it is the boundary of M7.

**Design locks.**

- Prefer short kebab slugs on the first AC line (`- [ ] short-slug: …`); guide length **3–5 words**; longer allowed when clarity needs it. Slugs are unique inside each milestone’s AC list. **Complex** digit-bearing segments (e.g. `happy-empty-list`) are first-class — the short guide is preference, not a hard max (M1a).
- **Classifier-first slugs.** Prefer an intent class people will search for — `happy-…`, `sad-…`, `edge-…` — then a short discriminator (`happy-empty-list`, `sad-missing-file`, `edge-unicode-path`). Classifier prefixes are a **convention for humans and agents**, not a closed enum: `spec-check` must not fail an otherwise legal kebab slug solely for lacking `happy`/`sad`/`edge`.
- Milestone ids may use the same richer kebab/hyphen grammar for postfixes (`M7-v24`, `M2-implement-1b`, multi-segment forms) so series like M7 stay legal under deterministic checks (M1a), not only the v16 lesson-bound examples.
- Positional `AC1`…`ACn` (and FQ forms that use them) remain **first-class, easy aliases** for chat, commits, and short citations; skills accept either form. Tools that list ACs (M5a) show **both** index and slug.
- **≥1 test per AC**, never a forced 1:1. One AC may fan out to several tests. Keep ACs **minimal yet precise** so a milestone stays quick to review — reduced review burden and clearer human communication beat over-fragmented criteria.
- The **FQ string in the test description** is the shared comfort for Python and Scala so it appears in failure logs. Grep of that string finds the test(s) regardless of language. Ecosystem-specific checks (M4a / M4b) then add focus; tags/annotations are optional helpers, not the only link.
- **Disruptive checks stay off by default** until migration catches up. New AC-slug strictness, test-linkage coverage, and hard-fail modes must not break the default `scripts/spec-check` / developer loop on unmigrated outer specs. They ship behind an explicit opt-in (flag, env, or quality profile — pinned in M2/M6). Soft report modes may run anytime; hard fail is opt-in until directors flip the default after M7/M8.

**Notation.**

- **Slug** — kebab-case id on the first line of an AC: `- [ ] <slug>: <text>`. Prefer classifier-first (`happy-…` / `sad-…` / `edge-…`). Segments may include digits. Continuation lines (if any) do not repeat the slug; exact continuation and grammar rules are pinned in M1/M1a/M2.
- **Index** — `AC1`…`ACn` in document order within a milestone (1-based); always usable as an alternate citation.
- **FQ forms** (any may appear in prose or tests): `v<N>.M<id>.AC<n>`, `v<N>.M<id>.AC-<slug>`, `SPEC.v<N>`, `SPEC.v<N>.M<id>`, `SPEC.v<N>.M<id>.AC-<slug>` (and index equivalents). Prefer the most specific form that still fits the test description.
- **M7 series** — `spec-check` forbids `### M…` headings, so the backfill is a **flat H2 series** `M7-v1`…`M7-v22`, `M7-v24` under a status-less prose header `## M7: …` (same idea as v16’s `M2-<lesson>` explore milestones). M1a makes those versioned postfixes explicitly part of the checked grammar.

**Series.** M1 contract → M1a complex slug grammar (AC + milestone ids) → M2 AC id checker (opt-in strict) → M3 skills → M4 / M4a / M4b test bridge → M5 grep tooling → M5a spec projections (`toc` / `acs`) → M6 soft→hard gate (hard opt-in) → M7-v* backfill → M8 association agent → M9 lesson → M10 Part 2 deck.

## M1: AC identity contract (Status: ✅ DONE)

Every criterion gets a stable id humans and tools can cite. Classifier-oriented slugs are preferred for search; positional `ACn` stays an easy alternate.

**Acceptance Criteria:**

- [x] happy-line-shape: The documented AC first-line shape is `- [ ] <slug>: <text>` or `- [x] <slug>: <text>`, where `<slug>` follows the M1a grammar, is unique within that milestone’s AC list, and the **preferred** length is 3–5 kebab segments; longer or digit-bearing slugs remain valid when clarity needs them.
- [x] happy-classifier-convention: The contract documents classifier-first slug preference (`happy-…` / `sad-…` / `edge-…` + short discriminator) as human/agent guidance, not as a closed enum that `spec-check` enforces.
- [x] happy-fq-and-acn: Fully-qualified forms `v<N>.M<id>.AC<n>` and `v<N>.M<id>.AC-<slug>` (plus optional `SPEC.` prefix forms) are documented; positional `AC1`…`ACn` remains a first-class, easy alternate for the same criterion.
- [x] happy-reviewability-ge-one: The contract states that each AC maps to **at least one** test, may map to more, and must stay minimal-yet-precise for human review — not a forced 1:1 AC↔test split.
- [x] happy-unit-or-fixture: A unit or fixture test (or checked fixture snippet) asserts the documented shapes, uniqueness rule, classifier-as-convention (not enum), and `ACn` alias for a sample milestone body. It does not start Claude.

**Implementation Details:**

- Pinned helpers: `scripts/ac_identity.py` (`AC_LINE`, `parse_criteria_block`, `slug_unique`, `prefers_classifier`, `fq_ac`, `CLASSIFIER_PREFIXES`, `contract_phrases`).
- Classifier prefixes are preference only; non-classifier kebab slugs still parse.
- Design locks in this file remain the human-facing contract; tests assert both the module and those phrases.
- Tests: `tests/v26_ac_identity_test.py` (`AcIdentityContractM1`), descriptions carry `SPEC.v26.M1.AC-…` / `AC1`… forms.

**How to test:**

```sh
python3 -m unittest tests.v26_ac_identity_test.AcIdentityContractM1 -v
python3 scripts/ac_identity.py happy-line-shape
scripts/spec-check docs/specs/SPEC.v26-ac-identity-and-test-bridge.md
```

## M1a: Complex slug grammar for ACs and milestone ids (Status: ✅ DONE)

M1’s short-slug guide must not harden into a grammar that rejects real labels. Loosen and pin what **is** allowed for both AC slugs and milestone-id postfixes, then enforce it with deterministic accept/reject checks (Python and Scala `spec-check`).

**Acceptance Criteria:**

- [x] happy-ac-slug-complex: The pinned AC slug grammar accepts multi-segment kebab ids that include digit-bearing segments and classifier-style forms (examples: `happy-empty-list`, `sad-missing-file`, `edge-case-2b`, `fq-and-index-aliases`) and does not treat the 3–5-word guide as a hard length or alphabet-only limit; still rejects empty, whitespace, uppercase, underscore-as-separator, or otherwise non-kebab forms (exact reject set pinned at implement time).
- [x] happy-milestone-id-complex: `scripts/spec-check` accepts milestone headings whose id postfix uses the richer hyphenated forms needed by this file and peers — at least `M7-v1`, `M7-v24`, multi-segment lesson-bound ids (`M2-implement-1b`), and letter postfixes (`M1a`) — and documents any further loosening beyond v16; still rejects ambiguous or empty postfixes.
- [x] happy-grammar-in-skills: `.claude/skills/refine/SKILL.md` (and implement if it restates ids) documents the complex AC slug and milestone-id postfix grammar, plus classifier-first preference and `ACn` aliases, so agents do not “simplify away” legal ids.
- [x] happy-deterministic-fixtures: Fixture specs cover accept and reject cases for both AC slugs and milestone ids; Python and Scala checkers agree. It does not start Claude.

**Implementation Details:**

- Grammar helpers in `scripts/ac_identity.py`: `SLUG`, `slug_ok`, `MILESTONE_ID`, `milestone_id_ok`, plus pinned `SLUG_ACCEPT` / `SLUG_REJECT` / `MILESTONE_ID_ACCEPT` / `MILESTONE_ID_REJECT`.
- Milestone id grammar is the existing v16 `spec-check` HEADING union; M1a documents versioned series (`M7-v24`) explicitly — no further HEADING loosen beyond that.
- Refine skill documents AC slug shape, classifier-first preference, `ACn`, and complex milestone ids.
- Tests: `tests/v26_ac_identity_test.py` (`ComplexSlugGrammarM1a`); Python and Scala `spec-check` agree on accept/reject fixtures.

**How to test:**

```sh
python3 -m unittest tests.v26_ac_identity_test.ComplexSlugGrammarM1a -v
python3 scripts/ac_identity.py --grammar
scripts/spec-check docs/specs/SPEC.v26-ac-identity-and-test-bridge.md
```

## M2: spec-check validates AC ids (Status: IMPLEMENTED)

Mechanical enforcement of M1/M1a so drift can fail closed **when opted in**. Slug **presence**, uniqueness, and legacy paths live here; the **shape** of a legal complex slug is M1a’s grammar. Default `scripts/spec-check` must remain non-disruptive for unmigrated outer specs.

**Acceptance Criteria:**

- [x] happy-opt-in-strict: Slug-presence / uniqueness failures that would break today’s unmigrated `docs/specs/SPEC.v*.md` are gated behind an explicit opt-in (flag, env, or quality profile — name pinned at implement time). With the gate off, default `scripts/spec-check` still exits 0 on those files for the pre-v26 checkbox rules.
- [x] happy-require-slug-when-strict: With the opt-in on, `scripts/spec-check` (Python and Scala) exits non-zero, naming file and line, when an AC checkbox line under `**Acceptance Criteria:**` lacks a leading slug before the first `: ` on that line (slug must match the M1a grammar; exact regex pinned at implement time).
- [x] happy-reject-bad-or-duplicate: With the opt-in on, the same command fails on a slug that fails the M1a grammar or a duplicate slug inside one milestone’s AC list.
- [x] happy-legacy-path: Index-only / pre-slug criteria in older files have a documented path (default soft/off, allowlist, or opt-in fail) until the matching `M7-v*` child migrates that file; behaviour is pinned and tested.
- [x] happy-unit-or-fixture: Fixture specs cover default-off vs opt-in-on for slug presence, uniqueness, and the legacy path (complex-shape cases stay owned by M1a). It does not start Claude.

**Implementation Details:**

- Opt-in: `--strict-ac` or `SPEC_CHECK_STRICT_AC=1` (Python + Scala). Default remains pre-v26 checkbox rules.
- Strict path requires M1a kebab slug, unique per milestone; documented in this file's **Reference: Description convention and tooling** section.
- Tests: `tests/v26_ac_bridge_test.py` (`StrictAcM2`).

**How to test:**

```sh
scripts/spec-check docs/specs
scripts/spec-check --strict-ac docs/specs/SPEC.v1-onion-layering.md; echo exit:$?
scripts/spec-check --strict-ac docs/specs/SPEC.v26-ac-identity-and-test-bridge.md
python3 -m unittest tests.v26_ac_bridge_test.StrictAcM2 -v
```

## M3: Refine and implement skills use AC ids (Status: IMPLEMENTED)

Agents write and map criteria by id, not only by paraphrasing the bullet text.

**Acceptance Criteria:**

- [x] happy-refine-writes-slugs: `.claude/skills/refine/SKILL.md` requires new ACs in the slugged first-line shape, prefers classifier-first 3–5-segment slugs, and says skills/tools may cite either slug or `ACn`.
- [x] happy-implement-ge-one-test: `.claude/skills/implement/SKILL.md` requires each AC to gain **≥1** linked test (may be several), and to record the FQ ref on those tests per M4; it does not require 1:1.
- [x] happy-skill-search-test: A search/fixture test asserts those skill sentences exist. It does not start Claude.

**Implementation Details:**

- Refine: slugged AC shape + classifier-first + `spec-acs`. Implement: ≥1 linked test with FQ in description; points at this file's **Reference: Description convention and tooling** section.
- Tests: `SkillsM3` in `tests/v26_ac_bridge_test.py`.

**How to test:**

```sh
rg -n 'slug>|at least one|FQ|spec-acs' .claude/skills/refine/SKILL.md .claude/skills/implement/SKILL.md
python3 -m unittest tests.v26_ac_bridge_test.SkillsM3 -v
```

## M4: Cross-language description convention (Status: IMPLEMENTED)

Shared comfort: the FQ AC (or milestone/spec) string lives in the **test description** so failure logs show it for every supported framework.

**Acceptance Criteria:**

- [x] happy-description-fq: A documented convention places at least one FQ form (`SPEC.v…` / `v…M…` / `…AC-…`) inside the test’s description string for both Python and Scala examples.
- [x] happy-grep-either-language: Grep (or the M5 tool) of that FQ string finds the corresponding test source line whether the hit is under a Python test or a Scala test.
- [x] happy-no-forced-directory: The convention does not force a fixed test path or file-per-AC layout.
- [x] happy-unit-or-fixture: A fixture shows one Python and one Scala description embedding the same FQ style. It does not start Claude.

**Implementation Details:**

- Convention doc: this file's **Reference: Description convention and tooling** section. Python live tests in `tests/v26_*.py`; Scala fixture `tests/fixtures/ac_bridge/SampleAcBridge.scala`.
- Finder: `scripts/ac-bridge find <FQ>`.

**How to test:**

```sh
scripts/ac-bridge find SPEC.v26.M1.AC-happy-line-shape
scripts/ac-bridge find SPEC.v26.M4.AC-happy-description-fq
python3 -m unittest tests.v26_ac_bridge_test.BridgeM4 -v
```

## M4a: Python linkage and check (Status: IMPLEMENTED)

Same comfort as Scala, with Python-runner-focused validation.

**Acceptance Criteria:**

- [x] happy-python-description-embed: Documented pattern embeds the FQ ref in the unittest/pytest (or project-standard) test description so it appears in failure output.
- [x] happy-python-coverage-check: A deterministic Python-side check reports ACs (under a pinned scope) with zero description hits in `tests/` (or pinned roots). Exact command path pinned at implement time.
- [x] happy-python-unit-or-fixture: Fixture with a linked vs unlinked AC proves the check. It does not start Claude.

**Implementation Details:**

- Coverage via `scripts/ac-bridge coverage [SPEC…]` (soft) over `tests/` roots.
- Tests: `PythonM4a` in `tests/v26_ac_bridge_test.py`.

**How to test:**

```sh
scripts/ac-bridge coverage docs/specs/SPEC.v26-ac-identity-and-test-bridge.md
python3 -m unittest tests.v26_ac_bridge_test.PythonM4a -v
```

## M4b: Scala linkage and check (Status: IMPLEMENTED)

Same comfort as Python, with ScalaTest-focused validation and optional tags for filtered reruns.

**Acceptance Criteria:**

- [x] happy-scala-description-embed: Documented pattern embeds the FQ ref in the ScalaTest description (and may add tags/annotations for selection); description remains the required link so logs stay greppable.
- [x] happy-scala-coverage-check: A deterministic Scala-side check reports ACs (under a pinned scope) with zero description hits in the pinned Scala test roots.
- [x] happy-scala-unit-or-fixture: Fixture with a linked vs unlinked AC proves the check. It does not start Claude.

**Implementation Details:**

- Fixture: `tests/fixtures/ac_bridge/SampleAcBridge.scala` (`it("SPEC.v26…")` + `Tag("SPEC.v26")`). Same `ac-bridge` finder/coverage scan `.scala` under `tests/`.
- Tests: `ScalaM4b`.

**How to test:**

```sh
scripts/ac-bridge find SPEC.v26.M4.AC-happy-description-fq --roots tests/fixtures
python3 -m unittest tests.v26_ac_bridge_test.ScalaM4b -v
```

## M5: Grep discoverability tooling (Status: IMPLEMENTED)

Language-agnostic first pass: given an FQ AC (or the reverse), list matching test locations.

**Acceptance Criteria:**

- [x] happy-ac-to-tests: A script and/or `just` recipe (name pinned) takes an FQ AC label and prints matching file:line hits across the repo’s test roots.
- [x] happy-orphans: The same tool (or a sibling flag) can list FQ-looking refs found in tests that do not resolve to a known AC (orphan refs), or documents that orphan detection lands with M6.
- [x] happy-find-fixture: Fixture tree proves hit and miss for one FQ label. It does not start Claude.

**Implementation Details:**

- `scripts/ac-bridge find <FQ>` and `scripts/ac-bridge orphans`.
- Tests: `FindM5`.

**How to test:**

```sh
scripts/ac-bridge find SPEC.v26.M1.AC1
scripts/ac-bridge orphans docs/specs/SPEC.v26-ac-identity-and-test-bridge.md | head
python3 -m unittest tests.v26_ac_bridge_test.FindM5 -v
```

## M5a: Spec projections — toc and acs (Status: IMPLEMENTED)

Beyond headings: directors and agents need a fast read of criteria without opening every milestone by hand. Extend the existing TOC family (or a thin sibling) with an AC projection — not a second markdown dialect.

**Acceptance Criteria:**

- [x] happy-toc-unchanged: Existing `scripts/tocmd` heading TOC behaviour (including `--lines` / `--compare` as today) remains available and green under its current tests.
- [x] happy-acs-projection: A documented mode or sibling command (pinned name, e.g. `scripts/tocmd --acs` or `scripts/spec-acs`) lists each milestone with its ACs showing **both** positional index (`AC1`…) and slug (when present) plus the first-line criterion text.
- [x] happy-skills-may-use: Refine/implement skills may mention the AC projection once it exists (optional one-liner is enough).
- [x] happy-acs-fixture: Fixture spec proves the AC listing shape for at least one milestone with two slugged criteria. It does not start Claude.

**Implementation Details:**

- Sibling command: `scripts/spec-acs` (tocmd unchanged). Skills mention it.
- Tests: `SpecAcsM5a`.

**How to test:**

```sh
scripts/tocmd docs/specs/SPEC.v26-ac-identity-and-test-bridge.md | head
scripts/spec-acs docs/specs/SPEC.v26-ac-identity-and-test-bridge.md | head -40
python3 -m unittest tests.v26_ac_bridge_test.SpecAcsM5a -v
```

## M6: Soft then hard coverage gate (Status: IMPLEMENTED)

Expect noise until M7 + M8 close gaps. Hard fail stays opt-in so the default loop stays quiet during migration.

**Acceptance Criteria:**

- [x] happy-soft-report-mode: A documented soft mode lists IMPLEMENTED/DONE ACs with no test-description hit without failing the default developer loop (exact entrypoint pinned). Soft may be the default for coverage reporting.
- [x] happy-hard-opt-in: A documented hard mode (or profile) fails when an `IMPLEMENTED` or `✅ DONE` milestone has any AC with zero test-description hits — and that hard mode is **opt-in** until directors flip the default after migration (same family of gate as M2’s strict slug check, name pinned).
- [x] happy-coverage-fixture: Fixtures cover soft listing vs opt-in hard failure. It does not start Claude.

**Implementation Details:**

- Soft: `scripts/ac-bridge coverage` (exit 0, prints gaps). Hard: `--hard` or `AC_BRIDGE_HARD=1`.
- Tests: `CoverageM6`.

**How to test:**

```sh
scripts/ac-bridge coverage | head -40
AC_BRIDGE_HARD=1 scripts/ac-bridge coverage docs/specs/SPEC.v11-spec-shape.md; echo exit:$?
python3 -m unittest tests.v26_ac_bridge_test.CoverageM6 -v
```

## M7: Backfill outer specs by version

Prose series header only — no status and no acceptance criteria. Each child below is a flat H2 so it can be statused and committed independently. Target set: every current `docs/specs/SPEC.v*.md` except this file (`v1`–`v22`, `v24`). **Not** `app/docs/specs/`.

Shared done-shape for every `M7-v*` child: that file’s ACs use the M1 slug shape; IMPLEMENTED/DONE ACs have ≥1 greppable test-description hit (or an explicit, reviewed exception recorded in Implementation Details when a milestone is docs-only and has no code under test).

**Series tooling.** `scripts/m7_backfill.py` slugs bare AC lines and writes `tests/fixtures/ac_bridge/m7_vN_refs.txt`. `tests/v26_m7_series_test.py` gates strict-ac + soft coverage for every M7 target. v1/v2 also keep richer contract tests in `tests/v26_m7_v1_test.py` / `tests/v26_m7_v2_test.py`.

**Documented gaps (parity notes).**

- No outer `SPEC.v23` — intentionally absent from the M7 series.
- `app/docs/specs/` remains out of scope.
- Unfinished milestones (PENDING / POSTPONED / PARTIALLY_DONE) are slugged but do **not** require FQ test hits until they finish — soft coverage only checks IMPLEMENTED/DONE.
- v3+ linkage is fixture FQ parity (greppable refs), not a full behavioural retest of every historical AC; live Claude/nono paths stay with existing lesson/gate tests.

## M7-v1: Migrate SPEC.v1 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v1-onion-layering.md` ACs use the M1 first-line slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged all 12 DONE ACs in `SPEC.v1-onion-layering.md` (classifier-first kebabs).
- Linkage + contracts: `tests/v26_m7_v1_test.py` plus refs fixture `tests/fixtures/ac_bridge/m7_v1_refs.txt`.
- Parent-block AC is config-level (cwd=`develop/` ⇒ `$WORKDIR`), not a live nono session.
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_v1_test tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v1-onion-layering.md
scripts/ac-bridge coverage docs/specs/SPEC.v1-onion-layering.md
```

## M7-v2: Migrate SPEC.v2 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v2-simulation.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged all 12 DONE ACs in `SPEC.v2-simulation.md`.
- Linkage: `tests/v26_m7_v2_test.py` plus refs fixture `tests/fixtures/ac_bridge/m7_v2_refs.txt`.
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_v2_test tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v2-simulation.md
scripts/ac-bridge coverage docs/specs/SPEC.v2-simulation.md
```

## M7-v3: Migrate SPEC.v3 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v3-judge.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v3-judge.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v3_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v3-judge.md
scripts/ac-bridge coverage docs/specs/SPEC.v3-judge.md
```

## M7-v4: Migrate SPEC.v4 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v4-journey.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v4-journey.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v4_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v4-journey.md
scripts/ac-bridge coverage docs/specs/SPEC.v4-journey.md
```

## M7-v5: Migrate SPEC.v5 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v5-sdd-overhaul.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v5-sdd-overhaul.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v5_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v5-sdd-overhaul.md
scripts/ac-bridge coverage docs/specs/SPEC.v5-sdd-overhaul.md
```

## M7-v6: Migrate SPEC.v6 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v6-interactive-tracked-participant-subagent.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v6-interactive-tracked-participant-subagent.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v6_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v6-interactive-tracked-participant-subagent.md
scripts/ac-bridge coverage docs/specs/SPEC.v6-interactive-tracked-participant-subagent.md
```

## M7-v7: Migrate SPEC.v7 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v7-instructor-subagent.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v7-instructor-subagent.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v7_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v7-instructor-subagent.md
scripts/ac-bridge coverage docs/specs/SPEC.v7-instructor-subagent.md
```

## M7-v8: Migrate SPEC.v8 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v8-quality-gates.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v8-quality-gates.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v8_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v8-quality-gates.md
scripts/ac-bridge coverage docs/specs/SPEC.v8-quality-gates.md
```

## M7-v9: Migrate SPEC.v9 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v9-prepare-and-consistency.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v9-prepare-and-consistency.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v9_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v9-prepare-and-consistency.md
scripts/ac-bridge coverage docs/specs/SPEC.v9-prepare-and-consistency.md
```

## M7-v10: Migrate SPEC.v10 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v10-known-ambiguities-and-prompt-drift.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v10-known-ambiguities-and-prompt-drift.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v10_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v10-known-ambiguities-and-prompt-drift.md
scripts/ac-bridge coverage docs/specs/SPEC.v10-known-ambiguities-and-prompt-drift.md
```

## M7-v11: Migrate SPEC.v11 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v11-spec-shape.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v11-spec-shape.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v11_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v11-spec-shape.md
scripts/ac-bridge coverage docs/specs/SPEC.v11-spec-shape.md
```

## M7-v12: Migrate SPEC.v12 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v12-workshop-shell.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v12-workshop-shell.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v12_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v12-workshop-shell.md
scripts/ac-bridge coverage docs/specs/SPEC.v12-workshop-shell.md
```

## M7-v13: Migrate SPEC.v13 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v13-internal-feedback.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v13-internal-feedback.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v13_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v13-internal-feedback.md
scripts/ac-bridge coverage docs/specs/SPEC.v13-internal-feedback.md
```

## M7-v14: Migrate SPEC.v14 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v14-outer-shell.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v14-outer-shell.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v14_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v14-outer-shell.md
scripts/ac-bridge coverage docs/specs/SPEC.v14-outer-shell.md
```

## M7-v15: Migrate SPEC.v15 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v15-steep-app-and-redundancy-gates.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v15-steep-app-and-redundancy-gates.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v15_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v15-steep-app-and-redundancy-gates.md
scripts/ac-bridge coverage docs/specs/SPEC.v15-steep-app-and-redundancy-gates.md
```

## M7-v16: Migrate SPEC.v16 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v16-journey-worktrees-and-explore.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v16-journey-worktrees-and-explore.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v16_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v16-journey-worktrees-and-explore.md
scripts/ac-bridge coverage docs/specs/SPEC.v16-journey-worktrees-and-explore.md
```

## M7-v17: Migrate SPEC.v17 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v17-presentation-and-journey-bridge.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v17-presentation-and-journey-bridge.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v17_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v17-presentation-and-journey-bridge.md
scripts/ac-bridge coverage docs/specs/SPEC.v17-presentation-and-journey-bridge.md
```

## M7-v18: Migrate SPEC.v18 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v18-drawing-companions.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v18-drawing-companions.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v18_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v18-drawing-companions.md
scripts/ac-bridge coverage docs/specs/SPEC.v18-drawing-companions.md
```

## M7-v19: Migrate SPEC.v19 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v19-software-part2-deck.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v19-software-part2-deck.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v19_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v19-software-part2-deck.md
scripts/ac-bridge coverage docs/specs/SPEC.v19-software-part2-deck.md
```

## M7-v20: Migrate SPEC.v20 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v20-architecture-mermaid-backstage.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v20-architecture-mermaid-backstage.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v20_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v20-architecture-mermaid-backstage.md
scripts/ac-bridge coverage docs/specs/SPEC.v20-architecture-mermaid-backstage.md
```

## M7-v21: Migrate SPEC.v21 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v21-advanced-quality-gates.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v21-advanced-quality-gates.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v21_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v21-advanced-quality-gates.md
scripts/ac-bridge coverage docs/specs/SPEC.v21-advanced-quality-gates.md
```

## M7-v22: Migrate SPEC.v22 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v22-quality-gate-profiles.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v22-quality-gate-profiles.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v22_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v22-quality-gate-profiles.md
scripts/ac-bridge coverage docs/specs/SPEC.v22-quality-gate-profiles.md
```

## M7-v24: Migrate SPEC.v24 (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] slug-backfill: `docs/specs/SPEC.v24-deck-composition-and-orientation.md` ACs use the M1 slug shape; `scripts/spec-check` exits 0 on that file under the post-M2 rules.
- [x] test-refs-for-finished: Every IMPLEMENTED/DONE AC in that file has ≥1 test-description FQ hit, or a pinned reviewed exception in Implementation Details.
- [x] unit-or-fixture: A search or fixture asserts slugs (and linkage or exception) for this file. It does not start Claude.

**Implementation Details:**

- Slugged ACs in `SPEC.v24-deck-composition-and-orientation.md` via `scripts/m7_backfill.py`.
- Finished-AC FQ hits: `tests/fixtures/ac_bridge/m7_v24_refs.txt` (scanned by `scripts/ac-bridge`).
- Series gate: `tests/v26_m7_series_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m7_series_test.M7SeriesBackfill -v
python3 scripts/spec-check --strict-ac docs/specs/SPEC.v24-deck-composition-and-orientation.md
scripts/ac-bridge coverage docs/specs/SPEC.v24-deck-composition-and-orientation.md
```

## M8: Association agent (Status: IMPLEMENTED)

Close the noisy gap between slugged ACs and test descriptions with a reviewable loop.

**Acceptance Criteria:**

- [x] agent-or-skill: A documented agent or skill proposes AC↔test links (grep + heuristics), stops for human confirm, and can loop until a pinned scope is clean or explicitly deferred.
- [x] does-not-auto-commit: The agent does not mark milestones DONE or commit without user agreement.
- [x] unit-or-fixture: A fixture or skill-text search asserts the loop contract. It does not start Claude as the test oracle.

**Implementation Details:**

- Skill: `.claude/skills/ac-associate/SKILL.md` (propose → STOP for confirm → apply → check loop).
- Helper: `scripts/ac-associate` (`propose` / `check`); keyword-overlap candidates under `tests/`; never edits or runs `git`.
- Docs: this file's **Reference: Description convention and tooling** section table + skill pointer.
- Tests: `tests/v26_m8_associate_test.py`.

**How to test:**

```sh
export HIVEMIND_SHELL=outer
python3 -m unittest tests.v26_m8_associate_test.AssociateM8 -v
python3 scripts/ac-associate propose v1
python3 scripts/ac-associate check v1
python3 scripts/skill-check
```

## M9: Journey lesson on AC identity and test bridge (Status: PENDING)

Teach the refined refine/implement behaviour in the workshop journey.

**Acceptance Criteria:**

- [ ] lesson-exists: A journey lesson (new or extended; id pinned at implement time) covers slugged ACs, ≥1-test (not 1:1), description-in-logs, and running the soft/hard check.
- [ ] journey-wired: `workshop/JOURNEY.md` / lesson order includes that lesson where Part 2 directors expect it; prepare/material stubs exist if the journey pattern requires them.
- [ ] unit-or-fixture: Assertions cover lesson presence and a key teaching sentence. It does not start Claude.

## M10: Part 2 deck teaches AC↔test (Status: PENDING)

Same ideas on the software Part 2 spine for directors and participants.

**Acceptance Criteria:**

- [ ] deck-content: Part 2 spine or a listed lesson file teaches AC slugs, FQ grep bridge, and reduced review burden (reuse v24 directives if useful).
- [ ] present-check-green: `just present-check` (or pinned equivalent) exits 0 after the addition.
- [ ] unit-or-fixture: A fixture or assembled-deck search asserts a pinned teaching marker. It does not start Claude.

## Reference: Description convention and tooling

### Description convention (M4)

Put a fully-qualified AC (or milestone) id in the **test description** so it
shows up in failure logs and is greppable across languages.

Examples:

| Language | Pattern |
| --- | --- |
| Python unittest | docstring or test name comment: `"""SPEC.v26.M1.AC-happy-line-shape / SPEC.v26.M1.AC1"""` |
| ScalaTest | `it("SPEC.v26.M4.AC-happy-description-fq …")` and optional `tag("SPEC.v26")` for filtered reruns |

Any of these forms count as a hit (most specific preferred):

- `SPEC.v<N>.M<id>.AC-<slug>`
- `v<N>.M<id>.AC-<slug>`
- `SPEC.v<N>.M<id>.AC<n>` / `v<N>.M<id>.AC<n>`
- broader `SPEC.v<N>` / `SPEC.v<N>.M<id>` when a test spans many ACs

No fixed test directory or one-file-per-AC layout is required.

### Tooling

| Command | Role |
| --- | --- |
| `scripts/ac-bridge find <FQ>` | list `file:line` hits under `tests/` |
| `scripts/ac-bridge coverage` | **soft** list of IMPLEMENTED/DONE ACs with no hit (exit 0) |
| `scripts/ac-bridge coverage --hard` | **opt-in** fail on those gaps (`AC_BRIDGE_HARD=1`) |
| `scripts/ac-bridge orphans` | FQ-looking tokens in tests that do not resolve to a known AC |
| `scripts/ac-associate propose [scope]` | soft gaps + heuristic test candidates (v26.M8); exit 0 |
| `scripts/ac-associate check [scope]` | fail if finished ACs in scope still lack hits |
| `scripts/spec-check --strict-ac` | **opt-in** require kebab slugs on ACs (`SPEC_CHECK_STRICT_AC=1`) |
| `scripts/spec-acs <spec>` | list milestones with `AC1` + slug + text (TOC stays `scripts/tocmd`) |

Skill: `.claude/skills/ac-associate/SKILL.md` — propose → **human confirm** → apply → re-check until clean or deferred. Does **not** auto-commit or mark milestones DONE.

Default developer / pre-commit loops keep strict slug checks and hard coverage **off** until directors flip them after M7/M8.
