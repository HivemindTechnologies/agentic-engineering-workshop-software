---
name: backstage-architecture
description: >
  Describe and edit the Backstage software catalog as code: minimal system
  model (Component, API, Resource), filename and catalog.yaml conventions, and
  just architecture-check gates. Use when the user mentions Backstage, software
  catalog, system model, catalog.yaml, catalog-entities, architecture-check,
  or macro architecture as YAML.
---

# Backstage architecture (catalog as code)

Edit the software catalog under `third_party/backstage-poc/catalog-entities/`
(or a lesson fixture `catalog-entities/`) as YAML. Treat that tree as the
**desired state**. Run `just architecture-check` after edits.

## Minimal system model

Core kinds for this workshop (see also `docs/architecture/poc/SYSTEM-MODEL.md`
and https://backstage.io/docs/features/software-catalog/system-model):

| Kind | Role |
|------|------|
| **Component** | A piece of software (service, site, job) |
| **API** | Contract between components (OpenAPI and friends) |
| **Resource** | Infrastructure a component needs (DB, topic, bucket, table) |

**Dependencies** (`dependsOn`, `providesApis` / `consumesApis`, and POC
fields `producesTo` / `consumesFrom`) are native to the catalog.
**Dataflow / lineage** is out of band — keep it in Mermaid DFDs, not mixed
into dependency edges.

Group / User / System / Domain exist in Backstage; exercises stay on the
three core kinds unless owner/system links require Group/System entities.

## Filename contract

One entity per file. Basename must be:

```text
{Kind}:{metadata.name}.yaml
```

Examples: `Component:cart-service.yaml`, `API:cart-service-TO-inventory-service.yaml`.
`kind:` and `metadata.name` inside the file must match the basename.

## `catalog.yaml` inventory

`catalog.yaml` is a Location whose `spec.targets` lists every entity file
(usually `./Kind:name.yaml`). Rules:

1. Every target path must exist.
2. Every top-level entity `*.yaml` (except `catalog.yaml` itself) must be listed — no orphans.
3. The named inventory `(kind, namespace, name)` is unique (default namespace `default`).

## Gates

```sh
just architecture-check                 # uniqueness + filename + relations
just architecture-write-last            # snapshot desired -> last state
just architecture-diff                  # report desired vs last
just architecture-diff-fail             # exit 1 on drift
```

Last state defaults to `docs/architecture/poc/last-state/`. Diffing desired
vs last paves Terraform-like conflict handling; runtime “observed” is out of
scope here.

Broken relation detection covers `consumesApis`, `providesApis`, `dependsOn`,
`consumesFrom`, `producesTo`, plus `spec.owner` → Group and `spec.system` → System.
