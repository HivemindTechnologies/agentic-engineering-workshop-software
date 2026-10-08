# SPEC.v19: Software track, Part 2 deck

Part 1 of the software track ran on 2026-10-01, recorded in two files: `GMT20261001-065902_Recording.transcript.vtt` (3:02 h) and `GMT20261001-100129_Recording.transcript.vtt` (1:02 h). It covered every lesson from `harness1` to `lesson-qualitygates4`. It did not reach `subagents1`, `mcp1` and `plugin1`, and at the end Johannes announced them for next week, together with a short talk on supply-chain attacks. Part 2 is one more online half-day with the same group. It owes those lessons and a few rushed demos. Then it delivers the Part 2 content signed in `CONCEPT.md` ("Beyond Traditional Code", the review cascade, hardening the profile, the close), and it answers the questions raised in the room and in two written feedbacks sent after the session: one from a participant (feedback A) and one from the DI team (feedback DI). Isaias' journey lessons on mermaid, architecture and backstage, listed for Part 2 in `TODO.md`, belong to his own v20 spec and stay outside this one.

The two parts start from material of different quality. Every Part 1 lesson was reviewed by a human and improved with AI help before it was presented. Every prepared Part 2 lesson (`presentation/lessons/*2.md`) was written by AI and never reviewed by a human. The Part 2 deck therefore treats the Part 1 lessons as finished content, and the prepared Part 2 lessons as drafts that must reach the Part 1 standard (M3). From here on, both trainers and every reader review all of it continuously, so review is how this spec is worked, not a step in it.

This spec is a first step. An agent built a first draft of the deck from it (`presentation/deck-software-part2.md`). Humans and agents now improve that draft, and a later spec plans the next iteration of the whole deck.

**Notation.**

- **Spine**: `presentation/deck-software-part2.md`, built by `presentation/.bin/build-deck` like `deck-software-part1.md`.
- **Reviewed lesson**: a lesson file the Part 1 spine lists. A human has reviewed it, and Part 2 reuses it unchanged.
- **Draft**: a prepared `presentation/lessons/*2.md` file, written by AI without human review. A draft is input to a Part 2 lesson, not its content.
- **Part 2 lesson**: a lesson file the Part 2 spine lists that is not a reviewed lesson. It is either a draft after review or a new file (`recap2`, `share2`).
- **Owed lesson**: a lesson in the Part 1 spine that the session did not reach: `subagents1`, `mcp1`, `plugin1`.
- **Rushed demo**: a lesson the session reached without showing its result. `lesson-qualitygates3` ran `just spec-check` before the agent had written it. `lesson-qualitygates4` was only announced. `lesson-implement2` was skipped before the app ran, and `lesson-refine7` and `lesson-qualitygates2` were only described.
- **Room question**: a question or suggestion from either recording or from a written feedback, named by its topic. Participants' names stay out of the repository.
- **Uncovered topic**: a room question Part 2 does not answer in a lesson. The spine's closing slides list each one, marked "not yet" or "deliberately left out".
- **Promise**: something a trainer said on the recording would come next week.
- **Budget**: planned minutes per spine line.

**Outcomes.** `CONCEPT.md` promises each participant four things at the end of Part 2. Every lesson in the spine serves at least one of them. The table names the lesson that produces each outcome, or the gap that remains:

| Outcome (`CONCEPT.md`, Success Criteria) | Produced by | Gap |
| --- | --- | --- |
| A sandbox in version control, used all day | every demo runs in `just claude`, under the committed `nono.json`; `sandbox2` explains why every command runs in the box, and participants box their own commands with `nono run` | participants do not write a profile of their own; the Claude and Cursor profile slides are cut (Q26) |
| An `AGENTS.md` and a self-written skill, plus one task where the skill took effect without being mentioned | none | dropped from Part 2 (Q6), a deviation from `CONCEPT.md`: Part 1 shipped `CLAUDE.md` and had the agent convert the shipped commands to skills, no participant wrote either, and there is no homework |
| One change taken through spec, review, implementation and gate | none | dropped from Part 2 (Q31), a deviation from `CONCEPT.md`: `review2`, `types2` and `laws2` are theory only, and Part 1's refine and implement lessons already ran the loop as trainer demos |
| Three things the agent must never do, each with the line that enforces it | `sandbox2`, "Three things an agent must never do" | participants see the rules; they do not write their own (Q9) |

**Time frame.** Four slots of 50 min: 50 min, a 10 min break, 50 min, a 20 min break, 50 min, a 10 min break, 50 min. That is 240 min in total and 200 min of teaching. Blocks and slots are independent (Q32). The spine's three `-- <block>` lines follow the journeys of `CONCEPT.md`; a `~~ Break` line follows the clock. So a break may fall inside a block: `mcp1` opens Local to Team at the end of slot 1, and `lifecycle2` opens Beyond Traditional Code in slot 2. A `~~ Break` line in the spine marks each slot end: slots 1 to 3 end with a check-in and a break (M9). The slides show neither clock times nor durations; the trainers announce them live (Q22).

**Questions.** Part 1 spent about 45 of its 225 teaching minutes (19%) on questions, measured from the two recordings. Feedback on Part 1 asked for clear ground rules, so the slide "Asking questions" states them (M9):

- **Any question** (how, why, what about our setup): the participant speaks up or writes in the Zoom chat, at any time, and may interrupt. The trainer answers at once or keeps it for the next check-in.
- **Blocking** (a login fails, a clone fails, `just prepare` errors, someone cannot follow): the participant writes in the Zoom chat. The second trainer fixes it at once, in chat or a breakout room, while the first keeps teaching.
- **Check-ins**: slots 1 to 3 end with a check-in. The trainers answer the open chat questions and ask the room what is unclear. The 30 min Q&A in slot 4 is the last check-in. Unanswered questions go to the Slack channel.

**Slots.**

1. **Spec, review, subagents, MCP** (32 min + `spec-driven2`): `recap2` 8, `spec-driven2` ?, `review2` 11, `subagents1` 4, `mcp1` 9.
2. **Plugin, share, sandbox, lifecycle, architecture** (35 min + architecture): `plugin1` 6, `share2` 4, `sandbox2` 20, `lifecycle2` 5, then the architecture lessons ?.
3. **Architecture, redundancy gate** (12 min + architecture): the architecture lessons, continued ?, `lesson-qualitygates4` 12.
4. **Types and laws** (20 min + 30 min Q&A): `types2` 10, `laws2` 10, then the Q&A on the spine's closing slides 30.

