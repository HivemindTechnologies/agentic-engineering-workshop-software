# Backstage architecture coordinates demo

A minimal Backstage app demonstrating **multi-dimensional catalog links**: pick an environment and tenant, and entity links with `{env}` / `{tenantId}` placeholders resolve at render time.

## Contents

- `backstage-app/` — Backstage frontend + backend (Yarn workspaces)
- `catalog-entities/` — Demo ecommerce catalog (~25 entities)
- `docker-compose.yml` — Local stack on http://localhost:7007
- `docs/` — POC scope and verification checks

## Quick start

```bash
cd backstage-app
yarn install
yarn dev
```

Or with Docker:

```bash
docker compose up -d --build
```

Open http://localhost:7007 (Docker) or http://localhost:3000 (local dev).

## Tenant list

Demo tenants are static in `backstage-app/packages/app/src/generated/tenants-by-env.json`. Edit that file to add tenants per environment.

## Spec

See [docs/stripdown-spec.md](docs/stripdown-spec.md) for scope, catalog shape, and verification checks.
