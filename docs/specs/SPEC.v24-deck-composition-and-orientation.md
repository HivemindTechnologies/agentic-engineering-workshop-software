# SPEC.v24: Deck composition, progress chrome, and Part 2 orientation

Part 1 ran as a long, mostly demo-first half-day. Feedback: it was hard to rejoin after a short distraction (only a slide number, no journey position); the journey felt one monolithic line even though spec-driven design → gates was a good arc; we did not finish the Part 1 spine; communication style and “when do I act?” were under-explained; Zoom reactions/chat/raise-hand were unused as a protocol; hands-on **setup** was praised, lesson **copy** was dull. Part 2 is the chance to fix the **harness** (how slides are composed and shown) before we only add more content.

This spec does **not** replace v19’s Part 2 lesson set. It adds a composition layer on the existing reveal-md / `build-deck` / `presentation-bridge` stack, then uses that layer for progress chrome, recap/concept templates, and a short orientation block at the start of Part 2. v20 (architecture / Backstage) stays out.

**Reuse, do not invent a second language.** Today we already have HTML comments (`<!-- lessons -->`, `<!-- .slide: class="…" -->`, `<!-- backing-lesson: -->`, `<!-- steckbrief:generated -->`, `<!-- hand:begin -->`), a spine menu that splices `lessons/<id>.md`, and `presentation/bridge/` templates. New directives stay HTML comments processed at assemble time (the same job `build-deck` already does — closer to “expand includes then splice” than to a new Scala Spray renderer). Prefer extending those comments over `{{mustache}}` or a JS framework swap.

**Series (prose only — each milestone is a flat H2, as `spec-check` requires).** M1a–c compose. M2 strips notes. M3a–e are header chrome (implement in order; M3c replaces M3a/M3b layout; M3e changes fill granularity). M4a–b are templates. M5a–b are authored orientation slides. M6 places recaps and warms Steckbrief copy on Part 2.

**M3 numbering.** The second “M3b” (UTF-8 emojis on the progress line) is **M3d**. M3c supersedes M3a’s layout: the section model stays; the chrome is replaced. M3e keeps that strip but advances the bar **per slide within a break-bounded round**, not per `--` section.

**Notation.**

- **Spine** — `presentation/deck-software-part*.md` with a `<!-- lessons -->` menu (`==` part, `--` block, lesson ids). `build-deck` splices listed files into `.build/`.
- **Directive** — an HTML comment expanded at assemble time (include, template call, or slide metadata). Not a live runtime import in the browser.
- **Slide kind** — `listen` | `work` | `discuss` (and existing `💡` theory / `🏝️` journey / `🛠️` in-room as icons). Kind lives in **metadata**, not in the heading string (M1b). Heading emojis remain allowed as decoration.
- **Section** — a spine `-- <title>` block (fallback: `==` part if a block is unnamed). Progress chrome is computed from sections, not from every vertical slide.
- **Progress chrome** — header UI: section index, solid/dashed journey line, optional kind icons, `Next: <header>`. Reveal’s built-in slide number may move to the footer.
- **Template** — a markdown fragment under `presentation/bridge/` (Steckbrief already exists) invoked by a directive with named arguments (e.g. lesson id).
- **Recap slide** — short decompress slide at a section (or part) boundary: what we just did, what comes next, no new theory.
- **Concept slide** — recurring card: name, short description, when to use / when not, optional picture.

## M1a: Template registry and call sites (Status: IMPLEMENTED)

Directors pick prepared units (Steckbrief, later recap/concept) and drop them into a spine or lesson file in any order. Calling a template must not require copying the fragment by hand.

**Acceptance Criteria:**

- [x] happy-documented-call-form-exists-html-comment: A documented call form exists (HTML comment; exact syntax pinned at implement time). At least Steckbrief is invokable with a journey lesson id (e.g. a comment that names template `steckbrief` and `lesson=refine-1`), expanding to the same shape `presentation-bridge` already generates.
- [x] sad-templates-live-registry-directory-default-presentation: Templates live in a registry directory (default: `presentation/bridge/`, including today’s `steckbrief.md`). Adding a new template is a new file plus a name; `build-deck` / bridge does not hard-code only Steckbrief after this milestone.
- [x] happy-spine-list-normal-lesson-id-rely: A spine can list a normal lesson id **or** rely on an in-file directive; assemble still exits 0 and `.build/` contains the expanded markdown. Existing `bindings.yaml` + generated `lesson-*` files keep working until callers migrate.
- [x] sad-unit-fixture-test-expands-one-steckbrief: A unit or fixture test expands one Steckbrief call and asserts the output contains the backing lesson slug and Steckbrief markers. It does not start Claude or a long-lived present server.

