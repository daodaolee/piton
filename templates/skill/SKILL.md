---
name: piton
description: >-
  Guides AI-assisted software delivery with Piton (L0–L3): assesses existing
  projects' objectives and requirement soundness before coding (F22), turns
  ideas into confirmed PRDs (F17–F20), enforces risk-based tiering and human
  confirmation gates, runs clean-context independent reviews (F15/F16), and
  validates project records with bundled pure-stdlib scripts (EN and ZH).
  Use when the user asks to apply Piton, assess an existing repo or
  requirements before implementation, initialize piton/, or run a task through
  L0–L3 SOP gates (用 piton / 岩钉 / SOP 评估已有项目、梳理需求、新功能、新项目、接入 piton).
  Do not use for one-off Q&A, general explanations, or trivial single-line
  edits when the user explicitly opts out of workflow records.
license: MIT
compatibility: Requires Python 3 (standard library only) and git.
metadata:
  author: daodaolee
  version: "0.6.0"
---

# Piton

Piton bundles L0–L3 rules, English and Simplified Chinese templates/locales, and pure-stdlib Python tooling in one Skill.

> **Language isolation**: Read **only** `references/en/` for English projects or `references/zh/` for Simplified Chinese projects—never load both editions into context. Read only the rules and guides needed for the current stage.

## 1. Choose the entry point

Read the constitution first ([EN](references/en/constitution/constitution.md) · [ZH](references/zh/constitution/constitution.md)), then pick one path:

1. **Existing project without agreed goals** → Read **F22, F19, F17** ([EN](references/en/flow/discovery.md) · [ZH](references/zh/flow/discovery.md)).
   - Inspect visible features and core paths in **read-only mode** first (do not lead with style nits or rewrites, and **do not run `install` or edit code** until goals align).
   - Align on purpose, target users, release form, and observable success; evaluate existing requirements against that objective (flag shell features, conflicting users, broken loops, untested make-or-break assumptions).
   - Present a one-screen F19 overview with a clear recommendation and wait for owner decisions.
2. **New idea** → Follow **F17–F20** to assess experience, define a confirmed PRD, maintain an overview, and check technology choices. A New project requires three ordered human confirmations under **F8** ([EN](references/en/flow/lifecycle.md) · [ZH](references/zh/flow/lifecycle.md)).
3. **Task in an onboarded project** → Read the project's `AGENTS.md` and `piton/status.md`, choose a tier under **F1–F3** ([EN](references/en/flow/tiers.md) · [ZH](references/zh/flow/tiers.md)), and follow its workflow in `flow/lifecycle.md`.

## 2. Lean Mode: 4-Lever Fast Path & zero double-entry

Keep paperwork lean and signal-to-noise high. Focus on the four highest-ROI levers (also documented in installed `piton/README.md`):

1. **One-line human confirmation** before behavior, permission, or release changes (F7/F12). For retroactive audits, use `Gate status = Waived post-hoc` + `Post-hoc gap and waiver` with explicit human owner source & date—never backdate `Confirmed`.
2. **Red-green counterexample tests + real runtime/browser proof** (C4/F11). Verify each entry's `Command` actually matches its claim (checkers warn if browser/WebGL/screenshot claims pair with a lint/privacy-only command).
3. **Clean-context / cross-model adversarial review** (highest-ROI lever, F15/F16).
4. **`--base` diff-triggered CI gate**: run `piton.py check "$PROJECT" --base origin/main` so substantive code changes cannot silently skip `piton/status.md` registration and F7/F15/F16 checks.

- **Zero double-entry with `openspec/` or ADRs**: Keep `specification.md` (and optionally `scenarios.md`) as a 3–4 line thin pointer (`Material version`, `Specification change`, `Canonical spec = [Spec](...)`, `Acceptance scenarios = [Spec](...)`). `check_feature_records.py` validates the linked non-empty file directly and skips noisy PRD warnings on lightweight delta specs.

## 3. Execution checklist

```text
SOP Progress:
- [ ] Step 1: Route entry point (F22 existing audit / F17–F20 new idea / F1–F3 tiering)
- [ ] Step 2: Verify Git baseline/backup (C8) & packaging exclusions; install piton/ only after alignment
- [ ] Step 3: Clear confirmation gates (F7 feature once / F8 project x3; F12 human reply or honest post-hoc waiver)
- [ ] Step 4: Reproduce failure / write failing test (C4) -> reuse ladder minimal fix (C1/C6/C7) -> run checks
- [ ] Step 5: Independent read-only review for New feature / New project (F15/F16) and recheck blockers
- [ ] Step 6: Run scripts/piton.py check --base <ref> (EXIT 0), report unavailable project gates honestly, verify no __pycache__
```

## 4. Install, scaffold, and verify (unified CLI)

Before modifying business code: (1) confirm a Git baseline or backup (C8); (2) if the project's build packages repository-root files (for example mini-program or static-site bundlers), configure official exclusions for `piton/`, `AGENTS.md`, and tests.

