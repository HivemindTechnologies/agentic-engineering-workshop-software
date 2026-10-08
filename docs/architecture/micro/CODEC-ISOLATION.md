# Codec isolation — physical vs ArchUnit vs facade

Workshop micro-architecture note (SPEC.v29). The product store uses
`org.virtuslab::scala-yaml`; directors may still say “like Circe for JSON.”

## When to use which

| Approach | Use when |
|----------|----------|
| **Physical (sbt modules)** | App never needs the low-level API. Put encode/decode in a `codec` subproject; app depends only on that artifact. Compile-time / classpath cut. See `architecture-3/micro-poc`. |
| **ArchUnit (soft)** | You stay on one module (or cannot cut the dependency) but still want “package A must not call package B.” Enforce in tests. See `architecture-4/micro-poc-soft`. |
| **Facade** | Custom encoders still need `org.virtuslab::scala-yaml` (or Circe). Keep those types **inside** the codec module; export only a boundary (`StoreCodec`) so app code never imports the low-level package. Demonstrated in both POCs via `todo.codec.StoreCodec`. |

If a clean facade is impossible and the low-level types must appear in app signatures, prefer ArchUnit (or accept the leak explicitly) — do not claim physical isolation still holds.

## Proof commands

```sh
# Strong tree
cd workshop/material/architecture-3/micro-poc && just codec-isolation-check

# Soft tree
cd workshop/material/architecture-4/micro-poc-soft && just check
```
