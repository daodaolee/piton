<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/piton-logo-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/piton-logo.png" />
    <img src="docs/assets/piton-logo.png" alt="A hand-drawn climbing piton" width="180" />
  </picture>
</p>

# piton

English · [简体中文](README.zh-CN.md)

Piton is a workflow and Agent Skill for shipping software with AI. It helps you turn an idea into requirements, agree on what success looks like, and verify the result before delivery. You retain control over scope, trade-offs, and release decisions.

Piton scales the process to the risk of the work. A small change gets a short record and verification. A new feature gets a confirmed scope, acceptance scenarios, and an independent review. A new project starts by agreeing on its goals and boundaries. An urgent fix prioritizes recovery and captures the evidence afterward.

## Quick start

**Start with one sentence to your AI.** Paste this into your coding agent if you do not want to run commands by hand:

> Install and follow the `piton` skill from https://github.com/daodaolee/piton, then assess this project or refine my idea before changing any code.

Once the Skill is installed, trigger it with a single sentence such as *"Use piton to assess this repo before we code"* or *"Use piton for this new feature: ..."*.

**Use Piton as an Agent Skill** with a compatible agent.

```sh
npx skills add daodaolee/piton
```

The single `piton` Skill bundles both English and Simplified Chinese rules, templates, record schemas, and the unified pure-stdlib CLI (`scripts/piton.py`). Pass `--lang en` or `--lang zh` when initializing a project. (Former `piton-zh` users can switch directly to `piton` while upgrading existing Chinese projects with `--lang zh`.)

**Install Piton in an existing project** from a clone of this repository. The installer uses Python's standard library.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/install.py --lang en /path/to/project
```

The installer adds rules, record templates, and a task directory under `piton/`. Add a reference to `piton/constitution/constitution.md` in the project's agent instructions. Use `piton/templates/AGENTS.md` as a starting point if the project needs an entry file. To add technology guides, pass `--profiles react,nodejs` or `--profiles all`.

To upgrade an English project, add `--upgrade` to the same command. Existing Chinese projects use `--lang zh` for upgrades. Put each task in `piton/tasks/<id>.md` and add a row in `piton/status.md`. The [task record guide](en/paradigms/task-record.md) shows the format.

Run checks from the clone with the project path (prefer the unified CLI `piton.py`, or run individual checkers). Add `--base main` in CI or before merging so substantive code changes cannot silently skip `piton/status.md` registration. With an installed Skill, use `scripts/` in place of `tooling/`.

```sh
python3 -B tooling/piton.py check /path/to/project --base main
python3 -B tooling/piton.py new-task /path/to/project --tier feature --title "Short title"
python3 -B tooling/piton.py review-bundle /path/to/project --task 1
```

## Lean Mode: 4-Lever Fast Path

Piton keeps ceremony low and signal-to-noise high (also shipped in installed `piton/README.md`):

1. **One-line human confirmation** before behavior, permission, or release changes—use `Waived post-hoc` for retroactive audits instead of backdating.
2. **Red-green counterexample tests + real runtime/browser proof** with command-to-claim evidence sanity hints.
3. **Clean-context / cross-model adversarial review** (highest-ROI lever, locked to an immutable version via `review-bundle`).
4. **`--base` diff-triggered CI gate** so unregistered runtime/code diffs fail loudly instead of silently skipping F7/F15/F16.

Already using `openspec/changes/*/spec.md` or ADRs? Use a 4-line thin pointer (`Canonical spec` + `Acceptance scenarios`) in `specification.md` for zero double-entry.

## How it works

Piton has four layers. The [constitution](en/constitution/constitution.md) defines the ground rules. The [workflow](en/flow/) defines checkpoints for each type of work. The [examples and record guides](en/paradigms/) show how to document decisions and evidence. The [templates](templates/en/), [technology profiles](en/profiles/), and [record checkers](tooling/coverage.md) put the rules into practice.

For example, a freelance photographer wants to remind clients about unpaid balances. Piton helps the agent clarify when a reminder should go out, turn that decision into acceptance scenarios, and verify how the feature handles a missing email address before delivery. See the [balance-reminder case study](en/demo/balance-reminder.md).

## Maintenance and releases

Run the repository checks from the project root.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/verify.py --max-age-days 90
```

See the [architecture](docs/architecture.md), [contribution guide](CONTRIBUTING.md), [localization guide](docs/localization.md), [changelog](CHANGELOG.md), and [GitHub Releases](https://github.com/daodaolee/piton/releases).

## License

[MIT](LICENSE)
