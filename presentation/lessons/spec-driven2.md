# 💡 Spec-Driven

**Spec-Driven Development in practice.** `/refine` (ours), superpowers (a public skill plugin), spec-kit (GitHub's toolkit) and OpenSpec all call themselves spec-driven. Why write a spec at all, when does it pay off, and how does it stay in line with the code?

----

## Why a spec

**A spec is a written agreement** between PO and engineer, like the criteria on a ticket.

- **Intent:** what was wanted, and why
- **Unspecified:** whatever it does not say was never agreed, so it is still open
- Without a spec, the agent guesses each gap, differently each run
- Agreeing on paper is cheaper than disagreeing in code

----

## Specs are not new

**We always had specs**, spread over many places:

- A Jira ticket
- A Slack thread
- A talk in a meeting

**A standard structure is not new either:** remember Jira ticket templates?

**What is new:**

- The spec lives in the repo, next to the code
- Processes and tools work on it

----

## Minimise the Rest

<img src="assets/images/hitl.svg" alt="Human-in-the-loop loop: human intent, agent work, review, and the next iteration" class="drawing">

----

## Review only once

<img src="assets/images/hitl-final-iteration.svg" alt="Human-in-the-loop after many iterations: the loop tightens into a working refine and implement cycle" class="drawing">

----

## A spec

One milestone from the todo app's `SPEC.v1`, written by `/refine`:

```text
## M6: Updates (Status: IMPLEMENTED)

- [x] `todo done <id>` on an already-done todo is an idempotent no-op that still exits 0.
- [x] `todo edit <id> "<title>"` replaces that todo's title under the same non-empty validation as `add`, and persists the change.
- [x] `todo remove <id>` deletes that todo; a subsequent `todo list` no longer shows it.
```

Each criterion can fail a test.

----

## Spec or no spec?

<img src="assets/images/monkeyuser-232-specs-vs-no-specs.png" alt="with specs, a pyramid built block by block from a blueprint; without specs, one sculptor carves a whole mountain" class="comic">

<p class="credit">MonkeyUser · "Specs VS No Specs" · monkeyuser.com/2021/specs-vs-no-specs</p>

**Which of your last tickets needed a spec?**

----

## When to write a spec

<div class="two-column">
<div class="column">

**Use it**

- A feature that changes the design
- The intent matters: what, when and why
- A later step checks against the intent, e.g. an agent review
- Two or more people must agree

</div>
<div class="column">

**Skip it**

- Typo, rename, version bump
- A bug: the failing test is the spec
- A spike you throw away
- A refactor: the existing tests are the spec

</div>
</div>

----

## Spec and plan

<div class="two-column">
<div class="column">

**Spec:** what and why

- Written with the PO
- Each criterion can fail a test
- A human reads every line
- Kept and updated with the code

</div>
<div class="column">

**Plan:** how (proposal)

- Written by the agent, for the agent
- Exact files, signatures, tests
- A human skims it
- Done once the code is merged

</div>
</div>

----

## Interview with the PO

<img src="assets/images/monkeyuser-just-a-button.png" alt="the PO points at one small button on top of a huge machine: should be like half a day, max, right?" class="comic">

<p class="credit">MonkeyUser · "Just a Button" · monkeyuser.com/2025/button</p>

**What would you ask the PO before writing the spec?**

----

## Four spec tools

**Two dials: how much you read before the code, and what stays after the merge.**

For one feature-sized change:

| | You read | After merge |
| --- | --- | --- |
| `/refine` (ours) | 1 spec | the spec, one file per version |
| superpowers | spec, plan | both, as dated files |
| spec-kit | spec, plan, tasks and 4 more files | a folder per feature |
| OpenSpec | proposal, spec delta, tasks | the delta, merged into one living spec |

----

<!-- .slide: class="text-slide" -->

## What users report

Four single cases, one point each:

1. Settling intent before code pays off: the spec fixed per-host cooldowns before any code; changing that later would have meant a refactor ([Builder.io](https://www.builder.io/blog/claude-code-superpowers-plugin), vendor blog)
2. Heavy workflows cost more than they return: 2,577 lines of markdown for 689 lines of code, 3.5 h of review ([Scott Logic](https://blog.scottlogic.com/2025/11/26/putting-spec-kit-through-its-paces-radical-idea-or-reinvented-waterfall.html))
3. One workflow does not fit every size: Kiro turned a small bug into 16 acceptance criteria ([Böckeler](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html))
4. Specs written per change go unread: 94 spec folders, never reopened ([Perez](https://www.alfredo-perez.dev/blog/2026-08-31-i-wrote-238-specs-and-never-read-one-again), tool author)

----

## Our pick: `/refine`

**A short, readable spec always helps: it records your intent in docs you own, whatever tool writes it.**

- **We control it:** `/refine` is our own markdown command; we read it and change it
- **We use it:** the spec is committed and kept, one file per version
- **`/implement`** then goes criterion, test, code
- **Superpowers on top:** its `writing-plans` skill can plan from our spec

----

## Proposal: plan first

**Not yet in our setup:** `/implement` plans first, then works through the plan.

- A lighter model can implement a detailed plan: `opusplan` plans with Opus, implements with Sonnet
- Every plan task names its criterion
- After merge, the team deletes or keeps the plan; git history has it either way

----

## Proposal: one living design

**Not yet in our setup:** the specs converge into one file that stays true.

- `DESIGN.md` describes the system as it is now
- Each change is a small diff to `DESIGN.md`, reviewed with the code
- A scheduled review lists where code, `WOW.md` and `DESIGN.md` disagree
- A human decides each case: fix the code, or fix the rule

----

## "Spec in, LGTM out"?

<img src="assets/images/monkeyuser-255-effort-shift.png" alt="With AI replacing all developers we might be required to write fully defined specs" class="comic">

<p class="credit">MonkeyUser · "Effort Shift" · monkeyuser.com</p>

**Who writes a fully defined spec?**
