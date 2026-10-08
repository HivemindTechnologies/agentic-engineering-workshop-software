# Vendor provenance — backstage-poc

Upstream: https://github.com/HivemindTechnologies/backstage-poc  
Pinned commit: `f105112ba9427637a45814168543c6e46df43ec6`  
Obtained: shallow clone + rsync copy into this directory (no `.git`, no `node_modules` / `dist`).

Dependency hardening (v20.M8): `backstage-app/package.json` `resolutions` pin patched transitive versions (clears yarn audit **criticals**). Remaining **high** findings are allowlisted in `yarn-audit-allowlist.txt`; check with `just backstage-yarn-audit` after `just architecture-backstage-install`. Upstream HEAD matched this pin at implement time — a re-vendor alone did not reduce the audit surface.

See also the upstream `README.md` in this folder for POC behaviour.

## Refresh

```bash
# from repo root
tmp=$(mktemp -d)
git clone --depth 1 https://github.com/HivemindTechnologies/backstage-poc.git "$tmp"
# optionally pin: git -C "$tmp" fetch --depth 1 origin <sha> && git -C "$tmp" checkout <sha>
rsync -a --delete \
  --exclude '.git' \
  --exclude 'node_modules' --exclude '**/node_modules' \
  --exclude 'dist' --exclude '**/dist' \
  --exclude '.yarn/cache' \
  --exclude 'VENDOR.md' \
  "$tmp"/ third_party/backstage-poc/
rm -rf "$tmp"
# update the pinned commit SHA in this file
```

## Run without Docker (workshop path)

From the repo root, inside `nix develop` (Node **22** from root `flake.nix` — host Node 26 breaks native modules; Yarn 4.4.1 via `backstage-app/.yarn/releases`):

```bash
just architecture-backstage-install   # yarn install in backstage-app
just architecture-backstage-start     # backend :7007 + app :3030 (no Docker)
just architecture-backstage-stop      # stop background start
```

- UI: **http://localhost:3030** — do not use :3000 (often Grafana via Docker on director machines)
- Backend: http://localhost:7007  
- Start runs `yarn workspace backend|app run start` with `app-config.architecture.yaml` (workshop port override). Do **not** use `docker compose` for the workshop path.
- `MCP_TOKEN` defaults to `workshop-dev-token` if unset (required by app-config).
- TechDocs: local generator (`runIn: local`); run `just architecture-techdocs-deps` once, put `.cache/techdocs-venv/bin` on PATH, then restart Backstage. First Docs open may take a moment while mkdocs runs.

