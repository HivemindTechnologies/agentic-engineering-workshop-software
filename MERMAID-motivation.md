For mermaid diagrams I need a skill for Claude to make sure a specific style is picked. I want to focus on data flow diagrams or dependency graphs, do not mix. Another important criteria is to keep the diagram simple, subgraphs should not be used when simple grouping or nesting are their only purposes. We should favor HTML</br> Multiline node texts instead and add prefix or postfix or newlines with the metadata on the grouping or tech nesting association e.g. kafka topics don't need to go in a subgraph. This would be a particularly wrong usage for subgraphs because services communicating over the topics would not necessarily belong to the kafka grouping subgraph and produce a lot of auto routing noise going into the kafka grouping box and out of it for a simple service. If the slice were targeting a medallion architecture layer it might make sense to do so because linear subgraphs wouldn't be disturbed by the subgraphs. Other important distinction is color and styles. Coloring is difficult because you never know if the diagram is rendered in light or dark mode. This can provoke all kinds of readability issues. Coloring should not be touched, but stroke dashing, stroke widths are effective and theme portable ways to introduce grouping visually. Shape of the used nodes. E g in a dfd for services we usually see them talk to each other over something persistent, e. G. Topic, S3 bucket, DB table... So we can live with 2 shapes one for services and one other services like rectangle and rounded rectangle for persistent parts





Before I write the SKILL.md, a few points to settle. I've proposed a default for each so you can just confirm or correct.

**Rules I'd encode as you stated them**

- Each diagram is either a DFD or a dependency graph, never both.
- Subgraphs are only for pipeline stages, not for grouping. A crisp test: a subgraph is allowed only if every edge crossing its boundary goes in the same direction, as with medallion layers (bronze → silver → gold). Kafka, "all DB tables", or a team's services all fail that test.
- Grouping and tech go into the node label as an extra line, e.g. `orders<br/>«kafka topic»`.
- No colors: no `fill`, `color`, or themed `stroke` colors. Only `stroke-width` and `stroke-dasharray`, applied via `classDef`, so theme colors are kept.
- Two shapes: `[service]` for services and `(store)` for persistent things (topic, bucket, table).

Small catch: the line break is `<br/>` (or `<br>`), not `</br>`. Some renderers reject `</br>`, so I'd hardcode the right form in the skill.

**Open points, with my proposed defaults**

1. **What strokes mean.** Thick border for the slice in focus, dashed border for external or not-owned parts, normal for everything else. There's no third meaning, because with no color the reader can only tell about two variations apart.
2. **Edge semantics in a DFD.** A solid arrow means data written to or read from a store. A dashed arrow (`-.->`) means a direct synchronous call between services, which should be the exception. Edge labels give the payload or event type only when it isn't obvious from the node names.
3. **Direction.** `LR` for DFDs, since data flows left to right. `TB` for dependency graphs, with foundation modules at the bottom and arrows meaning "depends on".
4. **Dependency graphs.** Rectangles for your own modules and rounded rectangles for third-party libraries, reusing the two-shape rule. Dashed edges for test or provided scope.
5. **Size limit.** Your usual preference is 3–4 boxes, but a DFD slice often needs more. My proposal is a soft cap of about 8–10 nodes; beyond that, the skill tells Claude to split into slices rather than compress.

Which of these do you want to change? And should the skill also contain a short anti-pattern example (the Kafka subgraph case), or rules only?
