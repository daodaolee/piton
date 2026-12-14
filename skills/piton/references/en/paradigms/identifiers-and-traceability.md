# Identifiers and traceability

Trace each artifact to the real problem or approved requirement that justifies it (C2).

## Required fields

- Give each artifact an ID and a direct **Upstream ID**. Trace requirements to problems, design to requirements, and implementation and tests to design or requirements.
- Write the reason in terms of the underlying problem. In the **Traceability matrix**, link both ends to the corresponding item, including its ID fragment. Use a separate-line HTML anchor and an index entry linking the real file where a source, test, or table row cannot carry an anchor.
- List **Orphans** and their locations. Resolve them by removing the artifact or supplying evidence and human confirmation of the source.

## Minimal example

```markdown
## Traceability matrix

| Artifact ID | Upstream ID | Downstream location | Upstream location |
| --- | --- | --- | --- |
| R1 | P1 | [R1](prd.md#R1) | [P1](prd.md#P1) |
| DS1 | R1 | [DS1](design.md#DS1) | [R1](prd.md#R1) |
| IMP1 | DS1 | [IMP1](#IMP1) | [DS1](design.md#DS1) |
| TS1 | R1 | [TS1](#TS1) | [R1](prd.md#R1) |

## Artifact index

<a id="IMP1"></a>
- IMP1 Select customers due tomorrow, see [implementation](../reminder.py).
<a id="TS1"></a>
- TS1 Verify selection of an unpaid customer, see [test](../tests/test_reminder.py).

Orphans = None
```

## Checks

The checker follows both endpoints and reports missing IDs and orphans. Review whether each link supports the actual downstream behavior. Link the exact numbered entry, especially when several requirements share a file.

## Common mistakes

- Say that everyone in the industry does it without identifying this project's problem. (Scenario 56)
- Use the upstream entry's title in place of its ID. (Scenario 57)
- List only filenames so a reader cannot locate the requirement or design behind an assertion. (Scenario 58)
- Point to a design entry that has already been removed. (Scenario 59)
