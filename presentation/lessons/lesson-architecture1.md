# 🏝️ Architecture 1

**ELFRIDE external fraud API (catalog only).**

<!-- journey: architecture-1 -->
<!-- backing-lesson: architecture-1 -->
<!-- steckbrief:generated -->

<!-- hand:begin -->
<!-- Optional hand edits between these markers survive `presentation-bridge`
     unless you pass `--overwrite`. Keep slide separators (`----` / `---`)
     consistent with lessons/_template.md. -->
<!-- hand:end -->

----

## Architecture 1

<div class="two-column">
<div class="column">

*PREPARE*

```sh
just prepare architecture-1
just claude
```

</div>
<div class="column">

*WORKTREE*

```plaintext
.
├── .claude/
│   └── skills/
│       └── backstage-architecture/
│           └── SKILL.md
├── third_party/
│   └── backstage-poc/
│       └── catalog-entities/
│           ├── catalog.yaml
│           ├── Component:cart-service.yaml
│           ├── API:….yaml
│           ├── Resource:….yaml
│           └── …
└── README.md
```

</div>
</div>

----

<!-- .slide: class="steckbrief-prompt-obs" -->

## Architecture 1

*PROMPT TO TEST*

```plaintext
/backstage-architecture Add ELFRIDE (External Live Fraud Identification)
as API and let cart-service consumes it, just update the catalog.
```

*EXPECTED OBSERVATIONS*

- `third_party/backstage-poc/catalog-entities/API:elfride.yaml` exists (ELFRIDE / elfride).
- `Component:cart-service.yaml` consumes `api:default/elfride`.
- `catalog.yaml` lists `./API:elfride.yaml`.

----

<!-- showcase:from workshop/results/architecture-1/EXPLANATION.md -->

## Results: Catalog changes

From stamp `2026-10-08-07-59-22`. Two existing files gained one line each —
inventory + the consume edge.

**`catalog.yaml`** — list the new API entity:

```diff
     - ./API:storefront-TO-catalog-api.yaml
     - ./API:cart-service-TO-inventory-service.yaml
+    - ./API:elfride.yaml
     - ./API:order-service-TO-payment-gateway.yaml
```

**`Component:cart-service.yaml`** — cart consumes ELFRIDE:

```diff
   consumesApis:
     - api:default/cart-service-TO-inventory-service
+    - api:default/elfride
```

<p class="reproduce"><code>diff -u third_party/backstage-poc/catalog-entities/catalog.yaml workshop/results/architecture-1/2026-10-08-07-59-22/third_party/backstage-poc/catalog-entities/catalog.yaml</code></p>

----

## Results: New file `API:elfride.yaml`

Created under `third_party/backstage-poc/catalog-entities/` (filename matches
`kind` + `metadata.name` per the backstage-architecture skill).

```yaml
apiVersion: backstage.io/v1alpha1
kind: API
metadata:
  name: elfride
  description: External Live Fraud Identification — third-party fraud screening API
  annotations:
    backstage.io/edit-url: https://github.com/HivemindTechnologies/backstage-poc/edit/main/catalog-entities/docs/elfride/docs/index.md
    demo.example.com/view-source: https://github.com/HivemindTechnologies/backstage-poc/tree/main/catalog-entities/docs/elfride
    backstage.io/techdocs-ref: dir:./docs/elfride
  links:
    - url: https://github.com/HivemindTechnologies/backstage-poc/tree/main/catalog-entities/docs/elfride
      title: Source (GitHub stand-in)
      icon: github
spec:
  type: openapi
  lifecycle: production
  owner: platform-team
  system: ecommerce-platform
  definition: |
    openapi: 3.0.0
    info:
      title: ELFRIDE (External Live Fraud Identification) API
      version: 1.0.0
    paths:
      /fraud-checks:
        post:
          summary: Score a cart/checkout for fraud risk
```

<p class="reproduce"><code>python3 scripts/architecture-check check workshop/results/architecture-1/2026-10-08-07-59-22/third_party/backstage-poc/catalog-entities</code></p>