**Implementation Details:**

- Pinned form: `<!-- @<template>(key=value, ...) -->` e.g. `<!-- @steckbrief(lesson=refine-1) -->`. Documented in `presentation/bridge/README.md`.
- Expander: `presentation/.bin/directives.py`. Registry = `presentation/bridge/*.md` (minus bindings/README). `@steckbrief` calls `presentation-bridge` render helpers; other stems do `{{KEY}}` substitution.
- `build-deck` expands directives in each spliced lesson and in the spine before/after the `<!-- lessons -->` marker.
- Tests: `tests/v24_deck_directives_test.py` (`TemplateRegistryM1a`).

**How to test:**

```sh
python3 -m unittest tests.v24_deck_directives_test.TemplateRegistryM1a -v
python3 -c "import importlib.util; from pathlib import Path; p=Path('presentation/.bin/directives.py'); s=importlib.util.spec_from_file_location('d', p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(m.expand_text('<!-- @steckbrief(lesson=refine-1) -->')[:200])"
just present-build
```

## M1b: Headings are free; kind is metadata (Status: IMPLEMENTED)

`build-deck --lint` currently requires `# 💡 <Name> <n>` or `# 🏝️ <Name> <n>` (or a drawing heading). That couples storytelling titles to checks. Keep the checks; move the contract to comments.

**Acceptance Criteria:**

- [x] happy-lesson-unit-file-use-first-heading: A lesson/unit file may use any first `#` heading text (including no emoji, or an emoji that is not 💡/🏝️). Lint still passes when a **slide metadata comment** (exact form pinned; prefer extending `<!-- .slide: … -->` or a sibling `<!-- slide: … -->`) records at least `kind` (`listen` | `work` | `discuss` or the documented 💡/🏝️/🛠️ mapping).
- [x] sad-agenda-icon-behaviour-reads-metadata-documented: Agenda / icon behaviour reads that metadata (with a documented fallback if the comment is missing: today’s first-line emoji rules). A heading that contains 💡 does not by itself fail a check if metadata says otherwise.
- [x] sad-drawing-slides-stay-documented-special-case: Drawing slides stay a documented special case (figure, no exercise) without forcing an icon in the title.
- [x] sad-unit-fixture-test-fixture-file-free: A unit or fixture test: a fixture file with a free heading + valid metadata lints; the same file without metadata and without the old emoji heading fails. It does not start Claude.

**Implementation Details:**

- Pinned form: `<!-- slide: kind=listen -->` (sibling to reveal-md `<!-- .slide: … -->`). Kinds `listen`→💡, `work`→🏝️, `discuss`→💬; aliases in `directives.KIND_ALIASES`.
- `validate_lesson_source` in `build-deck` accepts free H1 when kind is set; emoji headings remain the no-meta fallback. Docs in `presentation/bridge/README.md`.
- Tests: `FreeHeadingM1b` in `tests/v24_deck_directives_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v24_deck_directives_test.FreeHeadingM1b -v
just present-check
```

## M1c: Include directive for split files (Status: IMPLEMENTED)

Spines stay short. Bodies can live in subfiles without inventing a second splice path besides `build-deck`.

**Acceptance Criteria:**

- [x] happy-include-directive-html-comment-path-relative: An include directive (HTML comment; path relative to `presentation/` or a lesson id, pinned) inlines another markdown file at assemble time. Nested includes are either bounded (max depth pinned, ≥1) or forbidden — behaviour pinned and tested.
- [x] sad-cycles-fail-assemble-file-line-path: Cycles fail assemble with a file+line (or path) error. Missing targets fail closed.
- [x] happy-present-build-build-deck-still-produces: `just present-build` (or `build-deck`) still produces Part 1 and Part 2 spines; at least one real include is used in a listed file or a fixture the test reads.
- [x] sad-unit-fixture-test-covers-expand-missing: A unit or fixture test covers expand, missing file, and cycle (if cycles are allowed to be nested). It does not start Claude.

**Implementation Details:**

