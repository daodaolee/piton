# Changelog

This file records user-visible changes and upgrade notes. See [decisions.md](decisions.md) for the original design history.

## 0.3.0 (2026-12-11)

### Added

- English rules, record guides, technology profiles, examples, project templates, record schema, and standalone Agent Skill.
- Both languages can be installed, checked, upgraded, exported, and packaged. CI verifies translation structure and both generated Skill directories.

### Changed

- The marketplace Skill `piton` delivers the English edition. Select `piton-zh` for the Simplified Chinese edition. Existing Chinese projects retain their record format by upgrading with `--lang zh`.
- English is the default repository guide. The complete Chinese guide is in `README.zh-CN.md`.

### Fixed

- The installer and exporter skip macOS Finder's `.DS_Store` files.

## 0.2.0 (2026-12-10)

- Renamed `harness-sop-kit`, the `harness-sop` Skill, and the `harness/` workspace to `piton` to avoid ambiguity with agent harnesses. Added the hand-drawn logo.
- Added the generated marketplace Skill under `skills/piton/`, installable with `npx skills add`. Verification checks the directory against its source byte for byte.
- Added `--upgrade`, `--force-upgrade`, and `piton/.piton-manifest.json` for managed rules and templates. Normal upgrades retain local edits. Both upgrade modes retain `status.md` and task records.
- Expanded the project entry and Skill checklist with the reuse ladder, affected caller checks, and concrete counterexamples for independent review.
- Added `export_skill.py --check` and tests for the project and Skill entry points.
- Added full maintenance verification, version and bytecode checks, profile review age warnings, release archives with checksums, a field observation log, and CI.

## 0.1.0 (2026-12-09)

- Introduced the Chinese L0–L3 workflow with constitution v0.6.0, F1–F22, eighteen record guides, technology profiles, and four tier templates.
- Added the installer, four standard-library record checkers, and standalone Agent Skill exporter.
