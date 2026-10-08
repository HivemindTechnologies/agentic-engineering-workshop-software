---
name: mermaid-architecture
description: >
  Author or revise Mermaid architecture diagrams as either a dataflow (DFD)
  or a dependency graph — never both. Use when the user mentions Mermaid,
  DFD, dataflow, dependency graph, architecture diagram, or catalog landscape
  slices. Enforces stroke-only styling, two shapes, and subgraph discipline
  from MERMAID-motivation.md.
---

# Mermaid architecture diagrams

Encode architecture as Mermaid **flowchart** diagrams. Follow these rules strictly.

## Never mix diagram kinds

Each diagram is **either** a **DFD** (dataflow / lineage through stores) **or** a **dependency graph**. Never both. If the request mixes them, split into two files or two fences and label each (`%% kind: dataflow` / `%% kind: dependency`).

## Subgraphs — direction test only

Do **not** use subgraphs for simple grouping or tech nesting (Kafka topics, “all tables”, a team’s services). That creates routing noise.

A subgraph is allowed **only** when every edge crossing its boundary goes in the **same direction** (e.g. medallion bronze → silver → gold). If any edge would cross both ways, skip the subgraph.

## Grouping in labels

Put grouping / tech in the node label with an extra line using `<br/>` (not `</br>`), e.g. `orders<br/>«kafka topic»`.

## No color

Do not set `fill`, `color`, or themed `stroke` colors. Only `stroke-width` and `stroke-dasharray` via `classDef` (theme-portable).

Defaults:

- Thick border (`stroke-width:3px`) — slice in focus
- Dashed border (`stroke-dasharray: 5 5`) — external / not-owned
- Normal — everything else

## Two shapes

- Services / modules: rectangle `[name]`
- Persistent stores (topic, bucket, table, DB) or third-party libs in dependency graphs: rounded `(name)` or `[(name)]`

## Direction and edges

- **DFD:** `flowchart LR`. Solid arrow = read/write via a store. Dashed `-.->` = rare direct synchronous call. Edge labels only when payload is not obvious.
- **Dependency:** `flowchart TB`, foundations toward the bottom; arrows mean “depends on”. Dashed edges for test/provided scope when needed.

## Size

Soft cap ~8–10 nodes. Beyond that, **split into slices** rather than compress.

## Anti-pattern

Do not put Kafka topics in a Kafka subgraph while services outside talk to those topics — use label lines instead.

## Repo anchors

- Motivation / settled defaults: `MERMAID-motivation.md`
- POC extracts: `docs/architecture/poc/catalog-dataflow.mmd`, `catalog-dependency.mmd`
