# Review requests

Give a fresh reviewer the current material and a version they can reproduce (F15). Prepare the request after implementation and verification for New feature and New project delivery.

## Required fields

- State **Task goal** (the problem and expected outcome). **Actual delivery scope** lists shipped entry points, behaviors, affected callers, and expected load. Point deferred work to To do in the [task record](task-record.md).
- **Confirmed specification or project decisions** links only active confirmed material and its human replies. Link applicable [behavior scenarios](behavior-scenarios.md) and state the actual delivery scope they cover.
- **Material version** lists each linked document and its version at review start using the format `- [Name](path), v1`.
- **Change version** identifies immutable, reproducible content: an authorized commit SHA (under C8) or an uncommitted worktree diff/patch hash (for example `worktree-diff:<sha256-prefix>@<head-sha>`). Never use mutable placeholders such as `latest`, `HEAD`, `main`, or `current`.
- **Verification evidence** links [verification results](verification-and-delivery.md) with runnable commands and output matching the reviewed version and scenarios. Exclude superseded drafts and the implementer's self-assessment.
- When the host cannot automatically launch a fresh read-only review context, assemble a clean review bundle from these fields for a human-opened independent session and keep status `Pending review` until an independent outcome returns.

## Minimal example

```text
Task goal = Give Lin ready-to-send reminder text one day before an unpaid balance is due.
Actual delivery scope = Read the client CSV and generate reminder text, including skipping blank/whitespace emails; live sending is deferred to Task 3.
Confirmed specification or project decisions = [Specification increment](specification.md) and [Lin's approval](confirmations/feature.md#Q1)
Applicable behavior scenarios = [Behavior scenarios](scenarios.md) (S1–S4)
Change version = worktree-diff:9c4e1a2b3d4f@a1b2c3d
Verification evidence = [Verification](delivery.md)

## Material version

- [Specification increment](specification.md), v1
- [Behavior scenarios](scenarios.md), v1

Recheck request (appended after fixing review finding P1)
Change version = worktree-diff:7e8f9a0b1c2d@a1b2c3d
Actual delivery scope = Same as initial request, plus trimming whitespace-only emails (see P1). Please recheck empty and whitespace-only email cases.
Verification evidence = [Updated verification](delivery.md)
```

## Checks

- F15 [Script] checks Actual delivery scope, confirmed material links, material versions, a non-mutable Change version, verification evidence links, and literal agreement with the delivery record. [Review] verifies sufficiency and that independent review and recheck actually covered the delivered version.

## Common mistakes

- Include a deferred entry point in actual delivery scope. (Scenario 26)
- Mix approved specifications with withdrawn drafts. (Scenario 27)
- Use “latest” in place of a reproducible change version. (Scenario 28)
- Supply a screenshot without the rerun command or applicable scenario. (Scenario 29)
