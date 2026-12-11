---
name: piton
description: >-
  Apply Piton to assess an existing software project before implementation,
  turn a new idea into a confirmed PRD, install piton/ records, or deliver a
  small change, feature, new project, or hotfix. Use Piton's L0–L3 workflow
  to assess risk, obtain human confirmation, verify behavior, and run an
  independent review and record checks when required.
license: MIT
compatibility: Requires Python 3 (standard library only) and git.
metadata:
  author: daodaolee
  version: "0.3.0"
---

# Piton

Read the [constitution](references/constitution/constitution.md) before routing the task. Load only the workflow and records for the current stage.

## Choose the entry point

- **Existing project without agreed goals**. Read [F22, F19, and F17](references/flow/discovery.md). Inspect visible features and core paths in read-only mode. Inventory what works and what remains incomplete. Align on purpose, users, release form, and observable success. Evaluate requirements against that goal and present the gaps and your recommendation in the overview. Wait for agreement before implementing.
- **New idea**. Follow [F17–F20](references/flow/discovery.md) to assess experience, define a PRD, maintain an overview, and evaluate technology choices. A New project has three human confirmations under [F8](references/flow/lifecycle.md).
- **Task in an onboarded project**. Read its agent instructions and `piton/status.md`. Choose a tier from [F1–F3](references/flow/tiers.md) using the actual risk. Read the [workflow for that tier](references/flow/lifecycle.md).

## Install project records

Check for a Git baseline or backup (C8) before editing. If the project's packaging includes repository-root files, verify exclusions for `piton/`, `AGENTS.md`, and tests in official documentation. For a WeChat Mini Program, see the project's `packOptions.ignore` configuration.

Set `PROJECT` to an existing project directory and run the installer from the Skill directory.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B scripts/install.py --lang en "$PROJECT"
```

Add `--profiles react,nodejs` after selecting those technologies, or `--profiles all` to install the entire reference index. Use `--upgrade` to refresh managed files while preserving records and local edits. Use the matching language edition to upgrade existing projects. Copy `piton/templates/AGENTS.md` to the project root or merge its pointers into the existing file.

## Execute and verify

1. Put the task and tier rationale in `piton/tasks/` and `piton/status.md`. Define observable success and failure before implementation.
2. Apply the [confirmation gates](references/flow/gates.md). For New feature, confirm the increment and scenarios once. For New project, confirm tier, intent and boundaries, and key technology decisions in order. Link explicit human replies before dependent work.
3. Reproduce failures or write failing tests first. Use the reuse ladder in the [record checklist](references/record-checklist.md). For a bug, inspect related callers and tests before changing the shared cause.
4. For New feature and New project, send current approved material and a verifiable change version to a fresh independent reviewer under F15/F16. Include expected load and reproducible evidence. Review affected callers and record concrete counterexamples. Resolve blockers and obtain a recheck covering the delivered version.
5. Run the applicable checks when changing gates or closing a task and record actual output. Fix record defects and rerun. Record checks reported as absent and ensure no `__pycache__` or `.pyc` files remain.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B scripts/check_small_change.py "$PROJECT"
python3 -B scripts/check_feature_records.py "$PROJECT"
python3 -B scripts/check_hotfix_records.py "$PROJECT"
python3 -B scripts/check_discovery_records.py "$PROJECT"
```

For F20 choices or C1 additions, run the discovery checker with `--selection` or `--decision` as applicable. See the [record checklist](references/record-checklist.md) for exact labels, examples, review criteria, and links to all 18 record guides. Use the [technology profiles](references/profiles/README.md) when choosing a stack and [F9–F11](references/flow/record.md) when updating task evidence.
