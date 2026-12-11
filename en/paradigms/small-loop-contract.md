# Main goal and verifiable milestones

Keep each implementation milestone linked to the confirmed outcome (F21). Use this for New feature and New project. Small change uses its F4 completion criteria.

## Required fields

- **Main goal** links a requirement ID in the PRD or confirmed specification increment.
- **Current milestone** describes one observable result with a rerun command, achievable and verifiable within a session.
- Read the goal, milestone, relevant requirements and scenarios, and task record. Add contracts, decision records, or pending material only as needed.
- Record out-of-scope findings and locations in the task's To do. Finish the current milestone and write back progress before starting another.
- When authorized to continue autonomously, keep work in confirmed scope and evidence per milestone. Stop on M3 or F14 direction changes.

## Minimal example

```text
## Main goal and current milestone

- Main goal = [R1](prd.md#R1) Generate a reminder for each unpaid balance due tomorrow.
- Current milestone = Generate one reminder from a test CSV without sending mail. Verify with python3 -B -m unittest tests.test_reminder.
```

## Checks

Scripts look for the goal link, requirement ID, milestone, and verification for completed items. Review assesses size and relevance. A component name alone gives neither a user outcome nor a test.

## Common mistakes

- Use “build reminders” without defining a verifiable milestone. (Scenario 73)
- Reread all project material at every milestone. (Scenario 74)
- Fold out-of-scope findings into the current change. (Scenario 75)
- Proceed autonomously without recording the agreed scope and when to stop. (Scenario 76)
- Complete a milestone without updating its record. (Scenario 77)