- Pinned form: `<!-- @include(path=snippets/…) -->` or `<!-- @include(lesson=<id>) -->`. Max depth `INCLUDE_MAX_DEPTH = 4` in `directives.py`.
- Part 2 spine includes `snippets/v24-compose-marker.md` under “How this works”.
- Tests: `IncludeDirectiveM1c` in `tests/v24_deck_directives_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v24_deck_directives_test.IncludeDirectiveM1c -v
just present-build
rg 'v24-include:ok' presentation/.build/deck-software-part2.md
```

## M2: Strip uncurated speaker notes and keep them gone (Status: PENDING)

Reveal-md speaker notes (`Note:` lines / `<aside class="notes">`) were never curated and add AI slop that later edits treat as source. The lesson template already says the deck carries no speaker notes. Make that true and mechanical.

**Acceptance Criteria:**

- [ ] happy-milestone-file-presentation-lessons-presentation-deck: After this milestone, no file under `presentation/lessons/` or `presentation/deck-software-part*.md` (and assembled `.build/` of those spines) contains reveal-md speaker notes (`Note:` as a notes marker, or `<aside class="notes">`). Code fences and the word “notes” in body copy are allowed.
- [ ] sad-deterministic-check-script-present-check-step: A deterministic check (script and/or `just present-check` step, path pinned) fails when such a notes marker reappears outside fences. It does not start Claude or a present server.
- [ ] sad-unit-fixture-test-temp-file-note: A unit or fixture test: a temp file with a `Note:` notes marker fails the check; a fixture without it passes. Existing lesson files pass after the strip.

## M3a: Section progress; move conflicting chrome to the footer (Status: ✅ DONE)

Rejoin after distraction: show **where we are in the journey**, not only a slide index. First chrome: section-based progress at the **top center**. Today’s top-right deck title (and anything else that collides) moves to the **footer** with the logo / slide number as needed.

**Acceptance Criteria:**

- [x] happy-runtime-header-region-shows-progress-derived: At runtime, a header region shows progress derived from spine **section** headers (`--` blocks, with a documented fallback). Title slides may hide it.
- [x] happy-static-labels-currently-occupy-top-right: Static labels that currently occupy the top-right (deck title) move to the footer when they would overlap the header progress. Reveal slide numbers, if shown, are footer-side, not competing with the new header.
- [x] sad-unit-fixture-test-asserts-js-css: A unit or fixture test asserts the JS/CSS hooks (selectors/classes pinned) exist and that section titles are available to the chrome (e.g. data attributes written at assemble, or a JSON sidecar). It does not require a human to watch the browser; a headless query or static HTML fixture is enough. It does not start Claude.

**Implementation Details:**

- Sections = spine `--` blocks; unnamed block falls back to parent `==` part title (`section_titles` in `build-deck`).
- Assemble stamps `data-section-index|title|count|next` on every slide fragment in a section; title slides / wrap-up stay unstamped (chrome hides).
- Sidecar: `presentation/.build/<spine-stem>.sections.json`.
- Theme: `.deck-progress` header; `.presentation-title` moved to footer (`bottom`/`right`). Slide numbers stay bottom-right.
- Tests: `tests/v24_progress_chrome_test.py` (`SectionProgressM3a`).

**How to test:**

```sh
python3 -m unittest tests.v24_progress_chrome_test.SectionProgressM3a -v
just present software-part2
# Open a lesson slide (not the title): header progress visible; deck title bottom-right.
```

## M3b: Next section label in the header (Status: ✅ DONE)

**Acceptance Criteria:**

- [x] happy-header-shows-next-next-section-title: The header shows `Next: <next section title>` (or the documented last-section copy) at the **top right** of the header row. It updates when the current section changes, not necessarily on every vertical slide.
- [x] sad-last-section-pinned-string-next-close: Last section has a pinned string (e.g. `Next: close` / `Next: —`). A test asserts the copy or the data source for “next” exists. It does not start Claude.

**Implementation Details:**

- Pinned last-section copy: `Next: close` (`LAST_SECTION_NEXT` in `build-deck` and `hivemind.js`).
- `data-section-next` omitted on the last section; JS fills `close`.
- Tests: `NextLabelM3b` in `tests/v24_progress_chrome_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v24_progress_chrome_test.NextLabelM3b -v
```

## M3c: Full-width bar, dots, numbering, next at the end (Status: ✅ DONE)

