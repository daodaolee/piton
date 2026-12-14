# Architecture

Piton maintains one workflow in two languages and distributes it through the project installer and standalone Agent Skills.

## Four layers

- **L0**. The constitution defines M1–M6 and C1–C13. Only humans amend these rules. `maintenance/constitution/build.py` generates the authoritative Chinese text. The English edition carries the same identifiers.
- **L1**. Five workflow pages cover F1–F22, from risk-based tier selection through confirmation, review, discovery, and existing-project assessment.
- **L2**. Eighteen record guides show required fields and minimal examples. Both editions use the same balance-reminder case study.
- **L3**. Technology profiles, locale dictionaries, templates, and standard-library Python tooling put the workflow into use.

## Source and distribution

| Path | Role |
| --- | --- |
| `en/`, `zh/` | Constitution, workflow, record guides, profiles, and a repository case study |
| `templates/<lang>/` | Agent entry, status overview, and templates for all four tiers |
| `locales/<lang>.json` | Record field names and values shared by templates and checkers |
| `templates/skill/` | Unified bilingual Agent Skill entry (`SKILL.md`) and checklist |
| `tooling/` | Unified CLI (`piton.py`), installer, exporter, record checkers, coverage, and fixtures |
| `skills/piton/` | Generated single bilingual marketplace package |
| `maintenance/`, `docs/`, `decisions.md` | Source maintenance, checks, and project history |

The installer copies one language's L0–L2 files, templates, and locale into the target project's `piton/`. Technology profiles are opt-in. It tracks managed files by hash and preserves local edits during normal upgrades. Status and task records belong to the project.

The exporter bundles the unified `SKILL.md`, one copy of `scripts/` (including `piton.py`, installer, and four checkers), `references/coverage.md`, `references/record-checklist.md`, and both `en` and `zh` editions under `references/<lang>/`, `assets/locales/`, and `assets/templates/<lang>/`. The scripts resolve resources from the source checkout or from the packaged Skill layout, allowing a standalone Skill to work without the main repository. See [localization](localization.md) for language and upgrade behavior.
