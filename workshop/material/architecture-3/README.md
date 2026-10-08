# architecture-3 — strong codec isolation (sbt modules)

Self-contained multi-module POC under `micro-poc/`:

| Subproject | Role |
|------------|------|
| `codec` | Owns `org.virtuslab::scala-yaml`; encode/decode only here |
| `cli` | App/domain; depends on `codec`, **not** on `org.virtuslab::scala-yaml` |

```sh
cd micro-poc
just check
just codec-isolation-check   # fail-closed physical cut (v29.M2)
```

Directors: do **not** add `org.virtuslab::scala-yaml` to the `cli` module.