Replace M3a/M3b layout with one header strip. Numbering **left**; progress **full width**; `Next:` **right-aligned at the end of the bar**. Solid line = elapsed sections; dashed = remainder. One **dot per section**, linearly placed; dots **stay put** across slide transitions; only the solid/dashed fill and the next-title text update.

**Acceptance Criteria:**

- [x] happy-header-layout-matches-description-above-left: Header layout matches the description above (left index, full-width line, right-aligned next title). M3a top-center-only and M3b separate top-right placement are superseded.
- [x] happy-dot-count-equals-section-count-active: Dot count equals the section count of the active spine. Positions are stable for a given spine (same coordinates on every slide of that section).
- [x] sad-test-headless-fixture-asserts-class-names: A test or headless fixture asserts class names / data attributes for elapsed vs remaining and for per-section dots. It does not start Claude.

**Implementation Details:**

- Layout classes: `.deck-progress-index` | `.deck-progress-bar` (`.deck-progress-track` dashed underlay + `.deck-progress-elapsed` solid cover) | `.deck-progress-dot` (+ `is-elapsed` / `is-current` / `is-remain`) | `.deck-progress-next`.
- Dots rebuilt only when `data-section-count` changes; left % = `i / (count - 1)`.
- Tests: `FullWidthBarM3c` in `tests/v24_progress_chrome_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v24_progress_chrome_test.FullWidthBarM3c -v
just present software-part2
```

## M3d: Kind icons on the progress line (Status: PENDING)

**Acceptance Criteria:**

- [ ] sad-section-first-slide-kind-metadata-matching: When a section (or its first slide) has a kind in metadata, the matching UTF-8 emoji is drawn on that section’s dot (or adjacent). Mapping pinned (at least listen / work / discuss, and 💡/🏝️/🛠️ if those remain as kinds). Missing kind → no emoji, still a dot.
- [ ] sad-test-asserts-mapping-table-exists-code: A test asserts the mapping table exists in code or a small JSON/YAML next to the theme, and that a fixture section with `kind=work` emits the work emoji. It does not start Claude.

## M3e: Per-slide progress within a break round (Status: ✅ DONE)

Section-only fill (M3a/M3c) jumps only when a `--` block changes, so the bar looks stuck for long stretches. Trainers want a continuous signal: **how far until the next break**. A **round** is the contiguous lesson slides from the previous `~~ Break` (or the start of the lesson list) through the check-in and break that ends that slot — then the bar resets.

**Acceptance Criteria:**

- [x] happy-progress-index-and-fill-advance-every: Progress index and fill advance on every reveal slide within the current round (horizontal and vertical fragments stamped at assemble). Title / wrap-up slides without round metadata still hide the chrome.
- [x] happy-after-break-round-resets-index: After a `~~ Break` (check-in + break slides close the round), the next content slide starts a new round at index `1 / N` for that round’s slide count. Dot count equals the slide count of the **current** round and rebuilds when the round changes.
- [x] sad-unit-fixture-test-asserts-data-round: A unit or fixture test asserts `data-round-index` / `data-round-slide` / `data-round-count` (names pinned) on assembled slides, including a reset after a break in a fixture or Part 2 spine. It does not start Claude.

**Implementation Details:**

- Assemble buffers bodies until `~~ Break` (check-in + break close the round), then stamps each fragment with `data-round-index|slide|count`. Trailing lessons after the last break form a final round.
- Counting starts at the first body inside `<!-- lessons -->` (the first `--` divider). Spine slides **before** that marker (title, timetable, …) and **after** the spliced list are never stamped — chrome stays hidden. To include a slide in a round, list it (or its lesson) inside the menu; there is no per-slide opt-in outside that structure.
- `hivemind.js` drives index / fill / dots from round attrs; `Next:` stays section-based (`data-section-next`). Dashed track (`.deck-progress-track`, 1px) spans the full bar; solid elapsed (1.5px) grows over it and covers dashes. Sidecar gains a `rounds` array.
- Tests: `RoundProgressM3e` in `tests/v24_progress_chrome_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v24_progress_chrome_test.RoundProgressM3e -v
just present software-part2
# Step through lessons: index advances each slide; after a Break slide the bar resets.
# Opening title/timetable slides hide chrome; dashed remain should not crawl.
```

## M4a: Recap template (Status: PENDING)

Recaps are decompress, not new theory.

**Acceptance Criteria:**