A `?` marks a part without a budget yet: `spec-driven2` absorbed `spec2` (Q32) and its minutes are set once the content settles (M8); the architecture lessons come from the `architecture` branch (v20) and the spine holds only commented placeholders for them. That is 99 min of budgeted lessons. With 30 min of Q&A it makes 129 of the 200 teaching minutes; the remaining 71 min hold `spec-driven2`, the architecture lessons, the check-ins and overruns. This list is the only place that holds the budget: `build-deck` keeps minutes out of the spine on purpose, because a guessed number there reads like a measured one. The minutes follow the trainers' timeline of 2026-10-07 and are estimates, not measured. `subagents1` gets 4 because slot 1 only says what a subagent is. `plugin1`, `share2` and `sandbox2` fill about 30 of slot 2's 50 min, with `sandbox2` at 20; `lifecycle2` and the architecture lessons get the rest. Slot 4 holds 20 min of content and 30 min of questions.

**Pace.** Measured from the two recordings: theory lessons took 5 to 8 min without questions (`context1` 8, `skills1` 7, `qualitygates1` 5, `files1` 6); 🏝️ journey lessons demonstrated by a trainer took 6 to 11 min (`lesson-refine3` 6, `lesson-refine1a` 8, `lesson-refine2` 10, `lesson-implement1` 11). Not measured: participants working an exercise themselves, because Part 1 was almost entirely trainer demo. Part 2 stays demo-first: one participant could not follow the Part 1 demos live, and feedback A did not need the hands-on part. Participants may follow along, and `just prepare <lesson>` lets anyone catch up at the next check-in.

**Exercises.** Part 2 handles exercises like Part 1. A 💡 lesson is theory. Hands-on happens in 🏝️ journey lessons: the trainer demos, and participants follow along after `just prepare <lesson>`. There is no homework. The one live exercise is `sandbox2`'s: participants box their own commands (Q9).

## M1: Spine skeleton and re-entry (Status: ✅ DONE)

A participant who last touched the repository in Part 1 is back at a known state within the first 10 minutes.

**Acceptance Criteria:**

- [x] happy-presentation-deck-software-part2-md-exists: `presentation/deck-software-part2.md` exists with the Part 1 frontmatter and separators, a title slide reading "Software Track, Part 2", and one `== Part 2` lesson list.
- [x] sad-start-slide-clones-https-https-github: Its "Before we start" slide clones over HTTPS (`https://github.com/HivemindTechnologies/agentic-engineering-workshop-software`), then runs `git pull` and `nix develop`. Part 1 used the SSH URL, which failed for a participant.
- [x] happy-new-theory-lesson-recap2-recaps-part: A new theory lesson `recap2` recaps Part 1 on at most three sub-slides: harness and sandbox; the refine and implement loop with its structure ladder (prompt, `/refine`, milestones, `WOW.md`, `CLAUDE.md`, status `IMPLEMENTING` → `IMPLEMENTED` → `DONE`); and the gate ladder (pre-commit, `scalafmt`, `spec-check`, CPD). Its terms are the ones the reviewed Part 1 lessons use.
- [x] happy-present-check-passes-new-spine: `just present-check` passes with the new spine.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, classes `SpineSkeletonM1`, `RecapM1` and `BuildM1`, at least one test per criterion. `BuildM1` runs `build-deck --lint` and assembles the Part 2 spine. `just present-check` adds the headless export, needs `presentation/node_modules` and passed when run by hand.
- `recap2`'s gate ladder states what the material does: the pre-commit hook runs `just check` (`scalafmt`, compile, tests), while `just spec-check` and `just check-redundancies` (CPD) are separate recipes (`workshop/material/quality-gates-4/justfile`, `workshop/material/refine-7/.githooks/pre-commit`).
- The spine's "How this works" slide no longer names 🛠️ homework, since Part 2 has none (Exercises).
- `tests/v17_presentation_port_test.py` no longer asserts that `deck-software-part2.md` is absent: v17.M1 required only the infrastructure spine to be absent, and v19 adds the Part 2 spine.

## M2: Reuse the owed lessons and replay the rushed demos (Status: ✅ DONE)

Part 1 as delivered and handed out is commit `8889ae9`. The Part 2 deck picks up exactly where the session stopped, by listing the same reviewed lesson files again. A fix to a shared lesson file lands in both decks; the Part 1 spine stays as delivered.

**Acceptance Criteria:**

- [x] happy-part-spine-frozen-git-diff-8889ae9: The Part 1 spine is frozen: `git diff 8889ae9` (the commit that delivered Part 1) is empty for `presentation/deck-software-part1.md`. The lesson files it lists may improve, for both decks: `plugin1` drops its last slide, "Take the sandbox home".
- [x] happy-part-spine-lists-subagents1-mcp1-plugin1: The Part 2 spine lists `subagents1`, `mcp1` and `plugin1` once each, in the Part 1 order. It reuses the lesson files, so the two decks show the same slides for them.
- [x] happy-lesson-qualitygates3-lesson-qualitygates4-run-again: `lesson-qualitygates3` and `lesson-qualitygates4` run again as the first hands-on, from the unchanged lesson files, with time for participants to finish the run before the result slides.
- [x] happy-anything-part-adds-reused-lesson-goes: Anything Part 2 adds to a reused lesson goes into a new Part 2 lesson file instead. No lesson file appears under two ids.
- [x] happy-present-check-passes-spines: `just present-check` passes for both spines.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `ReuseM2`. The freeze test diffs `deck-software-part1.md` against `8889ae9`. Shared lesson files are not frozen: the review in M7 changed `plugin1` and the Steckbriefs.
- The time to finish `lesson-qualitygates3` and `lesson-qualitygates4` comes from the budget, 15 and 12 min, against the 6 to 11 min that trainer-run journey lessons took in Part 1 (Pace). Nothing is added to the reused lesson files for this.
- `just present-check` exports only `software-part1`; `export-html software-part2` was run by hand and passed.

## M3: Bring every Part 2 lesson to the Part 1 standard (Status: ✅ DONE)

