# TechDocs in-doc search (v20.M3f)

## Symptom

Docs tab search box (“Search cart-service docs”) showed **No results found** for terms that appear on the page (e.g. `role`).

## What that search bar actually is

It is **not** MkDocs Material’s in-page lunr over `search/search_index.json`.

Backstage renders `TechDocsSearch`, which queries the **Search plugin** (`types=techdocs`, filters = entity kind/name/namespace). The MkDocs `search_index.json` is only an **input** to `DefaultTechDocsCollatorFactory`, which copies docs into the Lunr (or Postgres) search engine on a schedule.

## Root cause (this POC)

1. Local DB is SQLite (`better-sqlite3` / `:memory:`). `plugin-search-backend-module-pg` skips registration → Lunr fallback from `plugin-search-backend` (fine).
2. TechDocs collator default schedule is **every 10 minutes** (`initialDelay` ~3s).
3. At first collator run, `cart-service` may already have `techdocs-ref`, but the site is often **not published yet** (publish happens on first Docs sync). Fetch of `…/search/search_index.json` fails → collator yields **zero** techdocs docs → Lunr has **no techdocs index**.
4. UI search then hits `MissingIndexError` (logged as 500); the autocomplete surfaces **No results found**.
5. After Docs has published and the next collator run succeeds, the same query returns hits (verified: `term=role` → Role section).

## Workshop fix

`app-config.architecture.yaml` sets:

```yaml
search:
  collators:
    techdocs:
      schedule:
        frequency: { seconds: 30 }
        timeout: { minutes: 3 }
        initialDelay: { seconds: 3 }
```

**Demo script:** open `cart-service` → Docs once (so TechDocs builds/publishes), wait ~30s for collator, then search `role` / `checkout`. Restart Backstage after changing the schedule.

## Not the bug

MkDocs does emit a usable `search/search_index.json` under the published static docs tree; missing source text was a red herring.
