# Tier rationale and reassessment

Record the evidence behind each [tier choice](../flow/tiers.md), then preserve changes and update the overview and delivery check (F1–F3).

## Required fields

- **Tier and rationale** starts with Small change, Hotfix, New feature, or New project, followed by the facts about scope and risk. Link requests for a stricter tier and the New project tier confirmation.
- **Category** uses the seven F2 categories: data structure or migration, public interfaces, dependencies, permissions and authentication, security configuration, irreversible actions, or cross-module changes. A Small change must leave Category empty or `None`; a pure bug fix with caller updates that neither expands capability nor hits the other six categories may remain a Small change when all affected callers are verified under C4/F4. **Related scope** identifies the affected entry point, module, or data and its evidence.
- Under **Tier reassessments**, append **Discovery time**, **Original tier**, **Trigger evidence**, **Current tier**, and **Remaining steps** (never overwrite the initial tier rationale). Separate independently verifiable completed work (retaining its evidence) from remaining work that enters the new workflow. For a downgrade, document why earlier risk is gone, preserve prior confirmation links, and list scenarios that still apply.

### Format pitfalls

- Always start **Tier and rationale** with the exact tier label (`Small change.`, `Hotfix.`, `New feature.`, or `New project.`), followed by verifiable facts.
- After any reassessment, update the **Current tier** column in `piton/status.md` to match the latest reassessment entry's **Current tier**.

## Minimal example

```text
Tier and rationale = Small change. The existing local text generation can be verified without sending.

## Tier reassessments

- Real sending requested
  Discovery time = 2026-11-16
  Original tier = Small change
  Trigger evidence = A sent email cannot be recalled. The first live batch includes three customers.
  Current tier = New feature
  Remaining steps = Retain text-generation evidence. Confirm live-send scope and scenarios, implement, verify, and independently review.
```

## Checks

Check evidence fields, current tier agreement, and New project confirmation [Script]. Review whether risk justifies the selection and evidence covers the remaining work [Review].

## Common mistakes

- Use line count to judge impact on shared configuration. (Scenario 9)
- Omit the original reply requesting a stricter tier. (Scenario 10)
- Replace the original tier and lose the rationale history. (Scenario 11)
- Downgrade without evidence the prior risk is gone or a list of scenarios that still apply. (Scenario 12)
