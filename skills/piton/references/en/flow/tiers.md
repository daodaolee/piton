# Choose a tier

Choose the workflow for each task before implementation and reassess it when evidence changes. F rules are MUST under [M1](../constitution/constitution.md#meta-rules).

**F1 Choose a tier per task.** Give each independently acceptable outcome its own task. Read the existing capability, expected scope, and F2 risks first. Choose Small change, Hotfix, New feature, or New project and state one verifiable reason. Honor requests for a stricter workflow and apply F2 if the requested tier misses a known risk. Hotfix requires F5. Only a New project classification itself requires confirmation, including on reassessment. M3 still applies.

- Record the tier, reason, and resolvable New project confirmation [Script]. Where independent review applies, assess whether the evidence supports the tier [Review].

**F2 Let risk determine the tier.** A local, independently verifiable change that reuses existing capabilities and hits no risk category can be a Small change. Expanding the system or affecting more than a local part is a New feature. An independent new product or system is a New project.

- The risk categories are data structure or migration, public interfaces, dependencies, permissions and authentication, security configuration, irreversible actions, and cross-module changes. Any hit rules out Small change, except that a pure bug fix with caller updates that neither expands capability nor touches the other risk categories may remain a Small change when verified across affected callers under C4 and F4. Apply F5 when Hotfix qualifies. Technology profiles can define detectable paths and signals for automated gates.
- Block configured Small change risk signals and check the recorded category and related scope [Script]. Where independent review applies, verify that the reason covers the actual risks and scope [Review].

**F3 Reassess when the evidence changes.** Before continuing affected work, add the discovery time, original tier, trigger evidence, current tier, and remaining steps to the record and sync the [status overview](record.md).

- Follow the new workflow after escalation. If the tier stays the same, update its material. Apply F14 to changed confirmations and M3 when triggered. Confirm escalation to New project at F8. Otherwise go to the confirmation point for the new tier.
- Separate completed and remaining work. Retain evidence for independently accepted work. Include work that cannot be accepted independently in the new scope and its confirmation and review before claiming delivery.
- Downgrade only with evidence that the prior risk is gone and after checking remaining risks and user requirements. Keep previous confirmation links, reuse applicable scenarios, and specify the remaining workflow.
- Check reassessment fields and current tier in the overview and delivery check [Script]. Where applicable, review the evidence and remaining scope [Review].
