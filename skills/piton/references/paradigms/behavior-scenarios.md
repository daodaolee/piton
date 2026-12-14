# Behavior scenarios

Describe observable acceptance for new and affected existing behavior. Write measurable completion criteria for a Small change before implementing (F4). Confirm New feature scenarios with the [specification increment](specification-increment.md) (F7). Revisit applicable scenarios at F3 reassessment and F14 changes.

## Required fields

- **Material version** identifies the version used in confirmation.
- **Completion criteria** link to the requirement's [Upstream ID](identifiers-and-traceability.md). Give each requirement at least one failure scenario under C3.
- **Input conditions** specify initial state, trigger, and examples, including failures and applicable empty input.
- **Applicable role** gives the actor and permissions. Include an unauthorized actor when a permission boundary exists.
- **Observable result** gives the response, visible data, and resulting persisted state, including on failure.
- **Scenario category** follows the project convention where checks use it. For shared state, specify overlapping operations on the same object, both responses, and final state. Explain any inapplicable case with evidence.
- List pending behaviors separately and link the unanswered question in the [confirmation record](confirmation-request-and-response.md).

## Minimal example

Material version = v1

| Artifact ID | Upstream ID | Input conditions | Applicable role | Observable result |
| --- | --- | --- | --- | --- |
| S1 | R1 | Unpaid, due tomorrow, usable email | Scheduler | Send one email and log the send. |
| S2 | R2 | Paid, due tomorrow | Scheduler | No reminder or send log. |
| S3 | R3 | Email empty or only whitespace | Scheduler | Skip the row, log the reason, and continue. |
| S4 | R1 | Provider rejects the message | Scheduler | Log the failure and continue processing other clients. |

The first release runs once daily under Lin's local account and has no shared edit or execution path. Reassess on introduction of manual runs.

### Format pitfalls

- When storing scenarios in a Markdown table as above, add a numbered `## Behavior scenario index` in `piton/traceability.md` with standalone `<a id="S1"></a>` lines pointing to `tasks/<id>/scenarios.md`, and link the traceability matrix to `[S1](#S1)` so automated anchor checks can locate each scenario.
- Keep `Material version = v1` on its own line matching the version cited in `confirmations/feature.md` and `review-request.md`.
- Every requirement (`R1`, `R2`, ...) needs at least one explicit failure scenario under C3, and every observable result must specify persisted state as well as user-visible output.

## Checks

Scripts check scenario references, versions, and matching review and delivery material (C2, C3, F3, F4, F7, F14–F16). Human audit or independent review assesses coverage, confirmation timing, and whether inputs and results are reproducible. For concurrency, use the same customer in both operations.

## Common mistakes

- Give an error message for mixed input but omit the saved state of each record. (Scenario 43)
- Omit the response when an employee directly opens a detail they lack permission to see. (Scenario 44)
- Say the list is empty without identifying the input that produces it. (Scenario 45)
- Use two different customers to simulate concurrent requests on the same customer. (Scenario 46)
- Mark concurrency inapplicable without its premise or a reconsideration trigger. (Scenario 81)