A draft is rewritten until it meets the standard of the reviewed Part 1 lessons. The same holds for the new Part 2 lessons, because an agent writes those too. The content criteria in M4 to M6 describe the finished lesson, not the draft. The criteria below record the defects already found in the drafts.

**Acceptance Criteria:**

- [x] happy-factual-claim-part-lesson-either-cites: Each factual claim in a Part 2 lesson either cites a source on the slide or is removed. The drafts' known uncited claims are `review2`'s "Review quality collapses past a few hundred lines" and "A 1000-line PR gets rubber-stamped".
- [x] happy-example-uses-todo-list-cli-names: Each example uses the todo-list CLI and names things that exist in the workshop repository: paths, `just` recipes, spec milestones. `laws2`'s expense-splitting domain (`Split.evenly`, `genMoney`, balances) is replaced by a law over todos, for example the round trip of the YAML store.
- [x] happy-cross-reference-names-lesson-spine-lists: Each cross-reference names a lesson that this spine lists. Known broken references: `feature2` builds on "Commands 2", which is not in the spine; `gates2` runs its gate "against the commit before Types 2", which exists only if `types2`'s exercise ran; `lifecycle2` refers to a Variance 1 exercise that no longer exists.
- [x] happy-part-lesson-section-slide-assigns-homework: No 💡 Part 2 lesson has a 🛠️ section, and no slide assigns homework.
- [x] happy-terms-match-concept-md-reviewed-lessons: Terms match `CONCEPT.md` and the reviewed lessons: "quality gate" for a deterministic check on the work, "guardrail" for a boundary on the system, and "review burden" for what a human must still read.
- [x] happy-slide-simple-concise-clear-distinct-one: Each slide is simple, concise, clear and distinct: one idea per slide, at most four bullets, each bullet one short line, no filler, no "not X but Y" antithesis, no uncited number.
- [x] happy-content-grounded-room-question-repository-fact: Content that is not grounded in a room question, a repository fact or a cited source is removed. No `TODO` remains on a Part 2 slide, except on `sandbox2`'s two proposal slides (Q17).
- [x] happy-comic-drawing-part-lesson-one-part: Each comic and drawing in a Part 2 lesson is one that the Part 1 deck and its lessons did not show. Logos are exempt.
- [x] sad-images-run-across-four-slots-recap2: Images run across all four slots. `recap2` shows `comm-is-hard`; `share2` shows `turnoff-us-natural-language.jpeg`; `meta2` shows `monkeyuser-255-effort-shift.png`; `feature2` shows `xkcd-1513-code-quality.png`; `types2` shows `xkcd-1537-types.png`; `review2` shows `turnoff-us-tail-f-without-grep.png`; `sandbox2` shows `turnoff-us-permission-issue.png`; `lifecycle2` shows `sdlc1` and `sdlc2.svg` as a before and after pair.
- [x] happy-spec2-drops-slide-throw-run-away: `spec2` drops the slide "Throw a run away" with xkcd 1597; its bullet moves to "Spec in, LGTM out".
- [x] happy-trimmed-review2-drops-what-human-reads: Trimmed: `review2` drops "What the human reads" (its bullets sit on other slides) and folds Implementation Details into "One review, on the spec"; `sandbox2` drops xkcd 2347, which repeated `plugin1`'s supply-chain point, and folds "Skipping approvals" into one line under the never-do rules.
- [x] happy-comics-picked-provoke-discussion-spec-driven2: ~~More comics, picked to provoke discussion. `spec-driven2` shows `monkeyuser-232-specs-vs-no-specs.png` and `commitstrip-2016-precise-spec.jpg`, each on its own slide with one question for the room; `spec2` shows `monkeyuser-just-a-button.png`; `mcp1` shows `xkcd-2044-sandboxing-cycle.png`; `sandbox2` shows `xkcd-1200-authorization.png`; `review2` shows `monkeyuser-248-unit-tests.png` and `monkeyuser-266-ai-assistant.png`.~~ Superseded by Q26: `commitstrip-2016-precise-spec.jpg` is cut.
- [x] happy-presentation-bin-build-deck-lint-passes: `presentation/.bin/build-deck --lint` passes for every Part 2 lesson.
- [x] happy-once-part-lesson-finished-budget-slots: Once a Part 2 lesson is finished, its budget in the Slots list is re-estimated against the pace measured in Part 1.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `StandardM3`. Several checks are heuristics: a number with two or more digits, or a percentage, on a slide line needs a link on the same line; a bullet is at most 100 characters without link targets; ", not " and "not just" are banned; no Part 2 lesson contains `TODO`.
- Every Part 2 lesson lost its 🛠️ section. Every `TODO` was resolved or its slide removed: `share2` lost "Your own skill" (Q6); `meta2` labels `DESIGN.md` a proposal; `review2` names the criterion gate as the next one to build; `laws2` states that no property test exists yet and that `munit-scalacheck` is already in `build.sbt`.
- The `hitl-options` drawing dropped out of the image plan: the repository has no exporter for `docs/drawings/*.excalidraw`, and headless Chrome does not start in the sandbox. `product2` and `laws2` show no image.
- `review2` keeps the cited diff-size numbers (SmartBear, Google).
- `lifecycle2` dropped "Four conditions for unattended runs": its "narrow network" condition contradicts the committed `nono.json` (`"network": {"block": false}`). It also dropped the uncited claim about Claude Code's own sandbox.
- `gates2` dropped its fast/slow and criterion-to-test slides, because `recap2` and `review2` now hold them.
- The Slots list holds the re-estimated budgets; its paragraph states the rule behind them.

## M4: Local to Team, answering the room (Status: ✅ DONE)

The Local to Team block from `CONCEPT.md` was promised in Part 1 and promised again live to two participants. It runs in full.

**Acceptance Criteria:**

