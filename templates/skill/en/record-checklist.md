# Record and review checklist

Use this reference when writing English project records or preparing independent review.

## Record format

- Use the exact English fields and status values in the installed templates. Mark a placeholder as `<TODO: description>` and replace it before handoff. Put an HTML anchor such as `<a id="S1"></a>` on a separate line above its numbered entry.
- For scenarios stored as a table, add a numbered scenario index to `piton/traceability.md`. Each item links to the actual scenario file. Link the matrix to the indexed entry, such as `[S1](#S1)`.
- When nothing is awaiting a decision, write `Pending decisions = None` in the task and overview. Put completed approvals in the confirmation record.
- For a delivered Small change, fill Completion criteria, Delivery note, and Verified with Command and Output. Record Handling status for each Known issues item. Use `- None` under Verified while pending confirmation and before any check has run.

## Reuse ladder

After confirmation, stop at the first option that solves the whole problem. Omit an unnecessary addition, reuse an existing project component or helper, use the standard library or platform, reuse an installed dependency, or write the smallest clear implementation with runnable evidence. For bugs, search callers, tests, and configuration and fix the shared cause. Preserve trust-boundary validation, data loss protections, security, accessibility, and explicit requirements.

## Independent review

1. Identify the exact change version. Give the reviewer the objective, confirmed materials, scenarios, actual delivery scope, expected load, and commands and outputs. Exclude superseded drafts and implementer self-assessment. Commit only when authorized under C8.
2. Review in a fresh, read-only context. Check callers, tests, and configuration outside the diff when an interface, data structure, return value, or state flow changes. Match depth to expected load. Check logic and boundaries, safety and data integrity, concurrency and scaling, missing failure tests, bottlenecks, and unnecessary abstractions.
3. Give each finding a stable ID such as P1, location and role, concrete trigger and issue, smallest correction, and consequence. Report findings only with a concrete counterexample. List the scope left unexamined.
4. Preserve original findings and reproduction. Record dispositions and rerun the relevant checks. Obtain an independent recheck for the new version before marking a reviewed task Delivered.

## Record guides

- Discovery and scope. [Experience](paradigms/user-experience-profile.md), [PRD](paradigms/product-requirements.md), [project overview](paradigms/project-overview.md), [project intent](paradigms/project-intent-and-boundaries.md).
- Risk and agreement. [Tier rationale](paradigms/tier-rationale-and-reassessment.md), [confirmation](paradigms/confirmation-request-and-response.md), [specification](paradigms/specification-increment.md), [scenarios](paradigms/behavior-scenarios.md).
- Implementation. [Decisions](paradigms/decision-record.md), [milestones](paradigms/small-loop-contract.md), [task records](paradigms/task-record.md), [status overview](paradigms/status-overview.md).
- Review and delivery. [Verification](paradigms/verification-and-delivery.md), [review request](paradigms/review-request.md), [review outcome](paradigms/review-outcome-and-disposition.md).
- Incidents and cross-cutting records. [Recovery](paradigms/recovery-report-and-incident-tracking.md), [exceptions](paradigms/exception-register.md), [traceability](paradigms/identifiers-and-traceability.md).
