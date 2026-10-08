# 🏝️ Quality Gates 3

**Check the specs deterministically.** So far a spec's structure depends on the model's attention, and on us not writing contradictory requirements or leaving large gaps. A new quality gate checks the structure, so every team member reads specs of the same shape. The old spec stays; the gate and the updated skills bring it into the new structure.

<!-- journey: quality-gates-3 -->
<!-- backing-lesson: quality-gates-3 -->
<!-- steckbrief:generated -->

<!-- hand:begin -->
<!-- Optional hand edits between these markers survive `presentation-bridge`
     unless you pass `--overwrite`. Keep slide separators (`----` / `---`)
     consistent with lessons/_template.md. -->
<!-- hand:end -->

----

## Quality Gates 3

<div class="two-column">
<div class="column">

*PREPARE*

```sh
just prepare quality-gates-3
just claude
```

</div>
<div class="column">

*WORKTREE*

```plaintext
.
├── .claude/
│   ├── commands/
│   ├── hooks/
│   ├── skills/
│   └── settings.json
├── .githooks/
│   └── pre-commit
├── .github/
│   └── workflows/
├── docs/
│   ├── rules/
│   ├── specs/
│   └── PROMPTS.md
├── project/
│   ├── build.properties
│   └── plugins.sbt
├── scripts/
│   └── spec-check-scala/
├── src/
│   ├── main/
│   └── test/
├── .gitignore
├── .scalafmt.conf
├── build.sbt
├── CLAUDE.md
├── justfile
└── README.md
```

</div>
</div>

----

<!-- .slide: class="steckbrief-prompt-obs" -->

## Quality Gates 3

*PROMPT TO TEST*

```plaintext
add `just spec-check` as a new pre commit hook, try commit and fix the
violations if any
```

*EXPECTED OBSERVATIONS*

- The pre commit hook should be installed
- The commit should have failed at first
- The spec should be updated to the new structure
- The spec check should pass after the violations are fixed
- The commit should succeed in the end

