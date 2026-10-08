# Macro vs micro documentation (v20.M3e)

**Macro (Backstage catalog):** standardised landscape — entity kinds, relations,
shareable Overview URLs, and for APIs an in-UI OpenAPI definition. Directors and
POs navigate one portal.

**Micro (per entity):** TechDocs under `catalog-entities/docs/<name>/` via
`backstage.io/techdocs-ref: dir:./docs/<name>`, plus Overview deep links:

- **VIEW SOURCE** — `demo.example.com/view-source` (GitHub stand-in). Not
  `backstage.io/source-location` with a GitHub `url:`, which makes TechDocs
  resolve `dir:` over the network.
- **Edit pencil** — `backstage.io/edit-url` → GitHub edit of that entity’s
  TechDocs `index.md` (PO-friendly; repo may be private → honest demo limit).
- **VIEW TECHDOCS / Docs tab** — same `techdocs-ref`.

See also `cart-service/OVERVIEW-LINKS.md` for the cart-service fixture notes.
