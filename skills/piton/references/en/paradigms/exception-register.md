# Exceptions

Record a human-approved MUST violation under M5 and track it through expiry or resolution.

## Required fields

**Rule**, **Reason**, **Scope**, **Due date**, **Approver**, **Reply link**, and **Status** are required. Link the original [confirmation reply](confirmation-request-and-response.md) using [record links](task-record.md#record-links). Use Active, Handled, or Deferred. Deferred requires **New due date** later than the original and **Extension approver**. Keep the original approval and link the extension reply.

## Minimal example

```text
Exceptions
- Rule = C6
  Reason = reminder.py exceeds the 300-line limit. The scheduling and rendering split follows the first release.
  Scope = reminder.py
  Due date = 2026-11-15
  Approver = Lin (owner)
  Reply link = [Approval](evidence/exception.md)
  Status = Active
```

## Checks

Scripts warn on active overdue entries and block incomplete deferrals. Review verifies that a human gave each approval and that it covers the violation. Enter a specific rule ID and deadline.

## Common mistakes

- Record permission to exceed a limit without its rule ID and approved scope. (Scenario 13)
- Replace the deadline with “when we have time.” (Scenario 14)
- Link an unapproved draft as the reply. (Scenario 15)
