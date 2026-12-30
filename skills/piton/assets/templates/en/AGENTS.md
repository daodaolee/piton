# Project collaboration

Read the constitution at `piton/constitution/constitution.md` and current progress at `piton/status.md`. These pointers are relative to the project root.

## Project context

- Project name — <TODO: name>
- Stack — <TODO: language, framework, and core dependencies>
- Local verification — <TODO: test, build, and gate commands>

## Workflows

Choose a tier using `piton/flow/tiers.md` and record the evidence. Read the matching section of `piton/flow/lifecycle.md`.

- **Small change**. Local, independently verifiable, and free of F2 risks. Define completion criteria and record verification for later audit.
- **Hotfix**. Live production incident with explicit urgency. Notify before action, report immediately after restoration, and track backfill.
- **New feature**. Expanded system capability or wider impact. Confirm specification and scenarios before implementation. Obtain independent review before delivery.
- **New project**. A standalone system or product. Confirm tier, intent and boundaries, and key technical decisions. Obtain independent review before delivery.

## Read by stage

- Existing project assessment. Start at F22, F19, and F17 in `piton/flow/discovery.md`. Align objective, review requirements, and establish actual progress before proposing implementation.
- New idea. Read F17–F20 and the user experience, PRD, and project overview guides in `piton/paradigms/`.
- Confirmation. Read `piton/flow/gates.md` and the confirmation guide. For New feature, use the specification and scenario guides. For New project, use the intent and decision guides.
- Technology choice. Read F20 and the decision guide. Consult installed `piton/profiles/` or the Skill's `references/en/profiles/README.md`. Check official sources under C5. If the project packages root files, exclude `piton/` through the project's packaging configuration.
- Implementation and delivery. Read F21 for milestones, F9–F11 for evidence, and F15/F16 for independent review. Use the relevant task, verification, review request, and review outcome guides.
- Hotfix follow-up. Read the recovery report guide. For a MUST exception or missing upstream ID, consult the exception or traceability guide.

## Lean mode (4-lever fast path)

Keep ceremony low and SNR high (see `piton/README.md`): (1) one-line human confirmation before behavior/permission/release changes (use `Waived post-hoc` for retroactive audits—never backdate); (2) red-green counterexample tests + real runtime/browser proof; (3) clean-context / cross-model adversarial review; (4) `--base` diff-triggered CI gate so code changes cannot silently skip task registration. If the repo already has `openspec/` or ADR specs, link them via `Canonical spec` thin pointers in `specification.md` with zero copy-paste.

## Implementation and review

Omit unnecessary additions. Reuse project code before using standard-library or platform features, then installed dependencies, and write the smallest maintainable change. Preserve validation, data integrity, safety, accessibility, and user requirements. For bugs, find affected callers and tests before implementing; after fixing a bug or replacing an old architecture/pattern, check for stale bad patterns or deprecated examples elsewhere in the repo that future agents might copy, and clean them up or mark an explicit retention exception. When the same class of defect recurs a second time or more, assess encoding it as a static rule, lint check, unit test, or validation script rather than piling verbal reminders into `AGENTS.md` or docs (M1). Independent review checks callers outside the diff, stale bad patterns, recurring-issue hard-check candidates, expected load, and concrete counterexamples. Give the location, issue, smallest fix, and consequence, and list unexamined scope.

## Records and checks

- Tasks use `piton/tasks/<numeric-id>.md` and the matching template under `piton/templates/`.
- Feature material lives in `piton/tasks/<id>/specification.md`, `scenarios.md`, and `confirmations/`.
- Project material uses `piton/project.md`, `piton/overview.md`, and `piton/traceability.md`. Store project confirmation files as `tier.md`, `intent.md`, and `tech.md` under the project task's `confirmations/`.

Set `PITON_SCRIPTS` to the source checkout's `tooling/` or the installed Skill's `scripts/`. Prefer the unified CLI (`piton.py new-task`, `review-bundle`, `check`), or run the individual checkers from the project root and record their results.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B "$PITON_SCRIPTS/piton.py" check . --base main
python3 -B "$PITON_SCRIPTS/check_small_change.py" .
python3 -B "$PITON_SCRIPTS/check_feature_records.py" .
python3 -B "$PITON_SCRIPTS/check_hotfix_records.py" .
python3 -B "$PITON_SCRIPTS/check_discovery_records.py" .
```
