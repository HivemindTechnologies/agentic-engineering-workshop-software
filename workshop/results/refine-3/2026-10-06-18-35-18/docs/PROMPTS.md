# Prompts

Append-only, written by `.claude/hooks/log-prompt.sh`. Do not edit past entries.

## 2026-10-06T16:35:20Z · 3cad6336

```text
# refine-3: Refine prompt XP style with milestones as tiny tasks (last: FAIL simulate 2026-10-06-18-34-11)
Minimum Runtime: 00:01
[Results](workshop/results/refine-3/2026-10-06-18-34-11)
[Material](workshop/material/00-base/)
[develop](develop/)

```sh
just prepare refine-3
just claude
```

*WORKTREE*
```
.
├── .claude/
│   ├── commands/
│   ├── hooks/
│   └── settings.json
├── docs/
│   └── PROMPTS.md
├── .gitignore
├── CLAUDE.md
├── justfile
└── README.md
```

*PROMPT TO TEST*
```
/refine a docs/specs/SPEC.v1-todo-list-cli-mvp.md for a todo list CLI. Scala 3, pure FP, Cats, and just check runs the tests. Commands are add, list, done, and remove. The store is one YAML file, todos.yaml, read and written with org.virtuslab::scala-yaml, in the current directory. No color, no table, no Markdown.

These choices are settled, so write the spec:
- Commands are add, list, done, and remove.
- The store is todos.yaml in the current directory.
- just check is the test gate. The workflow file lands with the first code milestone.
- No color, no table, no Markdown.

M1 scala and sbt setup
M2 cats hello world
M3 create and read todos
M4 updates
```

*EXPECTED OBSERVATIONS*
- The structure should stabilize and not vary that much anymore.
- Now the milestones are more manageable and follow your slicing proposal for each unit of work.
- Yet the directions it takes might go in unexpected directions, e.g. mutable state, exceptions, etc.
```
