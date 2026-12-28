# Automated check coverage

Each row corresponds to a script check in the L0 or L1 rules. The project supplies gates tied to its code, configuration, backups, and delivery workflow. The bundled checkers validate project records.

| Rule | Check | Status | Checker | Scope |
| --- | --- | --- | --- | --- |
| M5 | Overdue exceptions and incomplete deferrals | Implemented | `check_small_change.py` | Checks exception records for every tier. |
| C1 | Decision records for dependencies and shared abstractions | Project gate | `check_discovery_records.py` | Checks links and decisions for additions supplied by the caller. |
| C2 | Traceability and orphans | Project gate | `check_discovery_records.py` | Checks IDs and links at both ends and flags upstream entries it cannot locate. |
| C3 | Acceptance scenarios per requirement | Partial | `check_discovery_records.py` | Checks recorded requirements and scenario links. Small changes without standalone requirements report unavailable. |
| C4 | Commands and output in delivery notes | Partial | `check_discovery_records.py` | Uses F11 evidence checks. Multiple notes or unreferenced external verification report unavailable. |
| C6 | Length, nesting, and duplication | Project gate | Project CI or hook | Piton records the rule and scope of exceptions. |
| C7 | Modified files against declared scope | Project gate | Project CI or hook | Scope is declared in the task or review request. |
| C8 | Backup before an operation | Project gate | Project CI or hook | Piton records the backup evidence link. |
| C9 (update) | Status updated on delivery | Project gate | Project CI or hook; optional `--base` diff gate in `piton.py` / `check_feature_records.py` / `check_small_change.py` | Pass `--base <git-ref>` to fail loudly when substantive code changes lack a `piton/status.md` task update. |
| C9 (to do) | Valid to-do ID for temporary code | Project gate | Project CI or hook | The task records a uniquely addressable to-do ID. |
| C10 | Swallowed exceptions and skipped or disabled checks | Project gate | Project CI or hook | Verification records document failed, skipped, or unavailable checks. |
| C11 | Secret leaks, dependency vulnerabilities, timeouts, and limits | Project gate | Project CI or hook | Scan code and verify effective configuration with project tools. |
| C12 (contract) | Contract and implementation agreement | Project gate | Project CI or hook | Piton records contract links and pinned versions. |
| C12 (marker) | Specification change has a marker | Implemented | `check_feature_records.py` | Requires Increment or Direction change in the specification. |
| C13 | Four fields for important decisions | Implemented | `check_discovery_records.py` | Checks decisions marked important. |
| F1 | Tier, rationale, and New project confirmation | Implemented | `check_small_change.py`, `check_feature_records.py` | Feature checker checks confirmations of initial or reassessed New project tiers. |
| F2 | Risk signals block Small change | Project gate | Project CI or hook; `check_small_change.py` checks recorded category | `check_small_change.py` blocks Small change tasks whose Category field records an F2 risk; code/path signals stay in project CI or hooks. |
| F3 | Reassessment and current tier agree | Implemented | `check_feature_records.py` | |
| F4 | Small change record and before/after reproduction | Implemented | `check_small_change.py` | |
| F5 | Incident, urgency, prior notice, rollback, and recovery | Implemented | `check_hotfix_records.py` | |
| F6 | Backfill items, recovery and due times, and overdue warnings | Partial | `check_hotfix_records.py` | Uses the recorded deadline. Concurrent states and the appropriateness of adjustments report unavailable. |
| F7 | One gate references the current specification and scenarios | Partial | `check_feature_records.py` | Supports thin-pointer `Canonical spec` / `Acceptance scenarios` links to non-empty external specs (such as `openspec/changes/*/spec.md`). With PRD scenarios, reports standalone scenario check unavailable. |
| F8 | Three project gates plus feature links to project confirmation and verification | Partial | `check_feature_records.py` | Checks recorded feature links. With no link, feature membership in the project reports unavailable. |
| F9 | One index row per task, valid links, and required sections | Implemented | `check_small_change.py`, `check_feature_records.py`, `check_hotfix_records.py` | |
| F10 | Tier and status agreement and backfill provenance | Implemented | `check_small_change.py`, `check_feature_records.py`, `check_hotfix_records.py` | |
| F11 | Commands, output, full logs, and issue handling status | Implemented | `check_small_change.py`, `check_feature_records.py`, `check_hotfix_records.py` | Use the Small change checker for that tier. Also emits a low-false-positive sanity warning when browser/WebGL/screenshot claims pair with a static/privacy-only command. |
| F12 | Pending state and human reply links | Implemented | `check_feature_records.py`, `check_hotfix_records.py` | `check_hotfix_records.py` scopes F12 to Hotfix tasks only. Supports `Waived post-hoc` with explicit human owner waiver fields (never backdated) while blocking unwaived gaps. |
| F14 | Links and versions for changes to approvals | Partial | `check_feature_records.py` | Checks original and applicable reply links and locates individual materials. Version comparisons report unavailable. |
| F15 | Review inputs and delivered version agree | Implemented | `check_feature_records.py` | Rejects mutable labels such as `latest`; literal agreement reports absent coverage instead of a misleading pass. |
| F16 | Conclusion links and dispositions | Implemented | `check_feature_records.py` | |
| F17 | Both experience ratings, evidence, and correction | Implemented | `check_discovery_records.py` | Reads the project record. |
| F18 | PRD sections, upstream IDs, scenarios, and confirmation | Implemented | `check_discovery_records.py` | |
| F19 | Overview sections, matching pending decisions, and PRD link | Partial | `check_discovery_records.py` | The link check reports unavailable when there is no PRD. |
| F20 | Scale, cost, skills, and alternative | Implemented | `check_discovery_records.py` | Checks the decisions explicitly supplied by the caller. |
| F21 | Main goal, milestone, and evidence for completed milestones | Partial | `check_feature_records.py` | Passes cleanly for explicit lightweight delta specs (`openspec/changes/...`, thin pointers, or declared no standalone PRD); unannotated non-PRD links still report unavailable. |

Checker paths are relative to `tooling/` in a checkout and `scripts/` in a Skill.

## Known gaps

- C2 can accept a top-level disposition covering only TS9 when TS9 and TS10 are listed as orphans. Ambiguous multi-ID top-level entries report unavailable.
- ID separator handling differs between `id_prefix` and `locate_entry`. Neither matches `R1-draft` as `R1` or `M1.1` as `M1`.
- An empty traceability matrix may match a later table if an intervening section has no heading.
- Verify C6–C12 and F2 project gates in the actual project using project CI or hooks (the bundled CLI reports these rules as unavailable when running `piton.py check`).
