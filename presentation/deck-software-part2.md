---
title: Agentic Engineering Workshop, software track, Part 2
# A slide break needs a blank line on both sides. reveal-md splits before it
# parses Markdown, so its default splits code blocks at a frontmatter `---`.
separator: '\r?\n\r?\n---\r?\n\r?\n'
verticalSeparator: '\r?\n\r?\n----\r?\n\r?\n'
---

<!-- .slide: class="title-slide" -->

<div class="title-container">
  <div class="logos">
    <img src="assets/images/Logo B.svg" alt="HIVEMIND" class="logo-hivemind">
  </div>
  <h1 class="title">Agentic Engineering</h1>
  <span class="subtitle">Software Track, Part 2: Specs, Gates, Plugins, Types, Architecture</span>
  <span class="meta">HIVEMIND · half-day 2 of 2 · online</span>
</div>

---

## Before we start

New here:

```sh
git clone https://github.com/HivemindTechnologies/agentic-engineering-workshop-software
cd agentic-engineering-workshop-software
```

Back from Part 1, in your clone:

```sh
git pull
```

Then, both:

```sh
nix develop
just
```

---

## Timetable

<div class="timetable">
<p class="tt-known">Part 1, you know it: Basics · Non-Determinism to Determinism · Local to Team</p>
<p class="tt-today">Part 2, today</p>
<ol class="tt-rail">
<li class="tt-stop"><b>Non-Determinism to Determinism / Local to Team</b><span>Zoom out of Part 1 · why spec-driven · what the human reviews · subagents · MCP</span></li>
<li class="tt-break">☕ check-in, break</li>
<li class="tt-stop"><b>Local to Team / Beyond Traditional Code</b><span>Package and share a plugin · box your own commands · lifecycle · architecture as code</span></li>
<li class="tt-break">☕ check-in, break</li>
<li class="tt-stop"><b>Beyond Traditional Code</b><span>Architecture as code, continued · a redundancy gate</span></li>
<li class="tt-break">☕ check-in, break</li>
<li class="tt-stop"><b>Beyond Traditional Code</b><span>Pin a rule with a type and a law · your questions</span></li>
</ol>
<p class="tt-legend">💡 theory · 🏝️ we show it, follow along if you like · 🛠️ you do it</p>
</div>

---

## Asking questions

- Ask any time.
- Speak up, or write in the chat.
- Interrupt us.
- At each check-in we answer the open questions.

<!-- @include(path=snippets/v24-compose-marker.md) -->

<!-- lessons: the menu, in order. `== <title>` opens a part (one half-day),
     `-- <title>` a block inside it, with its own divider slide.
     `~~ Break` ends a slot with a check-in and a break slide.
     Every other line is one lesson id.
     Comment a line (leading #) to skip it.
     Budgets live in docs/specs/SPEC.v19-software-part2-deck.md (Slots).
     Each block carries its journey's name from CONCEPT.md, as in Part 1,
     so attendees see each journey continue rather than a new topic.
     Blocks follow the journeys, breaks follow the slots, so a break may
     fall inside a block: mcp1 opens Local to Team at the end of slot 1,
     lifecycle2 opens Beyond Traditional Code in slot 2 (Q32).
     architecture1 / architecture2b: Backstage system model (v20 M5a–c
     assets — core diagram, full model, SYSTEM-MODEL.md).
     lesson-architecture1: ELFRIDE catalog Steckbrief (journey architecture-1).
== Part 2
-- Non-Determinism to Determinism
recap2
spec-driven2
review2
subagents1
-- Local to Team
mcp1
~~ Break
plugin1
share2
sandbox2
-- Beyond Traditional Code
lifecycle2
architecture1
lesson-architecture1
~~ Break
architecture2b
lesson-qualitygates4
~~ Break
types2
laws2
-->

---

## Questions?

<div class="agenda journeys four-full">
<div class="agenda-col"><p class="agenda-block">Basics</p><ul>
<li><s>Model</s> Harness</li>
<li><s>Approve</s> Sandbox</li>
</ul></div>
<div class="agenda-col"><p class="agenda-block">Non-Determinism to Determinism</p><ul>
<li><s>Short prompt</s> Interview</li>
<li><s>Weights</s> Context</li>
<li><s>Habit</s> Skill</li>
<li><s>Vague request</s> Plan</li>
<li><s>Chat</s> File</li>
<li><s>One window</s> Two</li>
<li><s>Free-form spec</s> Spec check</li>
<li><s>One kind of spec</s> Spec and plan</li>
<li><s>Engineer alone</s> PO interview</li>
<li><s>Every line</s> Spec, tests, gate</li>
<li><s>Cluttered context</s> Subagent</li>
</ul></div>
<div class="agenda-col"><p class="agenda-block">Local to Team</p><ul>
<li><s>Copy-paste</s> MCP</li>
<li><s>One laptop</s> Team</li>
<li><s>Unreviewed skill</s> Skill as code</li>
<li><s>Boxed agent</s> Boxed you</li>
</ul></div>
<div class="agenda-col"><p class="agenda-block">Beyond Traditional Code</p><ul>
<li><s>Magic</s> Lifecycle</li>
<li><s>Duplication</s> Redundancy gate</li>
<li><s>Review comment</s> Type</li>
<li><s>Example</s> Law</li>
</ul></div>
</div>
