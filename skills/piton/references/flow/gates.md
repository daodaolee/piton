# Confirmation gates and independent review

Apply these rules to the gates and reviews in the [tier workflows](lifecycle.md). F rules are MUST under [M1](../constitution/constitution.md#meta-rules).

**F12 Pause work that depends on the current gate.** Record what is pending and set the overview to Pending confirmation. Continue independent work and reversible details outside current or later gates unless M3 applies. If there is no reply, keep dependent work paused. System receipts only inform the record. Obtain an explicit human reply for this gate and link it. Apply M5 to exceptions.

- Check pending status, gate, and waiting items, and require a resolvable Human reply link for Confirmed [Script]. Where independent review applies, verify the origin and timing of the reply [Review].

**F13 Ask for explicit confirmation of current material.** Ask the task owner or designated approver about the decisions at this gate. State material versions, scope, and impact on delivery. Explain options and the recommendation when a trade-off is needed. Link the reply to its gate, approver, versions, and confirmed scope. Preserve partial replies and ask only about remaining items. Tie general authorization to the actual question.

- Confirm that the record identifies each question, material version, and corresponding reply and that all questions at a passed gate were answered [Human].

**F14 Bind confirmation to approved scope and versions.** Keep the original confirmation and say where it remains applicable.

- Scope expansion, a change to approved acceptance behavior, or a change to approved boundaries is a C12 Direction change. Reopen the original gate and recheck dependent confirmations and reviews. Wording changes and delayed delivery can keep existing confirmation. Record deferred work separately and review actual delivery scope.
- Check the original confirmation link, change item, applicable reply, and version match [Script]. When applicable, review retained and repeated confirmations in dependency order [Review].

**F15 Review current materials and a specific change version.** Where F7 or F8 requires review, prepare verifiable inputs after implementation and verification. A change version must be an immutable, reproducible identifier (a commit SHA when authorized under C8, or an uncommitted worktree diff/patch hash); mutable labels such as `latest` or `HEAD` are invalid.

- Include the task objective, confirmed specification or decisions, applicable behavior scenarios, actual delivery scope, version under review, and reproducible verification evidence. Exclude superseded drafts and the implementer's self-assessment. If the host cannot open a fresh read-only context automatically, prepare a clean review bundle for a human-opened independent session and keep Pending review until an independent outcome is recorded; never substitute self-review.
- Record the material and change versions when review begins. Send paths and scenarios affected by later changes back for independent recheck. Close only after the conclusion covers the delivered version.
- Check scope, confirmation links, version, and verification evidence in the request and the version match between final conclusion and delivery record [Script]. Review sufficiency and actual coverage [Review].

**F16 Close with a valid conclusion and issue dispositions.** Record review status and conclusion with a path to each issue and its recheck evidence.

- Link the issue, disposition decision, and evidence individually. Resolve differences under C11 using confirmed scenarios and reproducible evidence. Ask a human under M3 when a specification conflict remains and link the reply.
- If review is pending or times out, record this and retain Pending review. Resume after a timeout within the C11 invocation limits in a fresh context and ask on M3 triggers. If blockers remain after review, keep Unfinished and list what is pending.
- Check the conclusion link, issue dispositions, and links for Rechecked and Confirmed [Script]. Review the conclusion and coverage of issues still affecting delivery [Review].
