# Project overview

Keep a one-screen update for the user in New project and PRD-led work. Present it at confirmation points and on request (F19).

## Required fields

- **What I want** states the goal, success criteria, and links the [PRD](product-requirements.md).
- **What I need** lists open questions and missing information, access, skills, or resources. Give a proposed way to close each gap, its cost, and who will do it. Keep **Pending decisions** consistent with the [task record](task-record.md).
- **How to proceed** states the current approach, chosen option, alternative costs, and smallest next step.
- **Awaiting your decision** identifies human decisions and distinguishes any independent reversible work already in progress under F12. Link [status](status-overview.md) for detail.

## Minimal example

```text
What I want = [Email reminders for outstanding balances](prd.md). Verify the eligible rows against the send log.

## What I need

- Pending decisions = [Choose the sending address](tasks/1/confirmations/intent.md#Q1)
- Lin can use her existing business address if the provider permits it.

How to proceed = Start with local text generation from the CSV. A database would add upkeep for one editor.
```

## Checks

Scripts check nonempty sections, the PRD link, and agreement with the task's pending decisions. Review that the gaps, proposed solutions, and next step reflect actual progress.

## Common mistakes

- Use the task index as the project overview. (Scenario 69)
- List gaps without proposed remedies and their costs. (Scenario 70)
- Omit a pending decision recorded in the task. (Scenario 71)
- Turn the overview into a daily progress log. (Scenario 72)
