# Maintaining Piton

This repository is the source for Piton's L0–L3 workflow, the project installer, and both packaged Agent Skills. Before editing, read the [constitution](en/constitution/constitution.md), its [authoritative Chinese text](zh/constitution/constitution.md), [architecture](docs/architecture.md), and [contribution guide](docs/contributing.md).

- Keep the four layers. Only humans amend the constitution. Keep the decision log append-only and ask the maintainer to approve new wording before appending.
- For changes to L1 rules or L2 guides, add supporting scenarios under `maintenance/` first, then update the rules and traceability. Keep English and Chinese editions aligned under the [localization contract](docs/localization.md).
- Follow C5 for technology profiles. Verify official source text before adding claims. Keep version numbers out of profile prose.
- Preserve check semantics and fixture assertions. Both installers and standalone Skills must work with the standard library.
- Work on a new branch, stage explicit paths, and obtain authorization before committing, pushing, resetting destructively, or cleaning. Use `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` for Python commands. Verify bytecode cleanup.
- Generate the marketplace directories from source. Do not edit them directly.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B tooling/export_skill.py --lang en skills/piton --force
python3 -B tooling/export_skill.py --lang zh skills/piton-zh --force
python3 -B maintenance/verify.py --max-age-days 90
```
