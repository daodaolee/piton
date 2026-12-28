# Changelog

This file records user-visible changes and upgrade notes. See [decisions.md](decisions.md) for the original design history.

## 0.6.0 (2026-12-28)

### Added

- **External Engine & Thin-State Repository Support**: Downstream repos can keep only project state (`piton/constitution.md`, `piton/status.md`, `piton/tasks/**`, `piton/.piton-manifest.json`, and optional `piton/templates/delta-spec.md` / `piton/README.md`) without vendoring `piton/scripts/`, `piton/flow/`, `piton/paradigms/`, `piton/locales/`, or generic templates. `piton.py check` now accepts `--lang <en|zh>`, recognizes both `lang` and `language` plus `engine_mode: "external"` (and omitted `managed_files`) in `.piton-manifest.json`, falls back cleanly to built-in locales without warnings, and `new-task` falls back to built-in tier templates when `piton/templates/<tier>/` is absent. Added `install.py --external` for thin-state initialization while preserving `engine_mode` across upgrades.
- **GitHub Composite Action (`action.yml`)**: Run Piton directly in CI via `uses: daodaolee/piton@v0.6.0` with `path`, `base`, `today`, and `lang` inputs. Uses runner `python3` (>= 3.9) with zero third-party action dependencies, passes all inputs safely through `env:` (no `${{ inputs.* }}` interpolation in `run:`), and documents `fetch-depth: 0` when `base:` is set.
- **Minimal Zero-Dependency `pyproject.toml`**: Install or run Piton directly from Git via `uvx --from git+https://github.com/daodaolee/piton.git@v0.6.0 piton check .` (or `pipx` / `pip install git+...`) with zero runtime dependencies and bundled locales/templates resolved cleanly from any working directory.

### Changed

- Full vendoring (`install.py` and `skills/piton/`) and local `piton/locales/<lang>.json` override/auto-fill behavior remain 100% backward compatible for offline or single-repo setups.

## 0.5.0 (2026-12-28)

### Added

- **Anti-Silent-Skip Diff Gate (`--base <git-ref>`)**: Added `tooling/diff_gate.py` wired into `piton.py check`, `check_feature_records.py`, and `check_small_change.py` (100% optional and backward-compatible when `--base` is omitted). Fails loudly when substantive runtime/code paths change since `<base>` without an added or updated task row in `piton/status.md`, unless explicitly waived via `--allow-untracked` or a commit `Piton-Waive: <reason>` trailer. Configurable via `--code-glob` or optional `diff_gate` in `piton/.piton-manifest.json` (preserved across upgrades).
- **Lean Mode / 4-Lever Fast Path & Installed `piton/README.md`**: Added `templates/{en,zh}/README.md` (installed directly to `piton/README.md`) and documented the 4-lever fast path prominently across `SKILL.md`, `README*`, and project `AGENTS.md` templates.
- **Zero Double-Entry Thin Pointers for Canonical Specs (`openspec/`, ADRs)**: Added `Canonical spec` (`权威规格`) support in `specification.md` and `scenarios.md`. Valid non-empty linked specs satisfy `F7`/`C12`/`F15` without copy-pasting bodies, and `specification.md` can also link `Acceptance scenarios` directly to the canonical spec.
- **First-Class Post-Hoc Retrospective & Risk-Waiver Slot (No Backdating)**: Added `Gate status = Waived post-hoc` (`已事后豁免`) and `Post-hoc gap and waiver` (`事后补录与风险豁免`) schema, paradigms, bilingual templates, and strict F12/F8 validation (requiring missing pre-impl gate, real date, human confirmer, `Source type = Human reply`, resolvable reply link, verbatim quote, waived scope, residual risk, and non-backdating guarantee; rejects AI self-waivers and unwaived gaps).
- **Verification Evidence Sanity Hint (`F11` / `C4`)**: Emits a low-false-positive warning when a verified entry claims browser/WebGL/screenshot/UI verification or names a different `*.mjs` QA script while `Command` only invokes a static lint/format/privacy command.

### Changed

- **Deduplicated Cross-Tier `F12` Ownership**: Scoped `check_hotfix_records.py`'s `F12` check to Hotfix tasks only (leaving Feature/Project `F12` to `check_feature_records.py`) and documented ownership clearly in checker output.
- **Higher-SNR `F21` for Lightweight Delta Specs**: `check_feature_records.py` now reports a crisp pass when `Main goal` links an explicit lightweight delta spec (`openspec/changes/...`, thin-pointer spec, or declared `no standalone PRD` / `无独立 PRD`) instead of emitting noisy `UNAVAILABLE | F21` warnings, while still failing broken or missing links.

## 0.4.0 (2026-12-14)

### Added

- Unified pure-stdlib CLI (`tooling/piton.py` / `scripts/piton.py`) with `install`, `new-task` (template-driven scaffolding and `status.md` sync), `review-bundle` (clean F15 read-only review handoff + immutable `worktree-diff` hash), and `check` (runs all four record checkers, supports `--json`, and lists unavailable project-level `[Script]` gates).
- Manifest `constitution_version` tracking alongside `kit_version`, plus `--strict` upgrade mode (exit code `3` when locally modified managed files are skipped) and automatic `--lang` inheritance on `--upgrade`.

### Changed

- **Unified bilingual marketplace Skill (`piton`)**: Consolidated `skills/piton/` and `skills/piton-zh/` into a single `skills/piton/` package (`npx skills add daodaolee/piton`) with an English primary `SKILL.md` (including bilingual triggers and negative triggers), a single copy of `scripts/`, `references/coverage.md`, and isolated `en`/`zh` references, templates, and locales. **Migration**: users who previously installed `piton-zh` should switch to `npx skills add daodaolee/piton`; existing Chinese projects remain 100% compatible via `--lang zh` and `--upgrade`.
- Narrowed F2 cross-module escalation so pure low-risk bug fixes with caller updates (touching no other risk categories and verified under C4/F4) may remain Small change, while `check_small_change.py` blocks Small change tasks with recorded F2 risk categories.
- Tightened F12 (confirmed gates now require human reply links for every asked question) and F15 (rejects mutable version labels such as `latest` / `HEAD` / `最新版`, supports uncommitted `worktree-diff` hashes under C8, adds cross-host review handoff protocol, and avoids emitting a misleading `PASS | F15` alongside unavailable coverage).
- Initial `status.md` templates now ship cleanly without dummy placeholder rows, and English L2 paradigms have been backfilled with format pitfalls and examples.

### Fixed

- `record_io.py`: added a two-state fenced code block parser, caught embedded `<TODO:...>` placeholders inside `Command`/`Output` without breaking real log outputs, and added clear cross-language locale errors.
- `install.py`: portable fallback when `hardlink_to` is unsupported (with cleanup on write errors), bytecode filtering in `source_files()`, and explicit `--profiles` narrowing from `all` with stale profile hash pruning.
- `export_skill.py --check` ignores `.DS_Store` files; removed dangling main-repo `maintenance/` and `zh/profiles/` paths from bundled Chinese references and templates; defaulted bilingual CLI help output to English in `messages.py`.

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
