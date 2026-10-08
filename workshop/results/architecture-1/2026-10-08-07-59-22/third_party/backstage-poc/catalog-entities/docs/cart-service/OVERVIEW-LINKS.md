# cart-service Overview deep links (v20.M3)

Workshop notes for Overview actions on `component:default/cart-service` (Home list top entry).

## VIEW SOURCE (M3b)

AboutCard **VIEW SOURCE** is wired by the workshop `DemoEntityAboutCard` from:

```yaml
demo.example.com/view-source: https://github.com/HivemindTechnologies/backstage-poc/tree/main/catalog-entities/docs/cart-service
```

Do **not** use `backstage.io/source-location: url:https://github.com/…` — TechDocs
`DirectoryPreparer` resolves `techdocs-ref: dir:…` against that URL and hits
`api.github.com` (404). The demo annotation keeps TechDocs on
`managed-by-location` (local file) while still enabling the AboutCard control.

The same URL also appears on Overview **Links** (`Source (GitHub stand-in)` via
`EntityLinksCard`). Intentional stand-in: demo YAML, not a real cart microservice repo.

## VIEW TECHDOCS and Docs tab (M3c)

Both use the same annotation from M3a:

```yaml
backstage.io/techdocs-ref: dir:./docs/cart-service
```

The M3a `techdocs-ref` annotation alone is **sufficient** for Overview **VIEW TECHDOCS**. Docs tab and the Overview button share that TechDocs target. After changing docs, restart Backstage (or wait for TechDocs rebuild) and use the in-page refresh if the green “newer version” banner appears.

## Edit pencil (M3d)

Overview pencil uses:

```yaml
backstage.io/edit-url: https://github.com/HivemindTechnologies/backstage-poc/edit/main/catalog-entities/docs/cart-service/docs/index.md
```

Story: PO edits TechDocs markdown in the browser without an IDE. **Limitation:** the
upstream POC repo may be private or missing → GitHub can 404; the annotation and
pencil affordance still demonstrate the Backstage pattern for journey slides.

## Known TechDocs UX issues (M3f / M3g)

- In-doc search: Backstage Search collator (not MkDocs UI). Open Docs once, wait ~30s (architecture collator schedule), then search — details in `TECHDOCS-SEARCH.md`.
- Green “newer version” / **REFRESH** banner: local `dir:` preparer always rebuilds (empty etag). Often no visible text change — click once or ignore; details in `TECHDOCS-REFRESH.md`.

Spread pattern for all Components / Resources / APIs: `docs/MACRO-MICRO.md` (M3e).
