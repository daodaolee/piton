# Workflows by tier

Follow the steps for the task's tier. F rules are MUST under [M1](../constitution/constitution.md#meta-rules).

## Small change

**F4 Proceed directly and keep evidence.** Define completion criteria under C3 before coding, verify under C4, and record the task under F9–F11. A separate specification increment and routine confirmation are optional. A confirmation gate needs an explicit human response before dependent work proceeds. Independent review means a fresh context with a reviewer who did not implement the work.

- Small change does not launch a separate independent review for C3 or C4; the task record, completion criteria, commands, output, and later human audit satisfy those checks. Verify changed and affected entry points. For observable changes with no existing test entry point, create a minimal runnable reproduction and record the before and after command and output.
- Check the task, status row, criteria, command, output, tier agreement, and both sides of recorded reproductions [Script]. Audit testability, evidence, and entry-point coverage [Human].

## Hotfix

**F5 Restore production first.** A live incident and an explicit urgent request qualify. Notify the human before taking the smallest recovery path.

- Routine alignment and specification can wait. C12 still applies to public contracts, and M3 and C8 govern authorization. Prefer rollback to the last working version before patching. If rollback is unsafe, record why and apply a minimal hotfix.
- Keep the Hotfix tier when F2 risks apply. Notify the human of those risks beforehand, then use F2 after recovery to identify the regular tier and backfill the corresponding confirmations. Apply C7 to scope and C4 to bug reproduction and executable evidence.
- Immediately report the recovered scope, recovery method, and verification or investigation still pending.
- Check incident evidence, explicit request, prior notice, rollback evidence, and recovery report [Script]. Review production impact, user authorization, sufficiency of the record, prior disclosure, and backfilled confirmations [Review].

**F6 Track the incident after recovery.** Track missing records and follow-up work from restoration until closeout.

- List missing items and deadlines and set status to Pending backfill. The default deadline is 24 hours from recovery, adjustable by a technology profile or trial results. Warn when items become overdue.
- For a regression, append its time, affected scope, and current status to the same incident, notify the on-call person, and determine the recovery path. Retain pending checks and investigation.
- Check missing items, recovery time, deadlines, status agreement, and overdue notifications [Script].

## New feature

**F7 Confirm the feature before implementation.** Gather the specification increment and behavior scenarios and ask for confirmation at a single gate. The increment describes the affected modules and actual delivery scope. Scenarios cover new and affected existing behavior under C3.

- Share drafts ahead of time and apply F12–F14 for confirmation. After implementation and verification, finish with F15–F16 independent review.
- Check confirmation links to both materials and matching versions [Script]. Review timing and coverage of delivered behavior [Review].

## New project

**F8 Confirm the tier, intent and boundaries, and key technical decisions in that order.** Obtain human replies under F12–F14 before dependent implementation.

- Use the F1 rationale to confirm the tier itself. Discussions about existing tools inform the rationale.
- Intent and boundaries contain the target users, first release work, exclusions, and first user path. Reopen this gate when approved boundaries change, then reconfirm affected technical decisions.
- Use C13 to identify key choices concerning approved boundaries, critical capabilities, and ongoing costs. Confirm them against their decision records.
- Begin with the first user path. Feature tasks follow their own tiers and link to applicable project confirmations. Apply F15–F16 to project-level delivery.
- Check material and reply links for each gate and project confirmation and evidence links for feature tasks [Script]. Review gate order, sufficiency, and applicability [Review].
