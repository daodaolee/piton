# Task records

Create the source record in `piton/tasks/<id>.md` and index it in [status](status-overview.md) (F9). Update it at changes in tier, gate, review, or verification (F10).

## Required fields

- **Task ID**, **Current status**, **Effective material versions**, and **Pending decisions** go near the top. Retain superseded links marked Void and describe still applicable parts. Link unanswered questions directly in the [confirmation record](confirmation-request-and-response.md).
- **Tier and rationale** follows [F1–F3](tier-rationale-and-reassessment.md). New feature and New project include the [main goal and milestone](small-loop-contract.md).
- **Work completed** lists actual changes, affected entry points, and remaining scope. **Verification results** has the three C10 evidence sections or a link to a record containing them.
- **Exceptions** lists M5 entries or links the [register](exception-register.md). **To do** records unfinished work, non-confirmation waits, and out-of-scope findings or proposals with locations. Use a stable ID for temporary code references. Mark completed items Done and withdrawn ones Void.
- Backfills give **Backfill time**, **Verifiable source**, and **Missing evidence**. Link original approvals and independent conclusions. Keep the overview synchronized.

Use In progress, Pending confirmation, Pending review, Pending backfill, Unfinished, Delivered, or Cancelled for Current status.

### Record links

Resolve local Markdown links relative to the file containing them (`2/delivery.md` from `piton/tasks/2.md`). Use exact artifact fragments and place standalone HTML anchors (`<a id="S1"></a>`) on their own line above the numbered entry. Keep evidence reachable from the project and retain original replies. Use None for an empty field where the schema permits it.

### Format pitfalls

- When no gate is waiting, write `Pending decisions = None` with no trailing parenthetical links (completed approvals belong in `Confirmation record`, not `Pending decisions`).
- For a Small change marked `Delivered`, fill **Completion criteria**, **Delivery note**, and at least one **Verified** item with `Command` and `Output`. Under **Known issues**, give every entry a `Handling status` (`Still affects`, `Withdrawn`, or `Pending`).
- While `Pending confirmation` before any verification command has run, write `- None` under **Verified**. Replace every `<TODO: ...>` placeholder before handoff.
- Keep **Task ID** purely numeric (`1`, `2`, ...) matching `piton/tasks/<id>.md` and the row in `piton/status.md`.

## Minimal example

```text
Task ID = 2
Current status = In progress
Effective material versions = [Specification increment](2/specification.md), v1
Pending decisions = None
Tier and rationale = New feature. Adds generation from the scheduled CSV.
Work completed = CSV parsing verified. Text generation in progress.
Verification results = [Evidence](2/delivery.md)
Exceptions = None
To do = Finish TS1–TS3 and request independent review.
```

## Checks

Scripts check fields, task links, and consistency with the overview. Review compares status and evidence, including whether obsolete material remains marked and no future task was created without authorization.

## Common mistakes

- Report that checks passed without saying what changed. (Scenario 1)
- Record unrelated findings without a location. (Scenario 2)
- Mix backfilled notes into the original timestamped record. (Scenario 3)
- Keep the main task links pointed at superseded material. (Scenario 4)