- [ ] edge-recap-template-m1a-registry-expands-directive: A recap template in the M1a registry expands from a directive with at least: previous section title, 3–7 bullets of “what we did”, optional “next”. No new concept names that are not already in those bullets.
- [ ] sad-invoking-fixture-listed-file-produces-recognizable: Invoking it from a fixture or a listed file produces a recognizable recap heading (pinned, e.g. `Recap` or `## Recap`). A unit test asserts the required fields fail closed if missing. It does not start Claude.

## M4b: Concept template (Status: PENDING)

Recurring card for a term.

**Acceptance Criteria:**

- [ ] sad-concept-template-expands-name-short-description: A concept template expands with: **name**, short **description**, **when to use**, **when not to use**, optional **image** path. Missing image is allowed; missing name or description fails closed.
- [ ] sad-unit-fixture-test-expands-one-concept: A unit or fixture test expands one concept and asserts those headings/labels appear. It does not start Claude.

## M5a: Zoom and chat protocol (Status: PENDING)

Content, not a template: ordinary lesson files or includes. Part 1 did not state this contract.

**Acceptance Criteria:**

- [ ] happy-part-shared-orientation-unit-included-part: Part 2 (and/or a shared orientation unit included by Part 2) has slides that state at least: (1) **raise hand** to ask a question; (2) **yes/no** reactions for a fast check-in; (3) **slower/faster** reactions for pace; (4) **chat** for blocking problems (login, clone, `just prepare`) vs conceptual questions (Zoom Q&A if that remains the Part 2 rule from v19); (5) if type is unreadable, say so or write in chat (no new custom Zoom reaction required unless implement pins one).
- [ ] sad-unit-listed-early-part-spine-first: The unit is listed early in the Part 2 spine (before the first owed/rushed lesson). A test asserts the lesson id is in `deck-software-part2.md` `<!-- lessons -->` and that the file mentions raise hand, yes/no, slower/faster, and chat. It does not start Claude.

## M5b: When you act (Status: PENDING)

Part 1 wanted more interaction than time allowed; ~30 people pushed us to demo + optional follow-along. That compromise was not on the slides.

**Acceptance Criteria:**

- [ ] happy-orientation-slide-unit-m5a-immediate-neighbour: An orientation slide (same unit as M5a or an immediate neighbour, pinned) states: trainers **demo**; participants **may follow along** with `just prepare <lesson>`; catching up is allowed; **when a 🛠️ / work kind starts**, a short hint or motivational line says what to do (watch vs type).
- [ ] sad-test-asserts-copy-exists-pinned-phrases: A test asserts that copy exists (pinned phrases or kind `work`). It does not start Claude.

## M6: Place recaps and warm up Steckbrief copy on Part 2 (Status: PENDING)

Mechanism without placement will not change the room. After M4/M1, Part 2 actually uses recaps as breathers and stops shipping empty Steckbrief lead-ins for lessons we still run.

**Acceptance Criteria:**

- [ ] happy-block-part-spine-contains-two-lessons: Each `--` block on the Part 2 spine that contains two or more lessons ends with a recap (template or file) before the next block divider, **or** Implementation Details name the one block that is too short for a recap.
- [ ] sad-journey-backed-steckbrief-listed-part-spine: Every `🏝️` / journey-backed Steckbrief listed on the Part 2 spine has a non-placeholder intro (not only “Try this prompt…” with no why). A test flags empty or below a pinned minimum length, or a deny-list of dull stems. It does not start Claude.
- [ ] happy-re-including-refined-part-lesson-file: Re-including a refined Part 1 lesson file on Part 2 uses M1 directives (include or template), not a pasted duplicate. At least one such include is asserted, **or** Implementation Details record that Part 2 still lists the same `lessons/<id>.md` path (one file, two spines) which already satisfies “no duplicate”.

## Non-goals

- Replacing reveal-md (Slidev/Marp) in this version.
- Speaker-note **authoring** as a feature; M2 only removes and gates.
- Rewriting every Part 1 theory lesson’s body (orientation + recap placement + Steckbrief intros on what Part 2 lists).
- v19 lesson substitutions (sdd2, sandbox2 TODOs, etc.) except where a directive include is the reuse path.
- v20 architecture / Backstage lessons.
- Timing minutes in the spine (v19 still owns budgets in the spec, not in `build-deck`).
- A live browser-only import (no extra HTTP includes at present time).
