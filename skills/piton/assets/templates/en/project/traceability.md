> Save as `piton/traceability.md`. Link both sides of each row to their corresponding ID anchors. For source code, tests, or table rows without anchors, add an anchored entry to the artifact index and link to the actual file.

## Traceability matrix

| Artifact ID | Upstream ID | Downstream location | Upstream location |
| --- | --- | --- | --- |
| R1 | P1 | [R1](prd.md#R1) | [P1](prd.md#P1) |
| S1 | R1 | [S1](traceability.md#S1) | [R1](prd.md#R1) |
| IMP1 | R1 | [IMP1](traceability.md#IMP1) | [R1](prd.md#R1) |
| TS1 | S1 | [TS1](traceability.md#TS1) | [S1](traceability.md#S1) |

## Artifact index

<a id="S1"></a>
- S1 <TODO: scenario description>, see [Behavior scenarios](tasks/2/scenarios.md)
<a id="IMP1"></a>
- IMP1 <TODO: implementation entry point>, see [Implementation file](<TODO: relative-path>)
<a id="TS1"></a>
- TS1 <TODO: test entry point>, see [Test file](<TODO: relative-path>)

Orphans = None
