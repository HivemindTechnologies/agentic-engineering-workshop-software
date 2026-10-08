# architecture-4 — soft codec isolation (ArchUnit)

Single-module twin under `micro-poc-soft/`. Packages separate app from codec;
`org.virtuslab::scala-yaml` is on the project classpath, but **ArchUnit** forbids `todo.app`
from depending on `org.virtuslab.yaml`.

```sh
cd micro-poc-soft
just check
```

See also `docs/architecture/micro/CODEC-ISOLATION.md` for physical vs ArchUnit vs facade.
