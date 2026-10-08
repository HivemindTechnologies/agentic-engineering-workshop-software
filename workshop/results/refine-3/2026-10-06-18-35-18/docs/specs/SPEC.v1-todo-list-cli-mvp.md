# SPEC v1: Todo List CLI MVP

A command-line todo list in Scala 3, pure FP style, using Cats (and Cats Effect for the
`IO` boundary). `just check` is the test gate for every milestone.

## Settled decisions

- Commands: `add`, `list`, `done`, `remove`.
- Storage: a single file, `todos.yaml`, in the current working directory. Read and
  written with `org.virtuslab::scala-yaml`.
- Output: plain text lines only — no color, no table layout, no Markdown.
- A GitHub Actions workflow running `just check` lands with the first milestone that
  adds Scala source (M1), not before.

## Data

A todo is `id: Int`, `text: String`, `done: Boolean`. `todos.yaml` holds a YAML sequence
of todos, e.g.:

```yaml
- id: 1
  text: Buy milk
  done: false
```

IDs are assigned by taking the current max id in the file plus one (1 if the file is
empty or absent). IDs are never reused after a `remove`.

## M1: Scala and sbt setup (Status: PENDING)

An empty but buildable, checkable, CI-checked Scala 3 project. No application logic yet.

**Acceptance Criteria:**
- `build.sbt` targets a Scala 3.3.x LTS version and sets `-Werror` in `scalacOptions`.
- `.scalafmt.conf` is present and sets the Scala 3 dialect.
- A placeholder test (e.g. `1 + 1 shouldBe 2`) exists under `src/test` so the test step
  has something to run.
- `just check` exits 0 on a clean checkout (scalafmt check, compile with `-Werror`,
  test, all pass).
- `.github/workflows/ci.yml` runs `just check` on push and on pull request, using the
  same sbt/Scala/JDK versions pinned in `build.sbt`.

## M2: Cats hello world (Status: PENDING)

Wire up Cats and Cats Effect without any todo logic yet, to prove the effect boundary
and dependency setup work before real features land on top.

**Acceptance Criteria:**
- `build.sbt` adds `org.typelevel::cats-core` and `org.typelevel::cats-effect`.
- `Main` extends `cats.effect.IOApp` and its `run` prints a greeting and returns
  `ExitCode.Success`.
- The greeting text is produced by a pure function (e.g. `def greeting: String`),
  separate from the `IO` that prints it, and a unit test asserts the pure function's
  return value directly without running any `IO`.
- `sbt run` prints the greeting once and exits 0.
- `just check` passes with the new dependencies and test.

## M3: Create and read todos (Status: PENDING)

**Acceptance Criteria:**
- Running `add <text>` with no `todos.yaml` present creates the file containing one
  todo with id `1`, the given text, and `done: false`.
- Running `add <text>` when `todos.yaml` already has todos appends a new todo whose id
  is one greater than the current max id, without altering existing entries.
- `add` with an empty or whitespace-only text argument prints an error naming the
  `text` field to stderr, exits non-zero, and leaves `todos.yaml` unchanged (or absent).
- `list` on a missing or empty `todos.yaml` prints exactly `No todos.` and exits 0.
- `list` with todos present prints one plain-text line per todo in ascending id order,
  formatted `[ ] <id> <text>` for an open todo and `[x] <id> <text>` for a done one —
  no color codes, no table borders/alignment padding, no Markdown syntax.
- A todo written by `add` and then read back by `list` round-trips the exact text
  (including spaces) unchanged.
- Malformed YAML in `todos.yaml` causes `list` (and `add`) to print a parse-error
  message to stderr and exit non-zero, rather than an uncaught exception/stack trace.
- YAML encoding/decoding goes through `org.virtuslab::scala-yaml` only.

## M4: Updates (Status: PENDING)

Covers `done` and `remove`, the two commands that mutate an existing todo by id.

**Acceptance Criteria:**
- `done <id>` for an id present in `todos.yaml` sets that todo's `done` to `true` and
  leaves every other todo (id, text, done) unchanged.
- `done <id>` for an id not present in `todos.yaml` prints an error naming the missing
  id to stderr, exits non-zero, and leaves the file byte-for-byte unchanged.
- `remove <id>` for an id present in `todos.yaml` deletes that entry and leaves the
  remaining todos (id, text, done) unchanged and in their original order.
- `remove <id>` for an id not present in `todos.yaml` prints an error naming the
  missing id to stderr, exits non-zero, and leaves the file byte-for-byte unchanged.
- `remove` does not renumber or reassign the ids of the remaining todos.
- `done`/`remove` given a non-numeric id argument print an error naming the `id`
  argument to stderr and exit non-zero, without reading or writing `todos.yaml`.
- `list` after a `done` shows `[x]` for that id; `list` after a `remove` no longer
  shows that id.
