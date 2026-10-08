# Mermaid export findings (v20.M4 prep)

Context: Catalog Graph → **EXPORT MERMAID** with kinds API / Component / Resource and max depth ∞. The clipboard/`ALL.md` dump looked “empty” in Markdown preview (only three boxes: api, component, resource) even though the source listed every entity.

## Root cause (syntax, not empty export)

Export **did** include all nodes and edges. Node ids were shaped like:

```text
component:default:cart-service
api:default:cart-service-to-inventory-service
```

Mermaid flowchart parsers treat **`:` specially** in node ids. The id is effectively truncated at the first colon, so every Component collapses to a single node `component`, every API to `api`, every Resource to `resource`. That matches the three-box preview.

The exporter comment previously claimed “colons are fine; only `/` must go” (`kind:namespace/name` → `kind:namespace:name`). That assumption is **wrong** for current Mermaid flowchart LR rendering (VS Code preview and typical Mermaid live editors).

## Fix applied in the POC (unblocks re-export)

In `backstage-app/packages/app/src/components/catalogGraph/mermaidExport.ts`, `toMermaidNodeId` now replaces both `/` and `:` with `_`:

```text
component:default/cart-service → component_default_cart-service
```

Unit tests in `mermaidExport.test.ts` were updated. After restarting the Backstage app (`just architecture-backstage-stop` / `start` under `nix develop`), **EXPORT MERMAID** again and paste into a markdown fence — preview should show the full graph.

## Still open for M4 (deeper work)

- Commit **canonical** extracts under `docs/architecture/poc/` (dataflow vs dependency as separate diagrams), not only a root `ALL.md` scratch file.
- Decide whether exported Catalog Graph edges are dependency-shaped or need a separate DFD export path (medallion producesTo/consumesFrom are dataflow-ish; dependsOn is dependency-ish — today’s export mixes relation types from the filter).
- Optional: filter export by relation class so M4 AC “not a single mixed diagram” is mechanical.
- `ALL.md` at repo root was a manual paste; regenerate after the id fix or delete once `docs/architecture/poc/` exists.

## Not broken by the port

This was not a missing export button or empty graph filter from vendoring into `todo-list-cli`. The graph UI showed the full landscape; the Mermaid **id encoding** failed in preview.