- [x] happy-block-contains-mcp1-plugin1-plus-new: The block contains `mcp1` and `plugin1`, plus the new theory lessons `share2` and `meta2`. `subagents1` closes slot 1, as in the Part 1 spine.
- [x] happy-share2-repeats-nothing-plugin1-already-shows: `share2` repeats nothing `plugin1` already shows: the Cursor transfer, "Extract or duplicate", "What sharing costs" and "A plugin is a supply chain". It builds on them.
- [x] happy-share2-answers-where-shared-skill-lives: `share2` answers where a shared skill lives: a skill served centrally over MCP compared with a skill committed per repository or installed as a versioned plugin. It covers who owns the skill, how a change is reviewed, and how a change is checked before it reaches N repositories, using skill checking with `just simulate` and a judge, as this repository does.
- [x] sad-share2-keeps-skills-promise-part-isaias: `share2` keeps the skills promise from Part 1: Isaias deferred the skill deep dive, Anthropic's skill-authoring guide and its skill-creator skill, to next week. One sub-slide says what they validate (structure, description triggers) and what they cannot validate (whether the skill delivers).
- [x] happy-share2-answers-what-commit-one-sub: `share2` answers what to commit, on one sub-slide: what goes into the repository (`AGENTS.md`, skills, specs, research and survey docs) and what stays private (personal global rules, credentials). It also answers whether to commit prompts, using `docs/PROMPTS.md` and the `log-prompt.sh` hook as the example.
- [x] happy-share2-ends-two-exhibits-concept-md: `share2` ends on the two exhibits from `CONCEPT.md`: `xp-clean-code` and `obra/superpowers-marketplace`.
- [x] happy-new-theory-lesson-meta2-answers-questions: A new theory lesson `meta2` answers both questions on keeping specs and rules true. First, review the rules themselves on a schedule: a refactoring loop compares the code with `WOW.md` and the specs, and a `DESIGN.md` that the specs converge into turns a change to the system into a small design diff. Second, "spec in, LGTM out" is not always realistic. Milestone slicing is the biggest lever, and throwing a run away and regenerating it is a valid move.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `LocalToTeamM4`.
- `share2` shares no `##` heading with `plugin1` and names Plugin 1 on its title slide. The answer on where a shared skill lives is the "Where a skill lives" table (owner, how a change reaches N repositories) plus "Review a change like code" (owner, pull request, `just simulate`, `judge`).
- `share2`'s last slide holds only the two exhibits; `github/spec-kit` was removed.
- `meta2`'s refactoring loop ends in a choice, fix the code or fix the rule. "Not always" names milestone slicing as the biggest lever and says a bad run is reverted and regenerated.

## M5: Beyond Traditional Code (Status: ✅ DONE)

The signed Part 2 content. Each lesson takes up the room question it answers.

**Acceptance Criteria:**

- [x] happy-slot-runs-feature2-product2-types2-laws2: Slot 3 runs `feature2`, `product2`, `types2` and `laws2`. Slot 4 runs `review2`, `sandbox2` and `lifecycle2`.
- [x] sad-feature2-15-min-trainer-demo-participants: ~~`feature2` is a 15 min trainer demo that participants may follow along: the trainer takes the milestone `todo list --overdue` (Q8) through `/refine`, an explicit spec review, `/implement` and `just check`, finds one case the result gets wrong, and writes a failing test for it.~~ Superseded by Q31: `feature2` is cut.
- [x] happy-review2-answers-room-who-reviews-feedback: `review2` answers the room's "who reviews?" and feedback A ("what shall the human review?"): the human reviews the spec's acceptance criteria and the map from each criterion to its named test.
- [x] sad-review2-shows-one-slide-criterion-gate: `review2` shows, on one slide, the criterion gate, asked for by the CEO and quoted by Isaias: every acceptance criterion maps to at least one named test, and a missing mapping fails the build. It keeps the map from the previous criterion checkable.
- [x] happy-review2-states-implementation-details-claims-agent: `review2` states that Implementation Details are claims the agent wrote, which may be wrong, so no reviewer relies on them to judge the change. No gate checks the prose; only the tests behind the acceptance criteria count.
- [x] happy-review2-names-risk-tiers-whose-code: `review2` names the risk tiers whose code a human still reads line by line, for example security, data migrations and public API, and says that gates cover the rest.
- [x] happy-review2-answers-feedback-human-loop-twice: `review2` answers feedback A's "human in the loop twice": the review burden moves from the PR to the spec instead of doubling, and milestone slicing keeps each spec and each diff small enough to read.
- [x] happy-types2-puts-overdue-rule-type-laws2: `types2` puts the `--overdue` rule into a type, and `laws2` states laws over todos.
- [x] happy-new-lesson-product2-covers-who-writes: A new lesson `product2` covers who writes the spec: an interview session with the PO, and Jira sync through MCP as an open question. It uses Isaias' data-lake example, where one deliberately formatted file per data source generates the pipeline, and a path check flags files in unexpected places.
- [x] sad-spine-commands2-because-part-already-ran: Not in this spine: `commands2`, because Part 1 already ran the refine and implement loop; `verify2`, unfinished, a duplicate of `qualitygates1`, and citing a "rung six of the Context 1 ladder" that `context1` does not contain; `gates2`, whose content `recap2` and `review2` now hold; and the infrastructure-track drafts `observe2`, `drill2` and `recipe2`.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `BeyondCodeM5`.
- Slot 3 was planned for Isaias' design journey lessons. They belong to his v20 spec, so slot 3 runs the drafts `product2`, `types2` and `laws2` instead.
- `feature2` names `todo list --overdue` and lists three likely defects; the live run decides which one it finds.
- `types2`'s last slide sketches a sealed `Open` / `Done` todo, so `overdue` accepts open todos only. It says that the app still has `done: Boolean`.
- `review2`'s "Every criterion has a test" slide names the criterion gate as the next one to build: `spec-check` checks spec structure only.

## M6: Hardening, pacing and close (Status: PARTIALLY_DONE)

One participant said the group could not follow along while the trainers ran the demo. Part 2 gives them time, asks where they are, and keeps the last two promises.

**Acceptance Criteria:**

