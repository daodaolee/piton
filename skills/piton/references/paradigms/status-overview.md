# Status overview

Maintain one row per task in `piton/status.md` and sync it from the verified task record (F9–F10).

## Required fields

- **Task ID** is unique, numeric, and increments from 1 without reuse.
- **Current tier** is the most recent recorded tier (F3).
- **Current status** matches the [task record](task-record.md) and reflects pending confirmation or incident backfill (F6/F12).
- **Task record link** points to the task with that numeric ID.

## Minimal example

```markdown
| Task ID | Current tier | Current status | Task record link |
| --- | --- | --- | --- |
| 1 | New project | Delivered | [Payment reminders](tasks/1.md) |
| 2 | New feature | Delivered | [Generate reminder text](tasks/2.md) |
| 3 | New feature | In progress | [Enable sending](tasks/3.md) |
| 4 | Hotfix | Pending backfill | [Duplicate reminders](tasks/4.md) |
```

## Checks

Scripts check the header, duplicate IDs, links, and tier and status agreement. Inspect supporting evidence before correcting disagreements. Keep one row after a tier change.

## Common mistakes

- Merge tasks with the same name into one row. (Scenario 5)
- Link a row to another task's record. (Scenario 6)
- Continue showing the initial tier after reassessment. (Scenario 7)
- Close an incident as soon as service recovers even though backfill remains. (Scenario 8)
