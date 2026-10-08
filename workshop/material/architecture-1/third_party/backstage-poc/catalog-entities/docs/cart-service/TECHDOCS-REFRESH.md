# TechDocs “newer version” refresh banner (v20.M3g)

## Symptom

Green banner: **A newer version of this documentation is now available, please refresh to view** with a **REFRESH** button — even when the markdown looks unchanged after refresh.

## What REFRESH does

`TechDocsStateIndicator` shows `CONTENT_STALE_READY` when `syncEntityDocs` returns `"updated"`. **REFRESH** calls `contentReload()` and re-fetches the already-published HTML. It does not “undo” a phantom edit; it just loads whatever is in TechDocs storage after the sync rebuild.

## Root cause (local `dir:` builder)

With `techdocs.builder: local`, every Docs open (after a short in-memory TTL) runs a sync/build:

1. `DefaultDocsBuildStrategy.shouldBuild` is **always true** when builder is `local`.
2. `DirectoryPreparer` for `dir:…` returns **`etag: ""`** on purpose (“Instead of supporting caching on local sources…” in upstream `dir.cjs.js`).
3. Empty etag → no `NotModifiedError` → DocsBuilder always regenerates → sync finishes with **`updated: true`** even when source markdown bytes did not change.
4. UI therefore offers REFRESH. Content after refresh often looks identical because the rebuild wrote the same prose with a new build timestamp.

There is also a ~60s `BuildMetadataStorage` gate (`shouldCheckForUpdate`) so the banner is less chatty if you re-open within a minute; after that, local `dir:` syncs look “stale” again.

## Workshop stance (accepted limitation)

Do **not** fight upstream caching for this demo path. Director one-liner:

> Local `dir:` TechDocs always rebuilds; the green banner can appear with no visible text change — click **REFRESH** once or ignore it.

A real fix would need etag/hash caching for directory preparers or `techdocs.builder: external` with CI-published sites — out of scope for M3g beyond documenting this.

## Related failure: GitHub `source-location` + local `dir:` TechDocs

If Docs shows **Building a newer version… failed** with
`api.github.com/repos/…/commits/main/status … 404`, a GitHub
`backstage.io/source-location` is resolving `techdocs-ref: dir:…` over the
network. Remove that annotation (keep a Links stand-in instead) — see
`OVERVIEW-LINKS.md` (M3b).

## Related

In-doc search timing is tracked separately in `TECHDOCS-SEARCH.md` (M3f).
