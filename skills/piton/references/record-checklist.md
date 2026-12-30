# Record and review checklist

Use this checklist when writing project records or preparing independent review. Paradigm links below point to the English edition (`en/paradigms/`); Simplified Chinese projects use the exact same filenames under `zh/paradigms/`.

## 1. Record format pitfalls

- **Exact schema labels**: Use the exact field names and status values in your installed templates (`en` or `zh`). Mark unfilled placeholders as `<TODO: description>` (EN) or `<描述>` (ZH) and replace every placeholder before handoff.
- **Standalone HTML anchors**: Put `<a id="S1"></a>` or `<a id="Q1"></a>` on its own line directly above `- S1 ...` / `- Q1 ...` (never inline as `- <a id="S1"></a>S1`).
- **Table-based behavior scenarios**: When `scenarios.md` uses a Markdown table, add a numbered scenario index in `piton/traceability.md` with standalone anchor lines pointing to `tasks/<id>/scenarios.md`, and link the matrix to `[S1](#S1)`.
- **No pending decisions**: Write `Pending decisions = None` (or `待决定项 = 无`) with no trailing parenthetical links. Put completed approvals in `Confirmation record`.
- **F12 all-human confirmation & honest post-hoc waivers**: A gate marked `Confirmed` / `已确认` requires **every** listed `Q<n>` to record `Source type = Human reply` (`来源类型 = 人工答复`) with a resolvable reply link. For retroactive audits where code preceded confirmation, **never backdate** `Confirmed`—use `Gate status = Waived post-hoc` (`已事后豁免`) with a complete `Post-hoc gap and waiver` (`事后补录与风险豁免`) entry carrying an explicit human owner reply link, date, quote, scope, residual risk, and non-backdating guarantee.
- **F7 thin pointer for `openspec/` / ADRs**: Avoid duplicating existing canonical specs. Keep `Material version` and `Specification change` in `specification.md` and link the non-empty canonical spec via `Canonical spec` (`权威规格`) and `Acceptance scenarios` (`验收场景`).
- **F11 / C4 evidence sanity**: Ensure every `Verified` entry's `Command` actually runs the verification it claims. Checkers warn when browser/WebGL/screenshot/UI claims (or `*.mjs` QA script names) pair with a static lint/privacy-only command.
- **F15 immutable change version**: Use an authorized commit SHA or `worktree-diff:<sha256>@<head>` from `piton.py review-bundle`. Mutable labels (`latest`, `HEAD`, `main`, `current`, `最新版`) fail F15.
- **Small change closeout**: When marked `Delivered`, fill Completion criteria, Delivery note, and Verified (`Command` + `Output`), and set `Handling status` for every `Known issues` item. Leave `Category` empty or `None` (recording an F2 risk category blocks Small change). While `Pending confirmation` before checks run, write `- None` under Verified.

## 2. Reuse and minimal-change ladder (C1 / C6 / C7)

After confirmation, stop at the first option that solves the whole problem:

1. **Omit unnecessary additions**: Drop unrequested features, config knobs, single-use wrappers, and speculative extension points.
2. **Reuse project code**: Prefer existing helpers, components, services, and conventions.
3. **Standard library or platform**: Use language stdlib or platform primitives when no project helper exists.
4. **Installed dependencies**: Reuse existing dependencies rather than adding a new one for a few lines (C1).
5. **Smallest clear implementation**: Write the smallest maintainable change and add minimal runnable tests for non-trivial logic (C4).

- **Bug fixes check callers first**: Search callers, tests, and config across the repo and fix the shared root cause rather than patching one call site.
- **Non-negotiable floor**: Never strip trust-boundary validation, data-loss protection, security controls, accessibility, or explicit user requirements (M2/C11).

## 3. Independent review checklist (F15 / F16)

1. **Lock an immutable version**: Run `piton.py review-bundle <project> --task <id>` to obtain an authorized commit SHA or `worktree-diff:<hash>@<head>` and assemble clean inputs (objective, confirmed specs/decisions, scenarios, actual delivery scope, expected load, reproducible verification commands/outputs). Exclude superseded drafts and implementer self-assessment.
2. **Review in a fresh, read-only context**: If the host cannot launch an independent subagent, hand the bundle to a human-opened new session—never self-review.
   - **Look beyond the diff**: Whenever an interface, return value, schema, or state flow changes, search callers, tests, and configuration outside the diff.
   - **Match depth to expected load**: Prioritize logic/boundary bugs → safety & data integrity → concurrency & scaling → missing failure tests → clear performance bottlenecks → dead code or premature abstractions.
   - **Stale bad-pattern cleanup**: After a bug fix or architecture/pattern replacement, check whether obsolete anti-patterns or deprecated examples remain elsewhere in the repo for future agents to copy; clean them up or mark an explicit retention exception.
   - **Encode recurring fixes as hard checks**: When the same class of defect or incident occurs a second time or more, assess encoding it as a static rule, lint check, unit test, or validation script rather than piling verbal reminders into `AGENTS.md` or docs (M1).
   - **Concrete counterexamples only**: Every finding needs a stable ID (`P1`, `P2`, ...), location & role, reproducible trigger/counterexample, smallest fix, and consequence. End with an explicit **Unexamined scope** section.
3. **Disposition and recheck**: Preserve original findings and reproductions, record per-issue dispositions (`Pending`, `Rechecked`, `Confirmed`, `Withdrawn`), fix blockers, and obtain an independent recheck covering the final delivered version before marking `Delivered`.

## 4. All 18 record guides

- **Discovery & scope**: [Experience](en/paradigms/user-experience-profile.md) · [PRD](en/paradigms/product-requirements.md) · [Project overview](en/paradigms/project-overview.md) · [Project intent](en/paradigms/project-intent-and-boundaries.md)
- **Risk & agreement**: [Tier rationale](en/paradigms/tier-rationale-and-reassessment.md) · [Confirmation](en/paradigms/confirmation-request-and-response.md) · [Specification](en/paradigms/specification-increment.md) · [Scenarios](en/paradigms/behavior-scenarios.md)
- **Implementation**: [Decisions](en/paradigms/decision-record.md) · [Milestones](en/paradigms/small-loop-contract.md) · [Task records](en/paradigms/task-record.md) · [Status overview](en/paradigms/status-overview.md)
- **Review & delivery**: [Verification](en/paradigms/verification-and-delivery.md) · [Review request](en/paradigms/review-request.md) · [Review outcome](en/paradigms/review-outcome-and-disposition.md)
- **Incidents & cross-cutting**: [Recovery](en/paradigms/recovery-report-and-incident-tracking.md) · [Exceptions](en/paradigms/exception-register.md) · [Traceability](en/paradigms/identifiers-and-traceability.md)
