# Backstage MCP (read-only) — directors

1. Enter the shared flake: `nix develop` (Node + Yarn from the flake).
2. Start the local POC: `just architecture-backstage-install` (once) then `just architecture-backstage-start`.
3. Point Claude / Cursor MCP at `docs/architecture/poc/mcp.json` (or merge that `mcpServers.backstage` block into your user MCP config). The config targets **http://localhost:7007** and sets **`BACKSTAGE_MCP_READONLY=true`** — read-only catalog knowledge, no write tools.
4. Ask a read-only question (e.g. “What APIs does cart-service consume?”).

Do not point this workshop config at a remote production catalog or enable write access.
