# Confirmation requests and replies

Capture the question and human reply for the current gate (F8, F12–F14). Use also for irreversible actions (C8). Preserve a partial reply and leave unanswered questions pending.

## Required fields

- **Current gate** and **Gate status** name this checkpoint and its actual state. For New project, attach the [tier rationale](tier-rationale-and-reassessment.md), [intent and boundaries](project-intent-and-boundaries.md), or [decision record](decision-record.md).
- **Material version** identifies each document. Put `Material version = v1` in the document and list its link and version in the gate record.
- **Question** captures individually addressable questions, scope, and delivery impact. Give options and a recommendation when useful. Link unanswered questions directly from Pending decisions in the [task record](task-record.md).
- Record **Source type**, **Confirmer**, **Confirmed scope**, **Reply link**, and **Original message** per reply. Human reply can clear a gate. Preserve System receipt as evidence only.
- **Change item** links the original confirmation and applicable reply and states what survives. For wording-only edits, distinguish Approved version and Current wording version. Identify gates that must be repeated for a Direction change under C12.
- **Backup evidence** links a restorable backup or revision before the authorized operation under C8.

## Minimal example

```text
Current gate = Pre-implementation feature confirmation
Gate status = Confirmed

## Material version

- [Specification increment](specification.md), v1
- [Behavior scenarios](scenarios.md), v1

## Question

<a id="Q1"></a>
- Q1 Approve generating reminder text for eligible clients in this release?
  Source type = Human reply
  Confirmer = Lin (owner)
  Confirmed scope = Generate text only
  Reply link = [Lin's reply](evidence/reply.md)
  Original message = Yes, generate the text only.
```

## Checks

Scripts check resolvable links, scope references, and matching versions (F1, F7, F8, F12, F14). Human confirmation under F13 covers all questions at the gate. Independent review checks timing and applicability. For archiving paid rows, link a restorable copy of the CSV before rewriting it.

## Common mistakes

- Ask for confirmation without versions, options, or delivery effects. (Scenario 21)
- Mark every question confirmed after receiving an answer to one. (Scenario 22)
- Record an automatic receipt as a human reply. (Scenario 23)
- Overwrite the original confirmation and lose the scope of the earlier reply. (Scenario 24)
- Record authorization for an irreversible action without a backup that restores the approved data. (Scenario 25)
