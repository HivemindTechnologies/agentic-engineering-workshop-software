# Backstage POC spec

## Goal

Self-contained, **client-agnostic** Backstage demo: a small **ecommerce** catalog plus **architecture coordinates** (environment + tenant). Entity links with `{env}` / `{tenantId}` placeholders resolve at render time. Suitable for a public repo and blog post.

No third-party client names, hostnames, or domain vocabulary belong in this tree. Demo URLs use `example.com` / `demo.example.com` only.

## Contents

| Path | Role |
|------|------|
| `backstage-app/` | Backstage frontend + backend |
| `catalog-entities/` | Minimal ecommerce catalog (~25 entities) |
| `docker-compose.yml` | Local stack on http://localhost:7007 |
| `deploy/` | Generic Argo CD / Helm placeholders |
| `docs/stripdown-spec.md` | This file |

**Not in scope for this repo:** git submodules, client-specific docs or tooling, or generator scripts tied to a production platform.

## Catalog shape

| Kind | Examples |
|------|----------|
| **Group** | `platform-team` |
| **System** | `ecommerce-platform`, `data-lake` |
| **Components** | storefront, catalog/cart/order/payment/inventory services, bronze landers, silver pipelines |
| **APIs** | storefront→catalog, cart→inventory, order→payment |
| **Resources** | Kafka topics, Iceberg tables, inventory DB |

Coordinates:

- Env picker: `prod`, `staging`
- Tenant list: static `backstage-app/packages/app/src/generated/tenants-by-env.json`
- Annotations / links use `demo.example.com/...` and `{env}` / `{tenantId}` templates

## Verification

Run from the repo root. Expect **no matches**:

```bash
# Legacy site-context names (must not reappear)
rg '\bsiteId\b|\bsiteIds\b|SiteSelector|sites-by-env|sitesByEnv' backstage-app catalog-entities
rg '\{siteId\}' .
```

Also confirm:

- [ ] `catalog-entities/catalog.yaml` targets only the ecommerce demo entities
- [ ] No third-party client names, product codenames, or real client hostnames in tracked files
- [ ] Templated links resolve when env/tenant change in the UI
- [ ] Tests use `example.com` / `demo.example.com` only
- [ ] README describes architecture coordinates / multi-tenant links generically
