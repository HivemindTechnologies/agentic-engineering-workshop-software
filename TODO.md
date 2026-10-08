# TODO

## Active (architecture branch)

- [ ] Push rebased `architecture` with `--force-with-lease` (local is ahead of / diverged from `origin/architecture` after rebase onto `origin/main`).
- [ ] Wire v20 architecture lessons into the Part 2 spine (today: commented placeholders after `lifecycle2` / before `lesson-qualitygates4`; chrome and deck work without them).
- [ ] Confirm DONE for IMPLEMENTED milestones still awaiting review: v24.M1a–c, v24.M3e; v22.M7-skill-check-pdf; v28.*; v30.*; v26.M7–M8 (and other IMPLEMENTED leaves you care about).
- [ ] v24 remaining PENDING: M2 (strip speaker notes), M3d (kind icons on progress dots), M4a–b (recap / concept templates), M5a–b (Zoom/chat protocol + when you act), M6 (place recaps / warm Steckbrief on Part 2).
- [ ] v26 remaining PENDING: M9 (journey lesson on AC↔test), M10 (Part 2 deck teaches AC↔test).

## Johannes

- [ ] Write the part 2 concept / workshop design. The new part 2 slides get generated from it (part 1 lives in `presentation/deck-software-part1.md`).
- [x] Fix the vulnerabilities in `presentation/`. Minimal path: npm `overrides` + allowlist gate (`just presentation-npm-audit`); remaining highs are puppeteer/decktape via reveal-md 6 (see v17.M6). Full zero without reveal-md major change is still upstream-blocked.
- [ ] Extend `flake.nix` so the whole toolchain comes from it and "works on my machine" bugs go away.

## Isaias

- [ ] Prepare journey lessons on mermaid, architecture and backstage. Start in the current setup; move to the extended setup once the structural work (flake, journey selection) is done.
- [ ] https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf introduce skill-creator skill
- [ ] explore structural skill validation

## Open Decisions

- [ ] Journey selection: the architecture lessons may need a different base than the Scala todo-list CLI. Option A: make a journey selectable, which needs several journeys. Option B: keep one linear journey and introduce a break where the base changes, so the project grows in one direction.
- [ ] Keep a single `workshop/JOURNEY.md`, or one per journey? This depends on the journey-selection decision.
