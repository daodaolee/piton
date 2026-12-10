<p align="center">
  <img src="docs/assets/piton-logo.png" alt="A hand-drawn climbing piton" width="260" />
</p>

# piton

English · [简体中文](README.zh-CN.md)

Piton is a workflow and Agent Skill for shipping software with AI. It helps you turn an idea into requirements, agree on what success looks like, and verify the result before delivery. You retain control over scope, trade-offs, and release decisions.

Piton scales the process to the risk of the work. A small change gets a short record and verification. A new feature gets a confirmed scope, acceptance scenarios, and an independent review. A new project starts by agreeing on its goals and boundaries. An urgent fix prioritizes recovery and captures the evidence afterward.

## Quick start

**Use Piton as an Agent Skill** with a compatible agent:

```sh
npx skills add daodaolee/piton
```

**Install Piton in an existing project** from a clone of this repository. The installer uses Python's standard library.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/install.py --lang zh /path/to/project
```

The installer adds rules, record templates, and a task directory under `piton/`. Add a reference to `piton/constitution/constitution.md` in the project's agent instructions. Use `piton/templates/AGENTS.md` as a starting point if the project needs an entry file. To add technology guides, pass `--profiles react,nodejs` or `--profiles all`.

The bundled rules, project templates, and Skill instructions are currently available in Simplified Chinese. See the [Chinese guide](README.zh-CN.md) for task records, safe upgrades, and validation commands.

## How it works

Piton has four layers. The [constitution](zh/constitution/constitution.md) defines the ground rules. The [workflow](zh/flow/) defines checkpoints for each type of work. The [examples and record guides](zh/paradigms/) show how to document decisions and evidence. The [templates](templates/zh/), [technology profiles](zh/profiles/), and [record checkers](tooling/coverage.md) put the rules into practice.

For example, a freelance photographer wants to remind clients about unpaid balances. Piton helps the agent clarify when a reminder should go out, turn that decision into acceptance scenarios, and verify how the feature handles a missing email address before delivery. See the [balance-reminder case study](zh/demo/balance-reminder.md).

## Maintenance and releases

Run the repository checks from the project root:

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/verify.py --max-age-days 90
```

See the [architecture](docs/architecture.md), [contribution guide](docs/contributing.md), [changelog](CHANGELOG.md), and [GitHub Releases](https://github.com/daodaolee/piton/releases).

## License

[MIT](LICENSE)
