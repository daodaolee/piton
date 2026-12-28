# Specification increments

Describe the observable change and scope for a New feature and confirm it together with the [behavior scenarios](behavior-scenarios.md) under F7.

## Required fields

- **Material version** follows the [confirmation format](confirmation-request-and-response.md#required-fields).
- Explain the before and after behavior and link its scenarios. List delivery entry points, affected modules and existing behavior, and reference unchanged requirements by location. Move deferred work into the task To do.
- **Specification change** is Increment or Direction change. Link changed behavior and its previous confirmation to the change item in the gate record. Reconfirm approved direction changes (C12/F14).
- For public contract changes, link the exact contract and version, state compatibility for existing callers and data, and describe migration or rollback conditions, or give the basis when they do not apply.
- For external facts, give original sources and C5 levels. Mark unsupported claims as assumptions, C/D as leads, and unchecked numbers or quotes as unverified.
- **Canonical spec** (optional thin pointer): when the repository already maintains an authoritative spec (such as `openspec/changes/<id>/spec.md` or an ADR), keep `Material version` and `Specification change` in `specification.md` and link that non-empty file instead of duplicating its body. Adding an `Acceptance scenarios` link to the canonical spec also satisfies scenario linkage under F7.

## Minimal example

```text
Material version = v1
Specification change = Increment
Related scope = The scheduler and text generator. Existing single-balance reminders keep their timing.

## Requirements

- R5 For an unpaid installment due tomorrow, generate a reminder for that installment.
  Acceptance scenarios = [S5](scenarios.md#S5)

Completion criteria = Correct installment amount and due date. Missing installment dates are logged and skipped.
```

A subsequent request to copy Lin changes approved acceptance behavior. Record Direction change and link her new reply before implementation.

## Checks

Scripts check the change marker, confirmation materials, and version links. Review affected behavior, compatibility, and whether the direction and sequencing agree with the user's confirmation.

## Common mistakes

- Describe the new entry point and omit affected existing behavior. (Scenario 39)
- Classify broader filtering behavior as a wording edit. (Scenario 40)
- Change the meaning of an imported column without compatibility, migration, or rollback evidence. (Scenario 41)
- Promise delivery targets based on an unchecked email quota. (Scenario 42)
- Copy-paste an existing canonical spec into task records instead of linking it as a thin pointer. (Scenario 85)
