# Contributing

Use this guide when changing Piton rules, translations, templates, or tooling.

## Change the source

1. Only humans amend the constitution. When authorized, edit the source files in `maintenance/constitution/` and regenerate the Chinese text with `python3 -B maintenance/constitution/build.py`. Sync the English translation.
2. For L1 or L2 changes, add supporting scenarios in the matching maintenance directory before changing rule text, record guides, traceability, or the page index. Follow [localization](localization.md) for parallel pages.
3. Check official sources before changing technology claims under C5. Update the verified date after checking. Keep profiles within 30 lines and omit version numbers from prose.
4. Keep the installer and checkers runnable in the checkout and both exported layouts with the Python standard library. Preserve the checks and fixture assertions.
5. Add maintainer-approved decisions at the end of `decisions.md`. Reference the decision being reversed when applicable.

## Verify a change

Run from the repository root. The verification entry point also runs in CI.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/export_skill.py --lang en skills/piton --force
python3 -B tooling/export_skill.py --lang zh skills/piton-zh --force
python3 -B maintenance/verify.py --max-age-days 90
```

Verification covers the L0–L3 checks, locale and documentation parity, tooling tests, package drift checks, Skill version metadata, and bytecode checks. Run an individual checker when debugging. Log field observations in `maintenance/field-notes.md`.

## Build release assets

Version both Skills from the root `VERSION`. After the worktree is clean, build the archives and verify their checksums before publishing.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B maintenance/release.py --lang en --tag "v$(cat VERSION)"
python3 -B maintenance/release.py --lang zh --tag "v$(cat VERSION)"
```

Each command creates a tarball, ZIP, and SHA-256 checksum file in `dist/`. The archive directories use the corresponding [Agent Skills](https://agentskills.io/specification) names. Tagging and publishing are separate actions.