- [x] happy-sandbox2-sandbox-revisited-replaces-profile2-briefly: `sandbox2` ("Sandbox revisited") replaces `profile2`. It briefly revisits the supply-chain attacks of `plugin1` and adds two cited ones (`postmark-mcp`, Shai-Hulud).
- [x] happy-sandbox2-shows-attacks-got-cheaper-faster: `sandbox2` shows that attacks got cheaper and faster, each number cited: GTG-1002, where agents ran 80-90 % of the campaign (Anthropic), and Mandiant's mean time to exploit, from 63 days (2018-19) to 5 days (2023) to -7 days (M-Trends 2026).
- [x] sad-sandbox2-argues-why-command-runs-box: `sandbox2` argues why every command runs in the box: dependency code runs as you without any agent. The agent keeps its own box, as narrow as the task allows; you get a box too, wider if your work needs it.
- [x] happy-sandbox2-shows-nono-run-command-allow: `sandbox2` shows `nono run` for any command (`--allow`, `--block-net`, `--allow-domain`, `--dry-run`), `nono why` with real output, and `nono profile diff`, `--rollback` and `nono audit list`.
- [ ] happy-sandbox2-holds-one-slide-trainers-claude: `sandbox2` holds one slide each for the trainers' Claude profile proposal and Cursor proposal (a Cursor question from two participants). Both slides show now: "A Claude profile" holds only a TODO, and "Cursor" names two profiles, a shared instance with all project dirs and an isolated Cursor per project, plus a TODO for the profile files and the launch command (Q17).
- [x] happy-sandbox2-ends-sandbox-participants-box-commands: `sandbox2` ends with 🛠️ Sandbox 2: participants box their own commands, ask `nono why` about a denial and restore a file with `--rollback`.
- [x] happy-part-spine-exactly-three-block-lines: The Part 2 spine has exactly three `-- <block>` lines: one each for slots 1 and 2, and `Beyond Traditional Code` for slots 3 and 4, with the lessons from the Slots list above in order.
- [x] sad-spine-lesson-lines-bare-ids-minutes: The spine's lesson lines are bare ids without minutes. The budgets of the active lines, per the Slots list, add up to at most 45 min in slots 1 to 3 and 33 min in slot 4.
- [x] happy-spine-closing-slide-questions-follows-lifecycle2: The spine's closing slide "Questions?" follows `lifecycle2`. The trainers go through the uncovered topics live instead of listing them on a slide.
- [x] happy-lifecycle2-last-lesson-covers-one-topic: `lifecycle2` is the last lesson and covers one topic, the lifecycle: where the agent works today and where it goes next.
- [x] happy-sandbox2-names-three-things-agent-never: `sandbox2` names the three things an agent must never do (Outcomes row 4) and the payoff of skipping approvals inside the box, as its last theory slides before the exercise.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `HardeningM6`. The budget test reads the Slots list from this spec, so the minutes stay in one place.
- `profile2` became `sandbox2`: participants asked for more on the sandbox. It gained the speed of attacks, the case for boxing every command, three `nono` command slides, a live exercise, and two reserved slides. Q&A shrank from 24 to 17 min to pay for it.
- The never-do rules and the line on skipping approvals moved from `lifecycle2` to `sandbox2`, next to the `nono` slides they belong to; in `lifecycle2` they repeated the lesson just before it. `sandbox2`'s three never-do rules cite lines of the committed `nono.json`: `deny_credentials`, `deny_shell_history` and `"capability_elevation": false`.
- The GitOps slide moved from `lifecycle2` to `sandbox2`, after the never-do rules: after the lifecycle drawing it opened a topic nothing had led to, while next to `deny_credentials` it carries the same rule from the laptop to production.

## M7: Review fixes (Status: ✅ DONE)

A review of the finished draft on 2026-10-04 found seven defects. The third block did not deliver its name: Part 1 promised "the agent past code generation", and the block taught code, review and the sandbox. Part 2 ran as a lecture after slot 1. The `--overdue` example broke off after `types2`. the criterion gate, the point of `review2`, stayed a slide reading "not built yet". `feature2` had 15 min for a run that took over 15 min in Part 1, and no plan for a run without a wrong case. `product2` and `meta2` were thin. `sandbox2` repeated two attacks from `plugin1`. M7 fixes them and supersedes the criteria of M4 to M6 that it names.

**Acceptance Criteria:**

- [x] happy-third-block-trusting-generated-code-spine: ~~The third block is `Trusting Generated Code`; the spine's lessons comment says why. `lifecycle2` names the phases past code as the next step. This supersedes the block name in M6.~~ Superseded: every block carries its journey name from `CONCEPT.md`, so the third block is `Beyond Traditional Code` again, as in Part 1.
- [x] sad-sandbox2-follows-plugin1-local-team-names: `sandbox2` follows `plugin1` in `Local to Team`. It names s1ngularity and Clawsights only as a back-reference to Plugin 1 and adds the two attacks Plugin 1 does not show. This supersedes M5's slot 4.
- [x] happy-product2-meta2-merge-theory-lesson-spec2: `product2` and `meta2` merge into the theory lesson `spec2`, in slot 4 before `review2`. It builds on Part 1's "Who writes the spec" and keeps the PO interview, Jira over MCP in one stated direction, the data-lake example, "spec in, LGTM out" with milestone slicing, throwing a run away, and the scheduled rule review with `DESIGN.md` as a proposal. This supersedes M4's `meta2` and M5's `product2`. Q30 moves `spec2` to slot 1, right after `spec-driven2`.
- [x] happy-todo-list-overdue-runs-through-feature2: `todo list --overdue` runs through ~~`feature2`,~~ `types2`, `laws2` and `review2`. ~~`feature2` finds a wrong case.~~ `types2` states three wrong cases (Q31). `types2` puts the done check and the clock into the signature `overdue(open, today)`. `laws2` states laws over that signature. `review2` reads the milestone's criterion-to-test map.
- [x] sad-feature2-fallback-run-wrong-case-boundary: ~~`feature2` has a fallback for a run without a wrong case: the boundary test for a todo due today, and a search for `LocalDate.now()` in `todo/core`.~~ Superseded by Q31.
- [x] sad-review2-builds-criterion-gate-live-one: ~~`review2` builds the criterion gate live: one trainer prompt adds a recipe that fails when an acceptance criterion of the `--overdue` milestone names no existing test. This supersedes M5's "next one to build".~~ Superseded by Q31: the gate is a proposal on a slide.
- [x] happy-laws2-claims-what-participant-worktree-holds: `laws2` claims only what the participant's worktree holds after `just prepare quality-gates-4`: `munit-scalacheck` is in `build.sbt`, and no property suite exists.
- [x] happy-start-separates-first-clone-update-part: "Before we start" separates the first clone from the update after Part 1, and the title slide names Part 2's topics, as Part 1's does.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `ReviewFixesM7`, plus the updated block, lesson and image lists of M3 to M6.
- The Steckbriefs show no run measures (Q13): `presentation/bridge/steckbrief.md` dropped `{{MEASURES}}`, and `scripts/presentation-bridge` dropped `extract_measures`. `workshop/JOURNEY.md` keeps the measures.
- Moving `sandbox2` out of slot 4 freed the time for `spec2` and the criterion gate, so Q&A keeps its 17 min.

