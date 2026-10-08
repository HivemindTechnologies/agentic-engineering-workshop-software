# Mermaid extracts from the POC catalog (v20.M4)

**Method:** Human-in-the-loop paste from Backstage Catalog Graph **EXPORT MERMAID** (after the colon→underscore id fix in `mermaidExport.ts`), then **split by relation class** into two diagrams. Source session: working tree on `architecture` with vendored POC under `third_party/backstage-poc/`. Raw mixed clipboard also lived briefly in repo-root `ALL.md` (scratch; not the canonical pair).

**Split rule:**

| File | Relation classes kept | Kind |
|------|----------------------|------|
| `catalog-dataflow.mmd` | `producesTo`, `consumedBy` | Dataflow / lineage through stores |
| `catalog-dependency.mmd` | `dependencyOf`, `providesApi`, `apiConsumedBy` | Runtime/API dependency |

Do not merge these into one diagram (see `MERMAID-motivation.md` / mermaid skill).

**Re-export:** `just architecture-backstage-start` → Catalog → Graph → filter Component/API/Resource → EXPORT MERMAID → re-split if the catalog changes.
