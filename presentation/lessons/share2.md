# 💡 Share

**Sharing a skill.** The Plugin lesson packaged a skill. Where does a shared skill live, and how is a change to it tested?

----

## Why sharing a skill is hard

- Its interface is prose read by a model: no compiler, no type, no red build
- Unpinned, a reworded sentence changes the behaviour of every user at once
- So one team runs a new version first and reports what it caught

----

## Review a change like code

Per repository, a skill drifts. As a versioned plugin, it changes by a version bump.

- **Owner:** one named team, in the skill's `README.md`
- **Review:** a reworded `SKILL.md` is a pull request
- **Test, in this repo:** `just simulate <lesson>` lets an agent work one journey lesson
- **Verdict:** `just judge <lesson>`: a second agent checks the result against `JUDGE.md`

----

## A skill served over MCP?

- **Over MCP, today:** a tool, not a skill: no local files, no frontmatter; a change is live for everyone at once
- **Over MCP, future:** [Skills over MCP](https://modelcontextprotocol.io/extensions/skills/overview): real skills, changes still live for everyone; not yet in Claude Code or Cursor
- **As a plugin:** a change is a pull request; users get it with `claude plugin update`, or from their next launch once they turn on auto-update

----

## Testing a skill

`skill-creator`, Anthropic's skill for writing skills, runs two tests:

- **Output test:** runs test prompts with and without the skill, then grades both
- **Trigger test:** tunes the description on prompts that should and should not trigger it

----

## What to commit

- **Commit:** `AGENTS.md`, skills, specs, research and survey docs
- **Keep private:** personal global rules, credentials
- **Optional, prompts:** the `log-prompt.sh` hook appends each to `docs/PROMPTS.md`; commit it if you want the history