## M8: Second review fixes (Status: ✅ DONE)

A review of the deck on 2026-10-05 checked every slide against the repository. Five slides claimed what the repository does not hold. `plugin1` showed `my-plugin/commands/` as if it existed, with "2 files, 52 lines". `laws2` said no property suite exists, but `TodosPropertySuite.scala` arrives with `quality-gates-1`; M7's test only searched the `quality-gates-4` material folder. `spec-driven2` described a plan-and-subagents setup that `/implement` does not run. `spec2` ran a `reviewing-a-diff` subagent that exists nowhere. `spec-driven2` quoted superpowers' reader as "an agent with zero context", which its current `writing-plans` no longer says. M8 fixes them, sharpens the line between `spec-driven2` and `spec2`, and moves `sandbox2` to close `Local to Team`. It supersedes the criteria of M4 and M7 that it names.

**Acceptance Criteria:**

- [x] happy-plugin1-builds-my-plugin-live-claude: ~~`plugin1` builds `my-plugin` live from `.claude/skills/refine` and `.claude/skills/implement`: "2 skills, 92 lines". The marketplace is added from the participant's own fork.~~ Superseded by Q26: the "2 skills, 92 lines" table is cut.
- [x] happy-laws2-longer-claims-property-suite-exists: `laws2` no longer claims that no property suite exists. Its test prepares the stacked worktree with `just prepare quality-gates-4` instead of reading one material folder. This supersedes M7's `laws2` criterion.
- [x] edge-spec-driven2-covers-one-spec-tools: `spec-driven2` covers one spec: the tools, when to write a spec, the user reports, and how to review a spec and a plan. Its last slide recommends a spec with an optional plan for participants' own repositories and says that the workshop's `/implement` writes no plan.
- [x] happy-spec2-covers-people-time-po-interview: `spec2` covers the people and the time: the PO interview, the data-lake example, guessing at gaps, milestone slicing, throwing a run away and drift. Jira over MCP is a proposal in one direction: a merged spec pull request updates its ticket. The scheduled rule review names no subagent.
- [x] happy-share2-follows-plugin1-sandbox2-closes-local: `share2` follows `plugin1`, and `sandbox2` closes `Local to Team`. `share2` drops "Where a skill lives" and xkcd 1172; the question where a shared skill lives is one line on "Review a change like code". This supersedes M7's `sandbox2` placement and M4's table.
- [x] happy-review2-scopes-diff-size-code-human: `review2` scopes "Diff size" to code a human still reads, says that the quality gates and the criterion tests cover the rest, and its live prompt also changes the `implement` skill to name each criterion's test.
- [x] happy-subagents1-says-subagent-sees-claude-md: `subagents1` says a subagent sees `CLAUDE.md`. Slides about this repository name `CLAUDE.md`; general advice names `AGENTS.md`, and `plugin1`'s Cursor slide says how one symlink serves both.
- [x] happy-closing-questions-slide-one-column-per: The closing "Questions?" slide has one column per block, in the order taught: Basics, Non-Determinism to Determinism, Local to Team, Beyond Traditional Code.
- [x] happy-xkcd-1537-split-three-columns-three: xkcd 1537 is split into three columns; three dense `spec-driven2` slides use the `text-slide` class; a generated prompt never wraps inside a `just` invocation.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`. `prepared_worktree` runs `just prepare` in a temp dir with its own `XDG_RUNTIME_DIR` and auto-gc disabled. `budgets()` accepts `?` for an unbudgeted lesson.
- `scripts/presentation-bridge` keeps `just <recipe> --flags` as one token when it wraps a prompt. That also changes `lesson-refine4`.
- `🏝️` stays reserved for lessons from `workshop/JOURNEY.md`; `feature2` stays 💡 although the trainer runs it as a demo.
- The Steckbrief worktree trees stay as `presentation-bridge` generates them.

## M9: Ground rules, orientation and decompression (Status: ✅ DONE)

Feedback on Part 1 named three gaps. The room did not know the plan for the day or that it could interrupt. The room lost track of where it was. The room had no phase to decompress. Part 2 is the vehicle for these fixes; the Part 1 spine stays frozen (M2). Every new slide sentence is short and states one idea (Q25).

**Acceptance Criteria:**

- [x] happy-timetable-frames-day-part-grey: "Timetable" frames the day: Part 1 as one grey line ("you know it"), then today's four slots as stops on a rail, each with its purpose, a ☕ check-in and break between each two, and the icon legend below. Slot 4 promises architecture as code; the spine runs only `lifecycle2` there until the v20 lessons arrive (Q27).
- [x] happy-asking-questions-states-rules-ask: "Asking questions" states the rules: ask any time, speak up or write in the chat, interrupt us, stuck people get help from the second trainer, and each check-in answers the open questions. This supersedes the Zoom Q&A split of the Questions paragraph (Q23).
- [x] happy-every-block-divider-shows-part-agenda: Every block divider shows the part's agenda: done blocks and taught lessons pale, the current block green. The part's first divider names deck and part, which replaces the separate part slide (Q24).
- [x] happy-spine-line-break-emits-check-in: A spine line `~~ Break` emits a "Check-in" slide and a "Break" slide. The break slide shows only its title and a ☕; the divider after it shows the agenda. The Part 2 spine has three, after `subagents1`, `sandbox2` and `review2`.
- [x] happy-no-sentence-four-slides-exceeds-words: No sentence on these four slides exceeds 10 words.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`, class `OrientationM9`. They read the assembled `.build/deck-software-part2.md`.
- `presentation/.bin/build-deck` holds the check-in and break text. `BREAK_LINE_RE` rejects any `~~` line other than `~~ Break`, so a typo fails the build instead of dropping a break.
- The agenda change lives in `build-deck`, shared by both spines. A rebuilt Part 1 deck therefore also shows the agenda on its dividers; its spine text stays as delivered.

## M10: The timeline of 2026-10-07 (Status: ✅ DONE)

