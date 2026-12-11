# Review requests

Give a fresh reviewer the current material and a version they can reproduce (F15). Prepare the request after implementation and verification for New feature and New project delivery.

## Required fields

- State the task goal, problem, and expected outcome. **Actual delivery scope** lists shipped paths, behaviors, affected callers, and expected load. Link deferred work in To do.
- **Confirmed specification or project decisions** links confirmed material and the replies. Link applicable [behavior scenarios](behavior-scenarios.md), with the actual delivery scope they cover.
- **Material version** lists each link and its version at review start. **Change version** identifies immutable content, such as a commit SHA.
- **Verification evidence** links reproducible commands and output for the reviewed version. Exclude superseded drafts and the implementer's self-assessment.

## Minimal example

```text
Actual delivery scope = Generate reminder text for eligible rows, including unusable email handling. No sends in this task.
Confirmed specification or project decisions = [Approval](confirmations/feature.md)
Change version = <TODO: commit SHA>
Verification evidence = [Verification](delivery.md)

## Material version

- [Specification increment](specification.md), v1
- [Behavior scenarios](scenarios.md), v1
```

## Checks

Scripts check material links, actual scope, version, and evidence links. Review checks the relevance and sufficiency of the inputs. Apply F15 again to scenarios and paths affected by changes after review.

## Common mistakes

- Include a deferred entry point in actual delivery scope. (Scenario 26)
- Mix approved specifications with withdrawn drafts. (Scenario 27)
- Use “latest” in place of a reproducible change version. (Scenario 28)
- Supply a screenshot without the rerun command or applicable scenario. (Scenario 29)
