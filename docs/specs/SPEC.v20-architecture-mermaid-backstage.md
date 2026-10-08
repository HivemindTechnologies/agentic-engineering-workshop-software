# SPEC.v20: Architecture as code — Mermaid catalog to Backstage

Beyond the code-centric journey (specs → implement → gates), the next workshop track treats **design-time architecture** the same way: structured files as the interface, AI-assisted edits, and deterministic checks. Participants start from a **markdown + Mermaid** proto software catalog (one landscape, readable in an IDE), then converge on the **Backstage.io system model** as a navigable architecture hub — still as code, still promptable.

**Ownership.** Odd-numbered outer specs are Johannes’s track; even-numbered ones (this file included) are Isaias’s. v19 may land in parallel elsewhere; this work does not wait on it.

**Fix point.** Shared reference / later lesson material source: [HivemindTechnologies/backstage-poc](https://github.com/HivemindTechnologies/backstage-poc) (prototypical software catalog). Lessons for this track start in the **existing** workshop setup (`workshop/JOURNEY.md`, `just prepare`, current flake/shell); structural journey-selection / flake thaw from other specs can absorb the track later.

**Narrative arc.**

1. Spec-driven ideas apply **before** the first line of product code — after sprouts / business need, in the conceptual design phase.
2. High-level component landscapes want **graphics**: Mermaid in markdown is the lightweight entry.
3. Imposed structure (naming, kinds, DFD vs dependency) enables **deterministic checks** and a ubiquitous language.
4. **Backstage** supplies a generic meta-model (system model). Dependencies and **dataflow / lineage** are different views; Backstage ships the former — this track keeps dataflow first-class in Mermaid (and later runtime verification / 3-way diffs as aspiration).
5. **Macro vs micro docs:** the catalog is the standardised company entry point (kinds, relations, shareable URLs, OpenAPI in-UI for APIs). Per-entity **TechDocs** plus Overview **View Source** / **View TechDocs** / **edit** annotations give each Component, Resource, and API its own microscopic documentation and PO-friendly edit/source jumps without requiring an IDE.
6. Target: architecture as code with the same 3-way-diff spirit as IaC (desired ↔ last known ↔ observed), combining design-time intent with operations — approached stepwise; full OpenTelemetry ↔ catalog reconciliation is **out of scope** for this version’s acceptance tests.

**Notation.**

- **Proto catalog** — markdown sources that describe the landscape before Backstage YAML: preferably one file per component plus landscape diagrams; the journey’s first lesson may start from a single `ARCHITECTURE.md` that embeds the full Mermaid set.
- **Dataflow diagram (DFD)** — who writes/reads what through stores (topics, buckets, tables); not the same as a dependency graph.
- **Dependency diagram** — module/service depends-on edges; aligns with Backstage relations; must not be mixed into a DFD.
- **System model (core)** — Backstage entity kinds used in this track: **Component**, **Resource**, **API** only ([system model docs](https://backstage.io/docs/features/software-catalog/system-model/)). Advanced kinds (group, user, system, domain, …) may appear in reference slides but are not required in catalog exercises here.
- **Provenance sidecar** — for any pulled external binary asset `path/to/name.ext`, a sibling `path/to/name.ext.origin.md` records at least the source URL (and optional license/retrieved-at notes).
- **Mermaid skill** — Claude skill encoding the working agreements in `MERMAID-motivation.md` (DFD vs dependency, subgraph rules, no theme colors, two shapes, stroke semantics).
- **Entity TechDocs** — per-entity documentation published through Backstage TechDocs, linked by `metadata.annotations["backstage.io/techdocs-ref"]` (see [TechDocs](https://backstage.io/docs/features/techdocs/)).
- **Overview deep links** — annotations that drive Overview actions: source (`backstage.io/source-location` / `github.com/project-slug`), TechDocs (same `techdocs-ref`), and edit/view (`backstage.io/edit-url`, `backstage.io/view-url`) so non-IDE users can open docs and sources from the UI.

## M0: Sync and `architecture` branch (Status: ✅ DONE)

Work for this track lives on a dedicated branch so Johannes’s odd-spec work on `main` (or elsewhere) does not collide by default.

**Acceptance Criteria:**

- [x] happy-origin-fetched-local-main-rebased-fast: `origin` has been fetched; local `main` is rebased or fast-forwarded onto the latest `origin/main` (or the agreed base) before the branch tip is cut; the base commit is recorded in Implementation Details.
- [x] happy-branch-architecture-exists-intended-landing-branch: Branch `architecture` exists and is the intended landing branch for v20 implementation commits; `docs/specs/SPEC.v20-architecture-mermaid-backstage.md` is present on that branch.
- [x] sad-test-documented-one-liner-milestone-test: The test (or a documented one-liner in the milestone test file) asserts the spec path exists and that `git rev-parse --abbrev-ref HEAD` is `architecture` when run in the director workflow for this track — or, if CI stays on `main`, asserts the file exists and documents that implementation happens on `architecture`. It does not start Claude.

**Implementation Details:**

- Fetched `origin`; local `main` tracks `origin/main` at `d9be711c0156a79ec662977d4f8b15a43bfa0f9a` (`add todo.md`).
- Branch `architecture` was cut from that tip; v20 implementation happens on `architecture` (CI may still run tests on `main` once merged — the test accepts either HEAD=`architecture` or spec-on-disk + this note).
- Spec path: `docs/specs/SPEC.v20-architecture-mermaid-backstage.md`.
- Test: `tests/v20_architecture_test.py` (`ArchitectureM0`).

**How to test:**

```sh
git rev-parse --abbrev-ref HEAD
python3 -m unittest tests.v20_architecture_test.ArchitectureM0 -v
```

## M1: Bring in the Backstage POC (Status: ✅ DONE)

Vendoring or submodule-cloning the POC must make the catalog and app sources available inside this repo without requiring directors to hunt another clone.

**Acceptance Criteria:**

- [x] happy-backstage-poc-https-github-com-hivemindtechnologies: The [backstage-poc](https://github.com/HivemindTechnologies/backstage-poc) tree (or a documented sparse subset sufficient to run the software catalog) lives under a pinned path in this repo (e.g. `workshop/material/architecture/backstage-poc/` or `third_party/backstage-poc/` — exact path in Implementation Details).
- [x] happy-provenance-recorded-remote-url-commit-sha: Provenance is recorded: remote URL, commit SHA (or tag), and how it was obtained (subtree, submodule, or copy). Refresh steps are documented in a short README next to that path.
- [x] happy-root-product-todo-list-app-code: Root product todo-list app code is unchanged by this milestone.
- [x] sad-test-asserts-pinned-path-exists-contains: The test asserts the pinned path exists, contains expected catalog markers (e.g. `catalog-info` / `app-config` / package manifest — names pinned), and that the README names the upstream URL + SHA. It does not start Claude or a Backstage server.

**Implementation Details:**

- Path: `third_party/backstage-poc/` (full tree minus `.git` / `node_modules` / `dist`). Kept out of `workshop/material/` so term-drift / material text scanners do not read PNGs and the Yarn release binary as UTF-8.
- Provenance: `VENDOR.md` (upstream README kept as `README.md`). SHA `f105112ba9427637a45814168543c6e46df43ec6`, shallow clone + rsync.
- Markers: `backstage-app/package.json`, `app-config.yaml`, `catalog-info.yaml`, `catalog-entities/catalog.yaml`.
- Test: `ArchitectureM1` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
ls third_party/backstage-poc/VENDOR.md third_party/backstage-poc/catalog-entities/catalog.yaml
python3 -m unittest tests.v20_architecture_test.ArchitectureM1 -v
```

## M2: Run the POC in the Nix develop shell (no Docker) (Status: ✅ DONE)

Participants and directors should start the catalog from the same shell story as the rest of the workshop. Prefer Nix-provided Node (and friends) over Docker Compose.

**Acceptance Criteria:**

- [x] sad-repo-documented-develop-entry-nix-develop: From the repo’s documented develop entry (`nix develop` and/or a `just` recipe pinned in Implementation Details), the vendored POC can install deps and start the Backstage app **without Docker**.
- [x] sad-required-node-yarn-pnpm-tooling-provided: Required Node (and any yarn/pnpm) tooling is provided by the flake used for this track (root `flake.nix` thaw on `architecture`, or `outer/flake.nix` — choice pinned). The recipe fails with an actionable message if those tools are missing.
- [x] happy-short-director-participant-note-lists-url: A short director/participant note lists the URL/port to open and the stop command.
- [x] sad-test-asserts-flake-recipe-presence-start: The test asserts flake/recipe presence and that start docs mention no Docker; a smoke path may be a dry `node --version` / package-manager check inside the shell fixture, not a full CI boot of Backstage unless Implementation Details opt in. It does not start Claude.

**Implementation Details:**

- Root `flake.nix` thawed on `architecture`: adds `pkgs.nodejs_22`; Yarn 4.4.1 comes from the POC’s `backstage-app/.yarn/releases/yarn-4.4.1.cjs` (not a separate Nix yarn package).
- Recipes: `just architecture-backstage-install` | `architecture-backstage-start` | `architecture-backstage-stop`. Start runs **workspace** `backend` + `app` (`yarn start` / repo start exits under nohup). UI **http://localhost:3030** via `app-config.architecture.yaml` (avoids Grafana/Docker on :3000); backend :7007. Requires Node 22|24 from `nix develop`. Default `MCP_TOKEN=workshop-dev-token`. Pid/log under `.cache/architecture-backstage.*`.
- Docs: `third_party/backstage-poc/VENDOR.md`.
- Test: `ArchitectureM2` in `tests/v20_architecture_test.py` (no live Backstage boot in CI).

**How to test:**

```sh
just --list | rg architecture-backstage
python3 -m unittest tests.v20_architecture_test.ArchitectureM2 -v
```
Steps: from `nix develop`, run `just architecture-backstage-install` then `architecture-backstage-start`, open http://localhost:3030, then `architecture-backstage-stop`.

## M3a: TechDocs for cart-service (Status: ✅ DONE)

Backstage is the **macroscopic** catalog layer; each entity still needs a **microscopic** docs story. Today POC entities lack `backstage.io/techdocs-ref`, so Docs shows “Missing Annotation”. M3a–M3e wire TechDocs and Overview deep links; start with **`cart-service`** (top of the Home list) as the visual fixture, then Overview buttons, then spread to all Components / Resources / APIs. Journey/storytelling should keep this macro-vs-micro frame.

Prove one end-to-end path: minimal markdown docs + `backstage.io/techdocs-ref` on `cart-service` so the entity Docs tab renders real content.

**Acceptance Criteria:**

- [x] happy-minimal-techdocs-tree-cart-service-exists: A minimal TechDocs tree for `cart-service` exists under a pinned path in the vendored POC (e.g. `catalog-entities/docs/cart-service/` or beside the entity YAML — path pinned in Implementation Details), with at least an `mkdocs.yml` (or Backstage-equivalent) and an `index.md` that states what the service does in a few sentences.
- [x] happy-component-cart-service-yaml-entity-home: `Component:cart-service.yaml` (the entity Home lists first) carries `metadata.annotations["backstage.io/techdocs-ref"]` pointing at that docs tree (recommended form `dir:<relative>` or `url:…` — form pinned).
- [x] sad-m2-stack-running-opening-cart-service: With the M2 stack running, opening `cart-service` → **Docs** no longer shows only the missing-annotation empty state; the page shows the committed doc content (manual director check allowed; test asserts annotation + docs files on disk).
- [x] sad-test-asserts-annotation-value-docs-files: The test asserts the annotation value and that the docs files exist; it does not start Claude or require a live browser in CI.

**Implementation Details:**

- Docs tree: `third_party/backstage-poc/catalog-entities/docs/cart-service/` (`mkdocs.yml` + `docs/index.md`).
- Annotation on `Component:cart-service.yaml`: `backstage.io/techdocs-ref: dir:./docs/cart-service` (relative to `catalog-entities/`).
- Workshop TechDocs: `app-config.architecture.yaml` sets `techdocs.generator.runIn: local` (no Docker). Flake provides mkdocs/mkdocs-material only; run `just architecture-techdocs-deps` once for `mkdocs-techdocs-core` (repo-local `.cache/techdocs-venv`). `architecture-backstage-start` prepends that venv to `PATH` (flake mkdocs alone aborts: plugin `techdocs-core` not installed).
- Restart Backstage after catalog/annotation changes so the entity reloads. Manual UI check: Home → `cart-service` → Docs.
- Test: `ArchitectureM3a` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3a -v
```
Steps: with Backstage running, Home → `cart-service` → Docs (content, not missing-annotation).

## M3b: Overview View Source for cart-service (Status: ✅ DONE)

Connect the Overview **source** deep link to a real location so the UI navigates to underlying code (or a documented stand-in for this bogus catalog).

**Acceptance Criteria:**

- [x] happy-cart-service-annotation-link-backstage-uses: `cart-service` has the annotation(s) / link(s) Backstage uses for source navigation, pinned to what this demo’s Overview actually exposes (AboutCard **VIEW SOURCE** and/or Overview **Links**).
- [x] happy-director-notes-describe-what-opens-demo: Director notes describe what opens for this demo (URL or path), that it is intentional for the workshop story, and any TechDocs coupling (e.g. why a GitHub `source-location` was avoided).
- [x] sad-test-asserts-those-keys-values-present: The test asserts those keys/values are present on `cart-service`. It does not start Claude.

**Implementation Details:**

- GitHub `backstage.io/source-location: url:…` **breaks** local `techdocs-ref: dir:…` (DirectoryPreparer resolves dir against source-location → GitHub API 404). Not used.
- AboutCard **VIEW SOURCE** via workshop `DemoEntityAboutCard` + `demo.example.com/view-source` (HTTP URL). Same URL on Overview **Links** / `EntityLinksCard`.
- Documented in `OVERVIEW-LINKS.md`.
- Test: `ArchitectureM3b` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3b -v
```
Steps: Overview of `cart-service` → VIEW SOURCE / Links open the demo stand-in URL.

## M3c: Overview View TechDocs for cart-service (Status: ✅ DONE)

Confirm Overview **VIEW TECHDOCS** and the **Docs** tab share the same TechDocs target as M3a.

**Acceptance Criteria:**

- [x] happy-m3a-place-director-notes-document-overview: With M3a in place, director notes document that Overview **VIEW TECHDOCS** and the **Docs** tab both reach the `cart-service` TechDocs (same `techdocs-ref`).
- [x] happy-extra-annotation-ui-config-required-overview: If an extra annotation or UI config is required for the Overview button beyond M3a, it is added and pinned; otherwise Implementation Details state that the M3a annotation alone is sufficient.
- [x] sad-test-asserts-techdocs-annotation-still-present: The test asserts the TechDocs annotation still present and that director notes mention both **VIEW TECHDOCS** and the Docs tab. It does not start Claude.

**Implementation Details:**

- M3a `backstage.io/techdocs-ref` alone is sufficient for Overview **VIEW TECHDOCS** (`TECHDOCS_ANNOTATION` / `buildTechDocsURL` in AboutCard). No extra annotation added.
- Documented in `OVERVIEW-LINKS.md`.
- Test: `ArchitectureM3c` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3c -v
```
Steps: Overview → VIEW TECHDOCS and Docs tab both show cart-service TechDocs.

## M3d: Overview edit affordance for cart-service (Status: IMPLEMENTED)

Wire the Overview pencil / **edit** control so non-IDE users (e.g. POs) can jump toward editing the entity or its docs in a browser-friendly way.

**Acceptance Criteria:**

- [x] happy-cart-service-carries-backstage-io-edit: `cart-service` carries `backstage.io/edit-url` (and/or `backstage.io/view-url` if required by the UI) pointing at an editable target for this demo (e.g. GitHub edit URL, documented local limitation, or a docs path URL — choice pinned).
- [x] sad-director-notes-explain-what-overview-edit: Director notes explain what the Overview edit control opens and the intended workshop story (edit docs/catalog without an IDE).
- [x] happy-known-limitations-file-vs-hosted-edit: Known limitations (e.g. `file://` vs hosted edit) are stated in those notes so journey slides can be honest.
- [x] sad-test-asserts-edit-related-annotation-cart: The test asserts the edit-related annotation(s) on `cart-service` and that notes mention the edit control. It does not start Claude.

**Implementation Details:**

- `backstage.io/edit-url` → GitHub edit of `catalog-entities/docs/cart-service/docs/index.md`.
- Notes: `OVERVIEW-LINKS.md` (pencil story + private-repo 404 limitation).
- Test: `ArchitectureM3d` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3d -v
```
Steps: Overview pencil / edit opens the documented edit URL (see `OVERVIEW-LINKS.md`).

## M3e: Spread docs and deep links across Components, Resources, and APIs (Status: IMPLEMENTED)

Once M3a–M3d (and TechDocs UX polish M3f/M3g) work on `cart-service`, give every catalog **Component**, **Resource**, and **API** the same microscopic documentation angle: TechDocs stub, source, and edit/view URLs; APIs also keep a rendered OpenAPI (or equivalent) definition in the UI as the central contract goto.

**Acceptance Criteria:**

- [x] happy-component-yaml-resource-yaml-api-yaml: Every `Component:*.yaml`, `Resource:*.yaml`, and `API:*.yaml` under the vendored `catalog-entities/` has `backstage.io/techdocs-ref` (or a documented shared TechDocs entity pattern) and a minimal docs stub (may share a template; content can be short and entity-specific).
- [x] happy-those-entities-carry-source-edit-view: Those same entities carry source and edit/view annotations consistent with M3b/M3d (pattern pinned), so Overview actions are not cart-service-only.
- [x] happy-api-yaml-spec-definition-text-openapi: Each `API:*.yaml` has a `spec.definition` (or `$text` / OpenAPI path — form pinned) so the API entity page can render the contract inside Backstage.
- [x] happy-short-director-journey-note-states-macro: A short director/journey note states the macro vs micro split: Backstage catalog = standardised landscape and shareable URLs; per-entity TechDocs / OpenAPI = freedom inside each service, resource, or API.
- [x] sad-test-enumerates-component-resource-api-entity: The test enumerates Component/Resource/API entity files and asserts techdocs-ref (and API definition presence) on each; it does not start Claude.

**Implementation Details:**

- Per entity: `docs/<name>/` + `techdocs-ref: dir:./docs/<name>`, `demo.example.com/view-source`, `backstage.io/edit-url`, Links `Source (GitHub stand-in)`.
- APIs already had inline OpenAPI `spec.definition`; API entity page gained a **Docs** tab.
- Macro/micro note: `catalog-entities/docs/MACRO-MICRO.md`.
- UI: `DemoEntityAboutCard` + `EntityLinksCard` on Overview; replaces stock `EntityAboutCard` for VIEW SOURCE.
- Test: `ArchitectureM3e` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3e -v
```
Steps: pick another Component/Resource/API → Docs / source / edit; API page shows definition + Docs.

## M3f: TechDocs in-doc search for cart-service (Status: ✅ DONE)

Docs render, but the in-page **Search cart-service docs** bar returns **No results found** for terms that clearly appear in the page (e.g. “role” under the Role heading). MkDocs does emit a `search/search_index.json` that contains those strings — so this is likely Reader/UI wiring (path, worker, Material vs Backstage shadow DOM), not missing source text.

**Acceptance Criteria:**

- [x] happy-searching-word-present-cart-service-techdocs: Searching a word present in `cart-service` TechDocs (e.g. `role` or `checkout`) from the Docs tab search box yields at least one hit that navigates to or highlights the matching section (manual director check allowed).
- [x] sad-root-cause-documented-index-missing-vs: Root cause is documented (index missing vs index present but Reader cannot load it vs Backstage search collator required, etc.) under `catalog-entities/docs/cart-service/` or `docs/architecture/poc/`.
- [x] sad-test-asserts-documented-findings-file-exists: The test asserts the documented findings file exists and names the chosen fix or remaining blocker; if a config/code fix lands, assert that artifact too. It does not start Claude.

**Implementation Details:**

- Root cause: Docs search uses Backstage Search (`TechDocsSearch` → Lunr), fed by `DefaultTechDocsCollatorFactory` from published `search_index.json`. Default collator every **10m**; first run often before Docs publish → empty techdocs index → `MissingIndexError` / “No results found”. After publish + next collator, `role` hits work.
- Fix: `app-config.architecture.yaml` → `search.collators.techdocs.schedule.frequency: { seconds: 30 }`. Demo: open Docs once, wait ~30s, search.
- Findings: `catalog-entities/docs/cart-service/TECHDOCS-SEARCH.md`.
- Test: `ArchitectureM3f` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3f -v
```
Steps: Docs → search `role` after ~30s post-publish (collator schedule); see `TECHDOCS-SEARCH.md`.

## M3g: TechDocs “newer version” refresh banner (Status: ✅ DONE)

After opening Docs, a green banner offers **REFRESH** (“A newer version of this documentation is now available”) even when the director cannot see a content difference after refreshing. Confusing for demos and POs.

**Acceptance Criteria:**

- [x] happy-director-notes-explain-why-banner-appears: Director notes explain why the banner appears with local TechDocs (e.g. rebuild/etag/timestamp on each generate) and what **REFRESH** actually reloads.
- [x] happy-either-spurious-banner-suppressed-mitigated-workshop: Either the spurious banner is suppressed/mitigated for the workshop local builder, **or** the notes document an accepted limitation with a one-line demo script (“ignore / click once”).
- [x] sad-test-asserts-those-notes-exist-mention: The test asserts those notes exist and mention the refresh banner. It does not start Claude.

**Implementation Details:**

- Accepted limitation (documented, not suppressed): `DirectoryPreparer` for `dir:` always returns `etag: ""`, so local builder rebuilds on sync and returns `updated` → green banner even when markdown is unchanged. **REFRESH** reloads published HTML.
- Demo script: “Local `dir:` TechDocs always rebuilds; click REFRESH once or ignore.”
- Findings: `catalog-entities/docs/cart-service/TECHDOCS-REFRESH.md` (also linked from `OVERVIEW-LINKS.md`).
- Test: `ArchitectureM3g` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
python3 -m unittest tests.v20_architecture_test.ArchitectureM3g -v
```
Steps: open Docs once; treat green REFRESH banner per `TECHDOCS-REFRESH.md` (click once or ignore).

## M4: Capture Mermaid from the running catalog (Status: IMPLEMENTED)

The Mermaid (or equivalent diagram source) that reflects the POC catalog becomes the seed for the markdown proto-catalog and journey material.

**Known finding (prep):** Catalog Graph **EXPORT MERMAID** was not empty — Markdown preview collapsed to three nodes (`api` / `component` / `resource`) because node ids used colons (`component:default:…`). Mermaid truncates ids at `:`. Details and the id-encoding fix live in `docs/architecture/poc/MERMAID-EXPORT-FINDINGS.md`. M4 still needs committed dataflow vs dependency extracts under `docs/architecture/poc/` (and possibly relation-class filtering so diagrams are not mixed).

**Acceptance Criteria:**

- [x] happy-least-one-dataflow-one-dependency-mermaid: At least one **dataflow** and one **dependency** Mermaid source (or clearly labeled extracts) derived from the POC catalog are committed under a pinned path (e.g. `docs/architecture/poc/` or workshop material).
- [x] happy-extraction-method-documented-automated-browser-script: Extraction method is documented: automated (browser/script / POC-custom export) **or** human-in-the-loop paste after M2 is running — either is acceptable; the README next to the extracts states which was used and when.
- [x] happy-files-distinguish-dataflow-vs-dependency-naming: Files distinguish dataflow vs dependency (naming or frontmatter); they are not a single mixed diagram.
- [x] sad-test-asserts-extracts-exist-contain-mermaid: The test asserts both extracts exist, contain a `mermaid` fence or `.mmd` body, and that labels/paths encode the DFD vs dependency split. It does not require a live Backstage in CI unless Implementation Details add an optional gated job.

**Implementation Details:**

- Paths: `docs/architecture/poc/catalog-dataflow.mmd`, `catalog-dependency.mmd`, README documents HITL Catalog Graph export + relation-class split.
- Tests: `ArchitectureM4` in `tests/v20_architecture_test.py`.

**How to test:**

```sh
ls docs/architecture/poc/catalog-dataflow.mmd docs/architecture/poc/catalog-dependency.mmd
python3 -m unittest tests.v20_architecture_test.ArchitectureM4 -v
```

## M5a: Core system model as markdown (Status: IMPLEMENTED)

Pull the official Backstage model into the repo for slides and priming (M5a–M5c). Journey focus is the **core** kinds; the full ecosystem diagram (M5c) is kept for completeness.

**Acceptance Criteria:**

- [x] happy-markdown-note-path-pinned-summarizes-backstage: A markdown note (path pinned) summarizes the Backstage software catalog **system model** for workshop use, limited to **Component**, **Resource**, and **API**, with a link to the official docs.
- [x] happy-note-states-explicitly-dependency-relations-native: The note states explicitly that dependency relations are native to the model and that **dataflow / lineage is out of band** (handled in Mermaid DFDs in this track).
- [x] sad-test-asserts-three-kind-names-official: The test asserts the three kind names and the official docs URL appear in that file. It does not start Claude.

**Implementation Details:**

- `docs/architecture/poc/SYSTEM-MODEL.md`
- Test: `ArchitectureM5a`.

**How to test:**

```sh
rg -n 'Component|Resource|API|backstage.io/docs' docs/architecture/poc/SYSTEM-MODEL.md
python3 -m unittest tests.v20_architecture_test.ArchitectureM5a -v
```

## M5b: Core entities diagram + provenance (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] happy-official-core-entities-diagram-saved-presentation: The official core entities diagram is saved under `presentation/assets/` (exact filename pinned), sourced from the Backstage docs asset (core draw.io export / published SVG or PNG).
- [x] happy-sibling-origin-md-exists-file-contains: A sibling `*.origin.md` exists for that file and contains at least the canonical source URL.
- [x] sad-test-asserts-image-origin-md-pair: The test asserts image + `origin.md` pair and that `origin.md` contains an `http` URL. It does not start Claude.

**Implementation Details:**

- `presentation/assets/images/software-model-core-entities.drawio.svg` + `.origin.md` (from backstage/backstage docs assets).
- Test: `ArchitectureM5b`.

**How to test:**

```sh
ls presentation/assets/images/software-model-core-entities.drawio.svg*
python3 -m unittest tests.v20_architecture_test.ArchitectureM5b -v
```

## M5c: Full ecosystem diagram + provenance (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] happy-official-full-software-model-entities-diagram: The official full software-model entities diagram is saved under `presentation/assets/` with its `*.origin.md` sibling (same provenance contract as M5b).
- [x] happy-deck-journey-copy-reference-full-model: Deck/journey copy may reference it as “full model”; core-track exercises do not require advanced kinds.
- [x] sad-test-asserts-pair-exists-origin-md: The test asserts the pair exists and `origin.md` has the source URL. It does not start Claude.

**Implementation Details:**

- `presentation/assets/images/software-model-entities.drawio.svg` + `.origin.md`.
- Test: `ArchitectureM5c`.

**How to test:**

```sh
ls presentation/assets/images/software-model-entities.drawio.svg*
python3 -m unittest tests.v20_architecture_test.ArchitectureM5c -v
```

## M6a: ARCHITECTURE.md material and modify prompts (Status: IMPLEMENTED)

First architecture lessons stay in the current harness: a landscape participants can read as markdown + Mermaid, then edit via prompts. Scale pain is intentional pedagogy.

**Acceptance Criteria:**

- [x] happy-journey-material-new-lesson-id-pinned: Journey material (new lesson id(s) pinned, e.g. under `workshop/material/architecture-1/`) includes an `ARCHITECTURE.md` (or equivalent) that encodes the POC-derived landscape: services/components as Mermaid, with **dataflow** as the primary view for acceptance.
- [x] edge-workshop-journey-md-gains-least-one: `workshop/JOURNEY.md` gains at least one lesson section with prepare instructions, a `*PROMPT TO TEST*` that asks the agent to **modify** the architecture markdown (e.g. add a component/store edge), and `*EXPECTED OBSERVATIONS*` focused on **what connects to what and how** (macroscopic design), not application source code.
- [x] happy-second-prompt-lesson-immediate-follow-lesson: A **second** prompt (same lesson or immediate follow-up lesson — pinned) asks for a further architecture change so participants see iterative AaC edits.
- [x] happy-slide-director-notes-include-install-instructions: Slide/director notes include install instructions for the **official VS Code Mermaid** extension (Marketplace id pinned in Implementation Details) for previewing diagrams in markdown.
- [x] sad-test-asserts-lesson-id-registration-journey: The test asserts lesson id registration / JOURNEY headings, presence of `ARCHITECTURE.md` in material, two prompts (or one lesson + follow-up) mentioning architecture/Mermaid, and the VS Code extension id string somewhere in presentation or journey notes. It does not start Claude.

**Implementation Details:**

- Lessons `architecture-1` / `architecture-2`; material under `workshop/material/architecture-1/` (`ARCHITECTURE.md`, `MERMAID-PREVIEW.md`); extension id `bierner.markdown-mermaid`.
- `just` deltas `_delta-architecture-1` / `_delta-architecture-2`.
- Test: `ArchitectureM6a`.

**How to test:**

```sh
ls workshop/material/architecture-1/ARCHITECTURE.md
rg -n 'architecture-[12]|bierner.markdown-mermaid' workshop/JOURNEY.md presentation -g '*.md' | head
python3 -m unittest tests.v20_architecture_test.ArchitectureM6a -v
```

## M6b: Mermaid skill from MERMAID-motivation.md (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] edge-claude-skill-claude-skills-path-pinned: A Claude skill under `.claude/skills/` (path pinned) encodes the rules from `MERMAID-motivation.md`: DFD **or** dependency graph (never both); subgraphs only when every boundary-crossing edge shares one direction (e.g. medallion layers); grouping via `<br/>` label lines not Kafka-style subgraphs; no fill/color theme strokes — only `stroke-width` / `stroke-dasharray` via `classDef`; two shapes (service vs persistent store); agreed defaults for LR DFD / TB dependency, edge dash semantics, and soft node-count cap with split-into-slices guidance.
- [x] happy-skill-description-triggers-mermaid-dfd-architecture: Skill description triggers on Mermaid / DFD / architecture-diagram language.
- [x] sad-test-asserts-skill-file-presence-key: The test asserts skill file presence and key rule phrases (no mixed diagrams, subgraph direction test, no color, two shapes). It does not start Claude.

**Implementation Details:**

- `.claude/skills/mermaid-architecture/SKILL.md`
- Test: `ArchitectureM6b`.

**How to test:**

```sh
head -n 20 .claude/skills/mermaid-architecture/SKILL.md
python3 -m unittest tests.v20_architecture_test.ArchitectureM6b -v
```

## M7a: Catalog navigation exercises (Status: IMPLEMENTED)

Same landscape as Backstage catalog YAML in the running POC — navigable UI (this milestone), then prompt edits (M7b), then read-only MCP (M7c). Builds on M3’s per-entity docs so navigation can land on Docs / Overview actions, not only relations.

**Acceptance Criteria:**

- [x] happy-journey-director-material-compares-mermaid-architecture: Journey (or director) material compares the Mermaid `ARCHITECTURE.md` view with the **same** landscape as Backstage catalog entities in the vendored POC (side-by-side notes or linked paths).
- [x] happy-least-one-lesson-explore-commands-steckbrief: At least one lesson (or `*EXPLORE COMMANDS*` / Steckbrief) walks **start locally → open UI → navigate** to a named component/API/resource from the POC (prefer `cart-service` while M3 is the fixture).
- [x] sad-test-asserts-journey-material-references-markdown: The test asserts JOURNEY/material references both the markdown architecture path and the POC catalog path, and that explore/start commands match M2’s recipe names. It does not start Claude.

**Implementation Details:**

- Lesson `architecture-3`; `workshop/material/architecture-3/CATALOG-NAV.md`.
- Test: `ArchitectureM7a`.

**How to test:**

```sh
ls workshop/material/architecture-3/CATALOG-NAV.md
python3 -m unittest tests.v20_architecture_test.ArchitectureM7a -v
```
Steps: follow CATALOG-NAV — start Backstage, open UI, navigate to `cart-service`.

## M7b: Prompt-driven catalog edits (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] happy-journey-lesson-prompts-agent-apply-architecture: A journey lesson prompts the agent to apply an architecture change **in the Backstage catalog YAML** (system model files) analogous to an M6a Mermaid edit (same intent: add/adjust a relation or entity).
- [x] happy-expected-observations-require-catalog-files-reflect: `*EXPECTED OBSERVATIONS*` require the catalog files to reflect the change (entity kind among Component/Resource/API and/or a `dependsOn` / `providesApis`-style relation — pinned to what the POC uses).
- [x] sad-test-asserts-lesson-prompt-mentions-catalog: The test asserts the lesson prompt mentions catalog/YAML/Backstage and expected observations mention entity or relation files under the POC path. It does not start Claude.

**Implementation Details:**

- Lesson `architecture-4`; relation vocabulary includes `consumesFrom` / `dependsOn` / `producesTo` as used by the POC.
- Test: `ArchitectureM7b`.

**How to test:**

```sh
rg -n 'architecture-4|consumesFrom|dependsOn' workshop/JOURNEY.md workshop/material/architecture-4 -g '*.md' | head
python3 -m unittest tests.v20_architecture_test.ArchitectureM7b -v
```

## M7c: Backstage MCP read-only from Nix shell (Status: IMPLEMENTED)

**Acceptance Criteria:**

- [x] edge-documented-mcp-json-claude-mcp-config: Documented `mcp.json` (or Claude MCP config path pinned) points at the Backstage MCP server for the **locally started** instance from M2, configured for **read-only** / shared architecture knowledge access.
- [x] happy-director-notes-explain-start-backstage-nix: Director notes explain: start Backstage in `nix develop` (or the M2 recipe), ensure MCP config is loaded, then ask Claude a read-only catalog question.
- [x] sad-test-asserts-mcp-config-file-exists: The test asserts the MCP config file exists, names the local Backstage endpoint or MCP package, and that docs say read-only. It does not require a live MCP handshake in CI unless optionally gated. It does not start Claude.

**Implementation Details:**

- `docs/architecture/poc/mcp.json` + `MCP.md`; lesson `architecture-5`.
- Test: `ArchitectureM7c`.

**How to test:**

```sh
ls docs/architecture/poc/mcp.json docs/architecture/poc/MCP.md
python3 -m unittest tests.v20_architecture_test.ArchitectureM7c -v
```
Steps: start Backstage, load MCP config, ask a read-only catalog question.

## M8: Harden vendored Backstage POC dependencies (Status: IMPLEMENTED)

The workshop Backstage tree under `third_party/backstage-poc/` (pinned in `VENDOR.md`) and its Yarn lockfile contribute to the same “clean setup” goal as presentation npm audit, but they are a **different** surface: Yarn workspaces, `@backstage/*` packages, and workshop overlays (`app-config.architecture.yaml`, TechDocs, DemoEntityAboutCard, Mermaid export patches). Do **not** fold this into v17.M6 (`presentation/` only).

**Approach (locked before code).** Prefer the least invasive path that reduces actionable high/critical findings directors hit on install/start: refresh from a newer upstream `backstage-poc` SHA when that alone helps; otherwise bump within the existing major Backstage line / Yarn resolutions / targeted lockfile refresh. Record the new pin in `VENDOR.md`.

**Probe before irreversible work.** On `/implement`, first inventory (`yarn npm audit` or the pinned equivalent in `backstage-app/`, plus whether upstream already moved). Try the minimal path dry. If clearing high/critical needs a **drastic** change — Backstage major upgrade, rewriting workshop patches/plugins, dropping Node 22, or replacing the vendored POC with a different app — **stop**. Write the inventory, what the minimal path already achieved, and the proposed drastic option(s) with effort/risk under **Implementation Details**, leave status `IMPLEMENTING` (or keep open ACs unchecked), and wait for an explicit go-ahead before applying that path.

**Acceptance Criteria:**

- [x] happy-probe-notes-exist-implementation-details-audit: Probe notes exist in **Implementation Details**: audit/tool command used, starting high/critical picture (or “tool unavailable / baseline N/A” with reason), packages or upstream SHA tried, and either “minimal path sufficient” or “drastic path needed — waiting / approved” with the chosen option named.
- [x] happy-approved-path-vendor-md-records-current: After the approved path, `VENDOR.md` records the current upstream URL and commit SHA; the vendored tree matches that pin (refresh steps stay accurate).
- [x] happy-high-critical-findings-pinned-audit-command: High/critical findings on the pinned audit command are **zero**, **or** each remaining high/critical is listed in Implementation Details with accept-risk reason and upstream tracking note. Moderate findings may remain if documented in one line.
- [x] sad-change-stays-minimally-invasive-unless-drastic: The change stays minimally invasive unless a drastic path was explicitly approved: workshop overlays that M2–M7 rely on (architecture app-config, TechDocs local generator, Overview deep links, Mermaid id-encoding fix) still work without a rewrite.
- [x] sad-architecture-backstage-install-succeeds-smoke-check: `just architecture-backstage-install` succeeds; a smoke check pinned in Implementation Details (at least `node --version` in range **or** a short `yarn workspace` script that exits 0 without a full UI boot in CI) still passes. Full live Backstage boot remains optional / director-manual unless Implementation Details opt in.
- [x] sad-unit-fixture-test-asserts-vendor-md: A unit or fixture test asserts `VENDOR.md` has a commit SHA and that `backstage-app/package.json` / lockfile exist; if an audit gate script is added, the test covers fail-closed on excess high/critical (or allowlist). It does not start Claude or require Docker.

**Implementation Details:**

- Probe: `yarn npm audit --recursive --severity high` in `backstage-app/`. Upstream `HEAD` == pinned `f105112…` (re-vendor alone does nothing). Start ~24 unique high/critical packages (including criticals: `vm2`, `websocket-driver`, `handlebars`, `shell-quote`, `tar`, …).
- Minimal path: Yarn `resolutions` in `backstage-app/package.json` (keep existing `@types/react*` pins). Cleared **all criticals**. Broad resolution dumps under host Node 26 broke native builds; install/audit under **Node 22** (`nix develop`). After rebase onto later `main`, three new advisory highs (`compression`, `proxy-addr`, `source-map-js`) were pinned to patched patch versions rather than allowlisted.
- Remaining **18 highs** accept-risk (local workshop catalog, not a public SaaS): listed in `third_party/backstage-poc/yarn-audit-allowlist.txt`. Upstream tracking: wait for `HivemindTechnologies/backstage-poc` / Backstage line to move; no Backstage major upgrade in this milestone.
- Gate: `scripts/backstage-yarn-audit` + `just backstage-yarn-audit`. Smoke: `yarn workspace backend exec node -e '…'` under Node 22. Test: `tests/v20_backstage_audit_test.py`.

**How to test:**

```sh
nix develop --command bash -lc 'just architecture-backstage-install && just backstage-yarn-audit'
python3 -m unittest tests.v20_backstage_audit_test -v
```

## Non-goals

- Waiting on v19 or odd-spec ownership conflicts; no merge gate on Johannes’s in-progress v19.
- Requiring full OpenTelemetry / runtime lineage 3-way diff automation in this version (narrative only).
- Teaching the full Backstage entity taxonomy (systems, domains, groups, users, …) as exercise scope — core exercise kinds remain Component, Resource, API (M3e spreads docs to those; Group/System only if needed for links).
- Replacing the Scala todo-list journey; this track **adds** architecture lessons (selection/multi-journey plumbing may remain an open decision in `TODO.md`).
- Docker-based Backstage as the supported path (M2 explicitly avoids it).
- Mixing dataflow and dependency edges in one Mermaid diagram.
- Committing secrets or write-enabled MCP access to a remote production catalog.
- Building a full production TechDocs CI/CD pipeline (cloud mkdocs publish); local/dir-based TechDocs for the vendored POC is enough for M3.
- Clearing `presentation/` npm audit findings (that is **v17.M6**, not this milestone).

