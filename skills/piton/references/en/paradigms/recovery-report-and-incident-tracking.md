# Recovery report and incident tracking

Report recovery immediately after a Hotfix (F5) and follow up until closeout (F6).

## Required fields

- **Recovered scope** links evidence of restored business paths, users, or data. **Recovery method** describes the action and links the original [task](task-record.md) with incident evidence, urgent request, prior notice, and rollback result or reason rollback was unsafe.
- Record incomplete verification and investigation in To do, and link [verification evidence](verification-and-delivery.md) as available.
- For F2 risks, first link prior notice, categories and related scope, and the [confirmation gates](confirmation-request-and-response.md) to backfill. Append actual reply links to the original incident.
- **Missing items**, **Recovery time**, and **Deadline** drive Pending backfill. Give an unambiguous time with timezone and link the source. Record **Deadline adjustment basis** for a profile or trial-based change from the 24-hour default.
- Add any regression to the original record with time, affected scope, current state, and on-call notification. Keep follow-up verification open.

### Format pitfalls

- Start the 24-hour backfill clock from **Recovery time** (not the time the report is drafted), and use ISO 8601 timestamps with timezone (or `YYYY-MM-DD HH:MM`) consistently across **Recovery time** and every **Deadline**.
- Keep the task's **Current status** as `Pending backfill` in both the task record and `piton/status.md` while any **Missing items** entry remains open; move to `Delivered` only after every missing item is closed with evidence.
- When a Hotfix hits F2 risks, link the prior notice in the initial report and append the backfilled confirmation links afterward rather than delaying the recovery report.
- During post-incident follow-up, clean up or mark explicit retention exceptions for any remaining stale bad patterns or deprecated examples; when the same class of incident recurs a second time or more, assess encoding prevention as a static rule, lint check, unit test, or validation script instead of piling verbal reminders into `AGENTS.md` or docs (M1).

## Minimal example

```text
Recovery method = Disabled manual runs and restored the scheduled-only entry point.
Recovered scope = Daily reminders for Lin's customers. The send log verifies duplicate runs stopped.
Recovery time = 2026-11-24T10:30:00+08:00

## Missing items

- Run the twice-in-one-day regression case before enabling manual runs.
  Deadline = 2026-11-25T10:30:00+08:00
```

## Checks

Check incident evidence and follow-up deadlines and status agreement [Script]. Review the real incident, urgent authorization, prior notice, and outstanding confirmations [Review]. Record service recovery and completion of the follow-up as distinct events.

## Common mistakes

- Omit the recovered scope, recovery method, or entry points that still need verification. (Scenario 34)
- Rule out rollback without recording the incident evidence or reasoning. (Scenario 35)
- Start the backfill clock at the time the record is written. (Scenario 36)
- Omit the time, affected scope, or status of a regression. (Scenario 37)
- Delay the first report while awaiting confirmation or enter a reply link before the reply exists. (Scenario 38)
- Pile verbal reminders into docs after repeated incidents instead of assessing a static rule, lint check, unit test, or validation script. (Scenario 88)
