# 💡 Review

**Find the balance per repository.** No split of quality gates, agent review and human review fits every repository.

----

## Review once

Do not watch every agent step.

- **Before:** agree on the spec with the PO
- **During:** quality gates check every commit
- **After:** a human reviews the result once

----

## Put the process in the repo

**A prompt reaches one agent once. A file in the repo reaches every agent, every time.**

- **In a prompt:** "run the tests, then update the docs", typed anew for each task, sometimes forgotten
- **In the repo:** the same steps written once, as a skill or a command
- **A defect a reviewer catches:** write it into a rule, a skill or a gate, so nobody has to catch it again

----

## Who reviews what?

| Reviewer | Judges | Authority |
| --- | --- | --- |
| **Quality gates** | what a machine can verify | block the merge |
| **Agent review** | prose rules, e.g. `WOW.md` | comments |
| **Human** | the spec, its intent, the risky code | owns the merge |

**How much effort each row gets depends on the project:** how likely a failure is, what a failure costs, how mature the code is, how many users it serves.

----

## How to review a spec

Review the committed file.

1. Check the goal in the title
2. Go through the milestones
3. Each acceptance criterion: testable, serves the goal
4. Ask what it will **not** do; challenge it

----

## All tests passed?

<img src="assets/images/monkeyuser-248-unit-tests.png" alt="a broken car pulled by a donkey, every part marked PASSED: so you assumed that this is the correct behavior" class="comic">

<p class="credit">MonkeyUser · "Unit Tests" · monkeyuser.com/2022/unit-tests</p>

**Who decided what the tests check?**

----

## Proposal: test each criterion

An example:

```text
- [ ] v5.M1.AC3 a todo without a due date is never overdue
test("v5.M1.AC3: a todo without a due date is never overdue")
```

- Each criterion gets an id: spec version or ticket (`JIRA-123`), milestone, criterion
- A grep gate fails the build when an id has no test

----

## What does it do?

<img src="assets/images/monkeyuser-266-ai-assistant.png" alt="I built it in two days using Copilot. What does it do? I don't know" class="comic">

<p class="credit">MonkeyUser · "AI Assistant" · monkeyuser.com/2023/ai-assistant</p>

**Which code would you still read line by line?**

----

## Diff size

An agent writes 1000 lines in minutes; you still review at most 400 per session.

- Study: keep reviews under 200 lines, at most 400; larger reviews miss defects<br>
  [SmartBear/Cisco, 2006](https://static0.smartbear.co/support/media/resources/cc/book/code-review-cisco-case-study.pdf)
- Recommendation: about 100 lines per change is fine, 1000 is usually too large<br>
  [Google Engineering Practices](https://google.github.io/eng-practices/review/developer/small-cls.html)

----

<!-- .slide: class="quote-slide" -->

> For each desired change, make the change easy (warning: this may be hard), then make the easy change.

<p class="quote-author"><a href="https://x.com/KentBeck/status/250733358307500032">Kent Beck, 2012</a></p>
