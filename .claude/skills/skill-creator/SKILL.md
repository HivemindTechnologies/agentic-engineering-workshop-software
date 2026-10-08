---
name: skill-creator
description: >
  Create or update a Claude skill with appropriately scoped instructions and
  supporting files. Use when creating/updating skills, writing SKILL.md
  frontmatter, skill anatomy, progressive disclosure of references, or
  improving skill trigger descriptions.
---

# Skill Creator (workshop copy)

Author and revise skills under `.claude/skills/` for this repo.

**Source of intent:** [The Complete Guide to Building Skills for Claude](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) (Anthropic). This tree is for **local workshop use**. Prefer Anthropic’s current marketplace/plugin `skill-creator` when you want the full upstream eval/iteration tooling.

## Shape example (preserve this contract)

| Example | Path | Frontmatter to keep |
|---------|------|---------------------|
| `refine` | `.claude/skills/refine/SKILL.md` | `name`, trigger-oriented `description` |

Also valid references: `gate-recipes`, `implement`, `steckbrief`.

## Anatomy

```text
skill-name/
├── SKILL.md          required — YAML frontmatter + instructions
└── references/ …     optional — load only when needed (progressive disclosure)
```

Frontmatter **required keys:** `name` (must match folder basename), `description` (what it does **and** when to trigger; keep discovery cheap and a bit “pushy” so the skill is not under-triggered).

## Structural validation (PDF / quick_validate basics)

`just skill-check` / `scripts/skill-check` enforces the guide’s basic structural rules (aligned with Anthropic `skill-creator` `quick_validate.py`):

| Rule | Pin |
| --- | --- |
| File | Exactly `SKILL.md` (case-sensitive) |
| Folder | kebab-case; **no** `README.md` inside the skill folder |
| Frontmatter keys | Only `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility` |
| `name` | kebab-case, ≤64 chars, matches folder, no `claude` / `anthropic` tokens |
| `description` | non-empty, ≤1024 chars, **no** `<` / `>` angle brackets; WHAT + WHEN |
| `compatibility` | optional string ≤500 chars |

## Workflow

1. Capture intent: outcome, trigger phrases, output shape, constraints.
2. Draft `SKILL.md` — only non-obvious guidance; assume Claude can already code.
3. Put long schemas/examples in `references/` and point to them from the body.
4. Run structural validation: `just skill-check` (or `scripts/skill-check`).
5. Assign quality membership when installing a related gate (`min` / `base` / `max`) via `gate-recipes` + `hooks/quality-map.json`; operators switch depth with `check-profile` / `PRE_COMMIT_QUALITY`.

## Do not

- Restate policies already enforced by hooks or scripts
- Mix unrelated workflows into one skill
- Use a `name` that differs from the folder basename
- Put angle brackets in `description` or reserved tokens in `name`
