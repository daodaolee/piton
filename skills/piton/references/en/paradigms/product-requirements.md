# Product requirements document

Turn an idea into a scope and acceptance agreement (F18). In a New project, this is the F8 intent and boundaries material. In a New feature, confirm requirements and scenarios together with its specification increment (F7).

## Required fields

- **Material version** uses the [confirmation format](confirmation-request-and-response.md#required-fields).
- **Problem and evidence** assigns `P<n>` to the real problem. Mark an assumption and propose a minimal check if the evidence is missing.
- **Intent and boundaries** lists target users, first release work, exclusions, and first user path. See [project intent](project-intent-and-boundaries.md).
- **Success criteria** state measurable behavior and the source and baseline for numbers. Label unsupported baselines as assumptions with a check.
- **Requirements** assign `R<n>`, link the upstream problem, and include a link to **Acceptance scenarios**. Include a failure scenario for each requirement (C2/C3).
- **Open questions** lists outstanding issues or None. Add resolved answers and link the original. **Confirmation record** links the user's explicit response.

## Minimal example

```text
Material version = v1

## Problem and evidence

- P1 Four of six balances were more than seven days late, requiring manual reminders.

## Intent and boundaries

- Target users = Lin, an independent photographer.
- First release work = Automatic email the day before an unpaid balance is due.
- Exclusions = Post-due reminders and payment processing.
- First user path = Lin updates the CSV and sees a log entry after the next scheduled run.

Success criteria = The run sends a reminder for each eligible client and skips unusable addresses with a reason.

## Requirements

- R1 Remind unpaid clients due tomorrow.
  Upstream ID = P1
  Acceptance scenarios = [Due tomorrow](#S1), [Provider error](#S2)

## Acceptance scenarios

- S1 Customer unpaid and due tomorrow. Send and log one reminder.
- S2 Provider rejects delivery. Record the failure and continue.

Open questions = None
Confirmation record = [Lin's reply](tasks/1/confirmations/intent.md#Q1)
```

## Checks

Scripts check required sections, upstream IDs, scenario links, and confirmation. Review confirms the problem is real, success observable, and exclusions enforce the scope.

## Common mistakes

- Promise a timely reminder without a verifiable send time. (Scenario 64)
- Link acceptance scenarios for only some requirements. (Scenario 65)
- Interpret “either is fine” as a reply to every open question. (Scenario 66)
- Omit first-release exclusions, leading to an unrequested page. (Scenario 67)
- Leave a requirement without its upstream problem ID. (Scenario 68)
- Add a separate gate for material already covered by PRD confirmation. (Scenario 82)
- Set numerical success criteria without a source or baseline for judging the trial. (Scenario 83)
