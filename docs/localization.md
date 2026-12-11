# Localization

Piton's English and Simplified Chinese editions share the same workflow and Python tooling. The Chinese constitution and rule sources govern semantics. English files translate those rules, using the same M, C and F identifiers.

## Choose an edition

| Surface | English | Simplified Chinese |
| --- | --- | --- |
| Repository guide | [README](../README.md) | [中文 README](../README.zh-CN.md) |
| Rules and examples | `en/` | `zh/` |
| Templates | `templates/en/` | `templates/zh/` |
| Record schema | `locales/en.json` | `locales/zh.json` |
| Marketplace skill | `piton` | `piton-zh` |
| Export and release flag | `--lang en` | `--lang zh` |

Use the same language when installing or upgrading a project. Existing Chinese project records remain readable with the Chinese edition. A project uses one record language because field names and status values are part of its record format. The installed manifest selects the default locale for the record checkers. Use `--locale` to override it when checking custom records. Export both skills from the corresponding source templates and keep each skill's directory name equal to its frontmatter name.

## Maintain translations

Update the matching pages and templates when a rule changes. Keep identifiers, paths, command flags, and locale keys stable. Update translated headings and their links together. Add English translations for new checker diagnostics to `tooling/messages.en.json` and preserve their interpolation arguments. Use `<TODO: description>` for English placeholders. Include a minimal example for each format and use the exact labels from the record schema.

Run `python3 -B maintenance/verify.py --max-age-days 90` to check release parity, links, and both generated skills. Compare translated rule text with the source during review.
