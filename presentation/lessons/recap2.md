# 💡 Recap

**Where Part 1 left us.** What we built, then what is still hard.

----

## Harness and sandbox

- **Harness:** `claude`, with model, system prompt, context and tools
- **Sandbox:** `nono` starts the agent, so the boundary sits outside it
- **Profile:** `nono.json`, committed; widening it is a reviewed diff

----

## Refine and implement

**Structure ladder:** prompt → `/refine` → milestones → `WOW.md` → `CLAUDE.md`

- **`/refine`:** writes a spec; you review it
- **`/implement`:** a test per criterion, then the code
- **Status:** `PENDING` → `IMPLEMENTING` → `IMPLEMENTED` → `✅ DONE`, after you confirm

----

## The gate ladder

1. **pre-commit:** `just check` runs `scalafmt`, compile and tests
2. **`just spec-check`:** checks spec structure
3. **`just check-redundancies`:** CPD finds copy/paste

----

## Still hard: communication

<img src="assets/images/comm-is-hard.svg" alt="two panels: a person cannot follow a speaker saying blah, nor a robot saying boop beep" class="drawing">