The trainers rearranged Part 2 in a file `timeline`: journeys stay as in `CONCEPT.md`, but slots now cut across them: `review2` moves to slot 1, `mcp1` closes slot 1, and the architecture lessons get the end of slot 2 and the start of slot 3. M10 applies it to the spine, the Timetable, the closing agenda and the Slots list (Q32). It supersedes the slot placement of M5, M6, M7 and M9 that it names.

**Acceptance Criteria:**

- [x] happy-spine-lists-break-after-mcp1-architecture: The spine lists, with `~~ Break` after `mcp1`, after the architecture placeholder and after `lesson-qualitygates4`: `-- Non-Determinism to Determinism` with `recap2`, `spec-driven2`, `review2`, `subagents1`; `-- Local to Team` with `mcp1`, `plugin1`, `share2`, `sandbox2`; `-- Beyond Traditional Code` with `lifecycle2`, `lesson-qualitygates4`, `types2`, `laws2`.
- [x] happy-architecture-lessons-appear-commented-spine: The architecture lessons appear as commented spine lines, one in slot 2 after `lifecycle2` (micro: code modules; macro: Backstage system model) and one in slot 3 before `lesson-qualitygates4`, each naming the `architecture` branch.
- [x] happy-spec2-merged-whole-into-spec-driven2: `spec2` is merged whole into `spec-driven2`: "Interview with the PO" follows "Spec and plan", and "Structure as spec", "Spec in, LGTM out" and "Scheduled rule review" close the lesson. The file `spec2.md` is gone. The PO interview names MCP as coming later in the same slot. `spec-driven2` refers to Part 1 topics by name ("variance", "spec cost") instead of by lesson title, and joins the Part 2 lesson checks; a two-column slide may hold four bullets per column, and a `text-slide` may hold lines over 100 characters. To pass the checks, "How to review a spec" folds its first two steps into one and drops "not the chat", and "Our pick" shortens its plan line.
- [x] happy-lesson-qualitygates3-leaves-spine-prepare: `lesson-qualitygates3` leaves the spine; `just prepare quality-gates-4` still stacks its material.
- [x] happy-review2-states-criterion-v5-m1-ac3: `review2` states its criterion `v5.M1.AC3` without pointing to Types 2. `types2`'s table points back to Review 2 for the third wrong case.
- [x] happy-timetable-four-stops-name-what-each: The Timetable's four stops name what each slot holds: slot 1 ends with MCP, slot 2 ends with lifecycle and architecture as code, slot 3 holds architecture continued and the redundancy gate, slot 4 types, laws and the questions.
- [x] happy-closing-agenda-lists-part-pairs-new: The closing agenda lists Part 2's pairs in the new order: "Spec, tests, gate" moves to Non-Determinism to Determinism; "Lifecycle" and "Redundancy gate" open Beyond Traditional Code, before "Type" and "Law".
- [x] happy-slots-list-holds-budgets-q32-active: The Slots list holds the budgets of Q32; the budgets of the active lines add up to at most 45 min in slots 1 to 3 and 20 min in slot 4.

**Implementation Details:**

- Tests: `tests/v19_part2_deck_test.py`. `budgets()` now returns the slots in order, and `slots()` cuts the spine at its `~~ Break` lines, so the budget test compares slot with slot rather than block with slot.
- The architecture placeholders are comments because `build-deck --lint` fails on a lesson id without a file.
- `types2`'s pointer reads "(Review 2, earlier today)": the slides name no slot or clock time (Q22).

## Decided

