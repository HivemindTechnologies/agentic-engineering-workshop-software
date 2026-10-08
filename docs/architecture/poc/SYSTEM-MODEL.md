# Backstage system model — core kinds (workshop)

Official docs: https://backstage.io/docs/features/software-catalog/system-model

## Core kinds (this track)

| Kind | Role |
|------|------|
| **Component** | A piece of software (service, website, pipeline job, …). |
| **API** | Boundary between components (OpenAPI, …); how others discover contracts. |
| **Resource** | Infrastructure a component needs at runtime (DB, topic, bucket, table). |

Dependency-style relations (`dependsOn`, `providesApis` / `consumesApis`, and POC extensions such as `producesTo` / `consumesFrom`) are **native or catalog-native** ways to express “what needs what.”

**Dataflow / lineage is out of band** for the stock System Model: Backstage does not ship a first-class “data lineage” kind. In this workshop track we capture lineage as **Mermaid DFDs** (see `docs/architecture/poc/catalog-dataflow.mmd`), separate from dependency graphs.

Diagrams: `presentation/assets/images/software-model-core-entities.drawio.svg` (core) and `software-model-entities.drawio.svg` (full ecosystem — reference only; exercises stay on Component / API / Resource).