Set `PITON` to `<this-skill-dir>/scripts/piton.py` and run from any working directory:

```sh
export PYTHONDONTWRITEBYTECODE=1
# Install project records (pass --lang en or --lang zh on fresh install):
python3 -B "$PITON" install --lang en "$PROJECT"
# Or initialize a thin-state repo (project state only; pair with external engine / CI action):
python3 -B "$PITON" install --external --lang en "$PROJECT"
# Add technology profiles after selection (--profiles react,nodejs or --profiles all):
python3 -B "$PITON" install --lang en --profiles react,nodejs "$PROJECT"
# Safely upgrade managed files (auto-inherits language; add --strict to exit 3 on skipped edits):
python3 -B "$PITON" install --upgrade "$PROJECT"
# Scaffold a task from tier templates (falls back to built-in templates in thin-state repos):
python3 -B "$PITON" new-task "$PROJECT" --tier feature --title "Short task title"
# Run all four record checkers + anti-silent-skip diff gate against main (optional --lang en|zh):
python3 -B "$PITON" check "$PROJECT" --base main
```

For multi-repo / CI setups without vendoring rules or scripts, call the external engine directly via GitHub Actions (`uses: daodaolee/piton@v0.6.0` with `fetch-depth: 0` when using `base:`) or `uvx --from git+https://github.com/daodaolee/piton.git@v0.6.0 piton check . --base origin/main`.

After first install, copy `<PROJECT>/piton/templates/AGENTS.md` to the project root (or merge its pointers into an existing `AGENTS.md`). For F20 technology choices or C1 additions, pass `--selection <rel-path>` or `--decision <object> <rel-path>` to `check`. Use `--code-glob` or `--allow-untracked` to customize the `--base` diff gate.

## 5. Independent review & cross-host fallback (F15/F16)

For **New feature** and **New project** delivery:

1. Generate a clean review input bundle and immutable change version (uses `commit:<sha>` when clean, or `worktree-diff:<sha256>@<head>` when uncommitted so you never violate C8 by committing without authorization; never use `latest` or `HEAD`):
   ```sh
   python3 -B "$PITON" review-bundle "$PROJECT" --task <id>
   ```
2. **If your host supports fresh read-only subagents**: dispatch the bundle to a clean-context read-only reviewer (exclude superseded drafts and self-assessment).
3. **If your host cannot launch an independent subagent**: hand the generated bundle to the user to run in a separate independent session. Keep task status `Pending review` until an independent outcome is recorded—**never substitute same-context self-review**.
4. Resolve blocking findings (`P1`, `P2`, ...), re-verify, and obtain an independent recheck covering the delivered version before marking `Delivered`.

## 6. Honest check reporting

- `piton.py check` validates `piton/` records and explicitly lists constitution/flow `[Script]` rules that depend on project CI or hooks (C6–C12, F2 code signals). **Exit 0 means record checks passed—never claim unavailable project gates passed.** See [coverage.md](references/coverage.md) for exact script coverage and known gaps.
- Fix record defects honestly (never fabricate outputs or weaken assertions) and verify zero `__pycache__` / `.pyc` leftovers.

## 7. Progressive references

- **English edition**: [constitution](references/en/constitution/constitution.md) · [discovery (F17–F22)](references/en/flow/discovery.md) · [tiers (F1–F3)](references/en/flow/tiers.md) · [lifecycle (F4–F8)](references/en/flow/lifecycle.md) · [record (F9–F11)](references/en/flow/record.md) · [gates (F12–F16)](references/en/flow/gates.md) · [profiles](references/en/profiles/README.md)
- **Chinese edition**: [宪法](references/zh/constitution/constitution.md) · [需求与接手](references/zh/flow/discovery.md) · [定档](references/zh/flow/tiers.md) · [四档流程](references/zh/flow/lifecycle.md) · [留痕](references/zh/flow/record.md) · [关口与评审](references/zh/flow/gates.md) · [能力条目](references/zh/profiles/README.md)
- **Checklists & coverage**: [Record & review checklist](references/record-checklist.md) (reuse ladder, format pitfalls, review criteria, all 18 paradigm links) · [Automated check coverage](references/coverage.md)

## 8. Examples

- **Example A (Existing project F22)**: User says *"Use piton to assess `./my-app`"* → inspect user-facing screens and core paths read-only, summarize real progress and requirement gaps against the objective, ask 3 focused alignment questions with recommendations, and wait for agreement before installing `piton/` or editing code.
- **Example B (New feature F7/F15)**: Confirm `specification.md` v1 and `scenarios.md` v1 with human replies on every question → write failing tests → implement minimal change along the reuse ladder → run `piton.py review-bundle` for an immutable `worktree-diff` version → obtain fresh independent review & recheck → run `piton.py check` and report any unavailable project CI gates.