- Q6: Outcomes row 2 (a self-written skill and `AGENTS.md`) is dropped from Part 2 and recorded as a deviation from `CONCEPT.md`.
- Q8: `feature2` demos `todo list --overdue`, the open todos whose `DueDate` lies before today. The trainer writes its spec live with `/refine`, because no milestone in `app/docs/specs` is `PENDING` after `just prepare quality-gates-4`.
- Q9: Part 2 runs no live exercise beyond the follow-along demos, except `sandbox2`'s. `plugin1` therefore drops its 🛠️ section, in both decks.
- Q11: The third block is renamed `Trusting Generated Code`, and `sandbox2` moves to `Local to Team` right after `plugin1` (M7).
- Q12: `product2` and `meta2` merge into `spec2`; `feature2` gets 25 min and `review2` builds the criterion gate live (M7).
- Q13: Shared lesson files may change for both decks; only the Part 1 spine stays frozen (M2). The Steckbriefs drop the run measures, and the deck carries no speaker notes.
- Q14: The comics stay as they are.
- Q15: Times are open while the content settles; `spec-driven2` carries no budget yet (M8).
- Q16: `spec-driven2` and `spec2` stay separate lessons with a sharper split; `spec2` stays in slot 4 (M8).
- Q17: `sandbox2`'s two proposal slides show with a visible TODO instead of hiding in a comment. Part 1 promised them on the recording, and a TODO on screen is harder to forget than a comment.
- Q18: `share2` gains "A skill served over MCP?", for the room question on serving skills centrally: one table compares an MCP server with a plugin marketplace, and a marketplace without `version` gives "always latest" through a reviewed pull request.
- Q19: `lifecycle2` gains "GitOps" after "The lifecycle, named": the agent reaches operations without production credentials. Files hold knowledge and desired state, a reconciler converges the real world, and the agent only reads through the endpoints the reconciler writes through.
- Q20: `review2` breaks the code-quality argument up, from the trainers' thread. "Put the process in the repo": a process in the repository reaches every agent, and every caught signal is a proposal for a rule, a skill or a gate. "Diffs by project stage": early stage moves fast, maintenance asks for minimal changes, a hard feature splits into a PR that makes the change easy and a PR with the easy change (Kent Beck). "The amount stays": gates shrink the share a human reads, never a big feature's diff, and let one final review replace a review per iteration.
- Q21: `review2` gains "Addressable criteria", Isaias' proposal: each criterion gets an id such as `v4.M2.AC1`, a ticket like `JIRA-123` may replace the spec version, and the criterion gate becomes a grep. The live gate stays as it is, because the workshop's specs carry no ids. His compile-time date literals stay out until he shares the code.
- Q22: The slides show the order of the day without clock times or durations. The trainers fear a time on a slide that the day cannot keep, and they announce times live.
- Q23: Questions go live, by voice or in the chat, and interrupting is welcome. Check-ins between slots collect what is still open. Zoom's upvoted Q&A is dropped, because it made questions wait for slot 4.
- Q24: Orientation is the agenda on every block divider, not a breadcrumb on every slide: one change in `build-deck`, no extra JavaScript.
- Q25: Slide sentences must be clear and distinct (Descartes): short, concrete and one idea each. M9 applies this to the slides it adds.
- Q26: A pass over all slides cuts 21 of them, to leave room for theory and one small exercise. Cut: the two TODO slides in `sandbox2` (Claude profile, Cursor) and its "Compare, undo, audit"; `feature2`'s trainer fallback; `spec-driven2`'s two user-report slides, "How to review a plan" and the CommitStrip comic, their numbers kept on one "What users report" slide with sources; `plugin1`'s `plugin.json`, "What can be inside", Cursor, sharing-costs and public-plugin slides; `share2`'s MCP-versus-marketplace table and "What to commit"; `review2`'s "Put the process in the repo" and its three diff-size slides. `sandbox2`'s "Two more supply-chain attacks" is cut too: Shai-Hulud moves to "Box yourself too", where it shows why you box yourself. This supersedes Q17, Q18 and Q20.
- Q27: Slot 4 makes room for architecture as code. `spec2` is removed: its PO interview moves into `spec-driven2`, after "Spec and plan", because the spec is written with the PO; "Structure as spec", "Spec in, LGTM out" and "Scheduled rule review" are cut. `review2` moves to the end of slot 3 and keeps the review cascade, the unit-tests comic, "Every criterion has a test" and the live criterion gate; "Mountains of code", "Addressable criteria", the AI-assistant comic, "Code a human still reads" and "One review, on the spec" are cut. `lifecycle2` opens slot 4 as the bridge to the architecture lessons. Slot 3's budgets shrink to fit 45 min; they are estimates, not measured. This supersedes Q12 and Q21.
- Q28: Slot 1 motivates the spec before it compares tools. `recap2` ends on the `comm-is-hard` drawing, titled "Still hard: communication". `spec-driven2` opens with "Why a spec": the agent guesses each gap differently each run (Variance 1), the PO and the engineer each know half, the spec closes the gaps before code, and reviewing it costs minutes against a day (Spec 1). Then come when to write one, spec and plan, the PO interview, and only then the three tools. `recap2` has three recap sub-slides plus the drawing; this supersedes M1's limit of three sub-slides.
- Q29: Local to Team gets a small team exercise. `plugin1` ends with 🛠️ Plugin 1: package `refine` and `implement` as `my-plugin`, validate it, load it with `--plugin-dir`, and find the line that works only in this repository (`scripts/spec-check`), which leads into Share 2. "Build `my-plugin` now" becomes the theory slide "A plugin, in files". The 🛠️ Sandbox 2 exercise stays. Slot 2's budgets move to make room; they are estimates, not measured.
- Q30: Q26 and Q27 cut too much: slides that answered room questions, the feedback or a Part 1 promise. They come back: `share2`'s MCP-versus-marketplace table and "What to commit"; `spec2` whole, now in slot 1 right after `spec-driven2`, with the PO interview back in it; `review2`'s "Put the process in the repo", "Addressable criteria", "Code a human still reads", "Diff size", "Diffs by project stage" and "The amount stays"; `plugin1`'s `plugin.json`, "What can be inside", "The same files in Cursor" and "Installing a public plugin"; `sandbox2`'s "Compare, undo, audit", its two TODO proposal slides and the exercise's `profile diff` and `--rollback` steps; `feature2`'s fallback. "What users report" regains the plain-prompting comparison and Perez's fix. Still cut: the two user-report slides, "How to review a plan", the CommitStrip and "Mountains of code" comics, "What sharing costs" and postmark-mcp. New: `share2`'s "Why sharing a skill is hard" and `lifecycle2`'s "The agent past the code". Slides that lacked context now name what they rely on: superpowers, spec-kit, Kiro and Böckeler at first use; MCP in the PO interview as coming after the break; the fork when publishing; `just simulate` and `just judge`; the question "is the human in the loop twice?"; the `reviewing-a-diff` subagent in the cascade.
- Q31: Slot 3 is theory only; it builds nothing live. `feature2` is cut: its loop repeated Part 1's refine and implement demos, its wrong case depended on the run, and it had no exercise. `types2` opens the block with xkcd 1513 and "One rule, three wrong cases": plausible code for `todo list --overdue` lists a done todo, a todo due today, or a todo without a due date, and each case is pinned by one lesson: a type (`types2`), the boundary law (`laws2`), a test per criterion (`review2`). `review2` drops "Build the gate live" and folds "Addressable criteria" into "Every criterion has a test", whose example criterion `v5.M1.AC3` is the third wrong case and whose gate is a proposal. Outcomes row 3 becomes a deviation from `CONCEPT.md`. This supersedes Q8, Q12's `feature2` and live-gate parts, and Q21's live gate.
- Q32: The trainers' timeline of 2026-10-07 rearranges Part 2 (M10). Journeys keep their lessons: Non-Determinism to Determinism holds recap, spec-driven (the big picture: why, and which tools exist), review (human and machine) and subagents; Local to Team holds MCP, plugin, share and sandbox (with the Claude and Cursor profiles as its details); Beyond Traditional Code holds lifecycle, architecture (micro and macro), quality gates, types and laws. Slots cut across them: slot 1 runs recap to MCP; slot 2 runs plugin, share and a 20 min sandbox in about 30 min, then lifecycle and architecture; slot 3 continues architecture and runs Quality Gates 4; slot 4 runs types and laws in 20 min and leaves 30 min for questions. `spec2` merges into `spec-driven2`; `lesson-qualitygates3` leaves the spine. The `--overdue` example keeps only the minimal fix: `review2` states its criterion alone. Architecture comes from the `architecture` branch. This supersedes Q27's slot 4, Q30's `spec2` placement and Q31's slot 3.

## Non-goals

- Fixing the Mac failure on `just prepare refine-4` (a participant) or the presenter's terminal font size (a participant). These are repository and presenting issues, not deck content.
- Any change to the Part 1 spine (M2).
- The infrastructure-track deck.
- Isaias' design journey lessons on mermaid, architecture and backstage, and the journey-selection decision (Q10). Both belong to his v20 spec.
- Scheduling the Zoom call (Q5). Since Q23 the deck needs only the Zoom chat, not Zoom's meeting Q&A.
- Exporting `docs/drawings/hitl-options.excalidraw`.
