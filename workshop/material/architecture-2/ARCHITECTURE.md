# Architecture as code — POC landscape (dataflow)

Primary view for this lesson: **dataflow** through the medallion + product path.
Dependency / API wiring lives in `docs/architecture/poc/catalog-dependency.mmd` (do not mix into this fence).

Same landscape as Backstage catalog YAML under `third_party/backstage-poc/catalog-entities/`.

```mermaid
flowchart LR
  classDef focus stroke-width:3px
  classDef store stroke-dasharray: 5 5

  erpLander[erp-bronze-lander]
  pimLander[pim-bronze-lander]
  unifier[silver-unifier]
  enricher[silver-enricher]
  catalogApi[catalog-api]
  cart[cart-service]
  order[order-service]
  storefront[storefront-web]

  erpTopic[(erp-products-bronze-topic<br/>«kafka»)]
  erpTable[(erp-products-bronze-iceberg-table<br/>«iceberg»)]
  pimTopic[(pim-products-bronze-topic<br/>«kafka»)]
  pimTable[(pim-products-bronze-iceberg-table<br/>«iceberg»)]
  silverTopic[(unified-products-silver-topic<br/>«kafka»)]
  silverTable[(unified-products-silver-iceberg-table<br/>«iceberg»)]
  goldTopic[(products-gold-topic<br/>«kafka»)]
  goldTable[(products-gold-iceberg-table<br/>«iceberg»)]

  erpLander --> erpTopic
  erpLander --> erpTable
  pimLander --> pimTopic
  pimLander --> pimTable
  erpTopic --> unifier
  erpTable --> unifier
  pimTopic --> unifier
  pimTable --> unifier
  unifier --> silverTopic
  unifier --> silverTable
  silverTopic --> enricher
  silverTable --> enricher
  enricher --> goldTopic
  enricher --> goldTable
  goldTable --> catalogApi
  goldTopic --> catalogApi
  goldTopic --> cart
  goldTopic --> order
  goldTopic --> storefront

  class erpTopic,erpTable,pimTopic,pimTable,silverTopic,silverTable,goldTopic,goldTable store
  class enricher,catalogApi focus
```

## Preview in VS Code / Cursor

Install the official Mermaid extension: Marketplace id **`bierner.markdown-mermaid`** (Markdown Preview Mermaid Support). Open this file and use Markdown preview to render the fence.
