# Decision records

Explain why a choice fits the project and how to evaluate it. Use for dependencies or shared abstractions (C1), key technical decisions (F8), and stack, vendor, or deployment choices (F20).

## Required fields

- **Decision** states the choice, reason, and cost of omission for a dependency or shared abstraction. When pending, link the [current gate](confirmation-request-and-response.md) and add the original approval when received.
- **Do nothing or use existing tools** compares at least one option against the same problem.
- **Scale** gives first-release users, data volume, and update frequency. Mark future scale as an assumption and name the trigger for reevaluation.
- **Maintenance cost** lists who handles upgrades, backups and incidents, and ongoing time and spend.
- **User skills** states what the user can support and who covers the remainder. Under M3, ask the user to resolve a mismatch.
- **Important decision** gives a Yes or No judgment with rationale based on impact and reversibility. For Yes, complete **Real problem and supporting evidence**, **Expected effect**, **Verification method**, and **Disproof condition**. Include scope, baseline, inputs, timing, and rollback where relevant. Record minimal tests for assumptions.
- When reversing a decision, append a record with the prior link, new evidence, and reason (C9). Cite external facts under C5.

## Minimal example

```text
Decision = Use a scheduled Python script with the existing CSV.
Do nothing or use existing tools = Continue sending manually, retaining the recurring follow-up work.
Scale = One photographer, about twenty active customers, one run per day.
Maintenance cost = Lin maintains and backs up the CSV. The implementer handles script updates.
User skills = Lin can edit a spreadsheet. The implementer handles the scheduler.
Important decision = Yes
Real problem and supporting evidence = Four of six recent jobs were over seven days late.
Expected effect = Produce one reminder for each eligible customer the day before the balance is due.
Verification method = Run the first-release cases against a test CSV before enabling the schedule.
Disproof condition = If multiple people need concurrent edits, reassess storage. Disable the schedule to resume manual reminders.
```

## Checks

Scripts check the decision records required by C1, F20 fields, and C13 evidence fields. Review whether the comparison addresses the same problem and the choice fits the user's costs and skills.

## Common mistakes

- Name a dependency without the cost of omitting it or an existing option. (Scenario 51)
- Write “better results” without a measurable criterion or rollback test. (Scenario 52)
- Rely on unverified retention periods to skip a backup. (Scenario 53)
- Replace an old record and lose the reason for reversing it. (Scenario 54)
- Send a proposed choice for approval without marking it pending or linking the gate. (Scenario 55)
- Record the choice without scale, maintenance cost, or user skills. (Scenario 78)
- Omit the option of reusing the existing approach. (Scenario 79)
- Use hypothetical future scale as the first release's estimate. (Scenario 80)
