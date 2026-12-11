# Project intent and boundaries

Define what the first release will accomplish and use it for the second New project confirmation (F8). A [PRD](product-requirements.md) can carry the same material.

## Required fields

- **Material version** follows the [confirmation format](confirmation-request-and-response.md#required-fields).
- **Target users** identifies first-release users and context.
- **First release work** states the job they can complete and its visible output.
- **Exclusions** identifies roles, features, or work people could reasonably expect but that are outside this release.
- **First user path** lists the necessary steps from entry to observable success.
- When boundaries change, record the differences and effects on the first path and technical decisions. Follow F14 to link retained confirmation and reopen dependent gates.

## Minimal example

```text
Material version = v1
Target users = Lin, following up on unpaid portrait sessions.
First release work = Email a reminder the day before a payment is due.
Exclusions = Reminders after the due date, taking payment, and sharing the customer list.
First user path = Update customers.csv, let the daily scheduler run, and see the send result.
```

## Checks

Check the version and corresponding confirmation links [Script]. Assess whether the first path reaches the stated result and reconfirm affected decisions when approved boundaries change [Review].

## Common mistakes

- Describe the users as “the whole company” without naming the actual roles. (Scenario 47)
- Leave deferred cross-device sharing out of Exclusions. (Scenario 48)
- Give the first user path without its entry and endpoint. (Scenario 49)
- Overwrite an approved single-site boundary with a cross-site plan. (Scenario 50)
