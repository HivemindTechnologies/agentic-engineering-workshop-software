---
name: implement
description: Implement one milestone from a spec in docs/specs. Map each acceptance criterion to a test, then run scripts/spec-check. Mark the milestone done only after the user confirms.
---

# /implement — Implement Milestone

Follow the spec-driven development workflow.

## Workflow

1. **Select Milestone**: Identify which milestone (e.g. `v4.M1a`) to implement from the active spec file
2. **Review Acceptance Criteria**: Read all acceptance criteria for the milestone carefully. Run `scripts/tocmd --lines` on the active spec to locate the milestone heading. Optionally `scripts/spec-acs <spec>` to list `AC1`… and slugs.
3. **Map AC → tests**: Add unit tests (preferred) and/or fixture-based integration tests that document each AC (no live network in CI). Each AC needs **at least one** linked test (may be several); do **not require 1:1**. Put a fully-qualified AC id (FQ) in each test’s description so failure logs and `scripts/ac-bridge find` can see it — see SPEC.v26 **Reference: Description convention and tooling**.
4. **Implement**: Write code following TDD principles and project rules
5. **Verify Acceptance Criteria**:
   - Check each acceptance criterion via those tests and/or automated scripts
   - Run the relevant test suites
   - Ensure all criteria are met
   - Set a criterion's box to `- [x]` only after that criterion's test passes, and leave `- [ ]` otherwise.
6. **Document Implementation Details and How to test**: Add headingless **Implementation Details:** then **How to test:** (no `###`, no `M<N>:`). Headless subsections stay in this order: criteria, then details, then how to test (optional), each label alone on its line; details never before criteria; how to test last when present. Write both together after the boxes are set. How to test is optional in `scripts/spec-check` but usual for `/implement`: put at least one shell command, or when commands are a poor fit (UI, coarse milestones) an informal sequence of steps, or both — keep it short.
7. **Show how to try it**: Before asking the user to mark the milestone done, end the reply with one short block per milestone just implemented that points at the spec’s **How to test:** (or repeats its commands/steps). Name the milestone as `v<N>.M<id>`. Do not mark the milestone done.
8. **User Confirmation**: Only when the user explicitly confirms the milestone is complete, mark it as done
9. **Mark as Done**: Update the leaf heading to `(Status: ✅ DONE)` — **ONLY after user explicitly confirms completion**

## Important Rules

- **Never mark a milestone as done without explicit user confirmation**
- The user must say "done", "complete", "milestone is done", or similar explicit confirmation
- Do not assume completion based on code implementation alone
- All acceptance criteria must be verified before requesting user confirmation
- Use TDD: write tests first, then implement
- Follow all project rules (pure FP, DDD, typeclasses, etc.)
- Create commits regularly using conventional commit format
- Run `scripts/spec-check` on the spec file after editing it

## Example

After implementing M1 and verifying all acceptance criteria, ask:
"All acceptance criteria for M1 have been verified. Please confirm if M1 is complete, and I will mark it as done in the spec file."

Only after the user confirms should you update:

```markdown
### M1a: First route (Status: ✅ DONE)
```
