# Piton Workspace Guide (Lean Mode & 4-Lever Fast Path)

This directory holds your project's Piton rules, templates, and task records (`status.md` + `tasks/`).

## Lean Mode: 4-Lever Fast Path

Keep ceremony low and signal-to-noise high. For most feature or production changes, enforce these four high-ROI levers instead of spawning redundant prose:

1. **One-line human confirmation before behavior, permission, or release changes**: freeze scope once before coding (F7/F12). Never fabricate or backdate approvals.
2. **Red-green counterexample tests + real runtime/browser proof**: capture a failing test or reproduction before the fix, then record the exact command and key output that proves the fix (C4/F11).
3. **Clean-context / cross-model adversarial review (highest-ROI lever)**: generate an immutable bundle with `piton.py review-bundle` and send it to a fresh read-only reviewer (F15/F16).
4. **`--base` diff-triggered CI gate**: run `piton.py check . --base origin/main` in CI or before merging so substantive code changes cannot silently skip `piton/status.md` registration and F7/F15/F16 checks.

## Zero Double-Entry with External Specs (`openspec/`, ADRs, Issues)

If your repo already maintains a canonical spec (for example `openspec/changes/<id>/spec.md` or an ADR), do **not** copy-paste its body into `piton/tasks/<id>/`. Use a thin pointer in `specification.md`:

```text
Material version = v1
Specification change = Increment
Canonical spec = [Change Spec](../../../openspec/changes/my-change/spec.md)
Acceptance scenarios = [Change Scenarios](../../../openspec/changes/my-change/spec.md)
```

In `tasks/<id>.md`, reference the canonical spec under `Main goal` (or declare `no standalone PRD`) so F21 verifies the link cleanly without noisy PRD warnings.

## Retroactive Audits: Post-Hoc Gap & Waiver (No Backdating)

When code was implemented before a pre-implementation confirmation gate, **never backdate** `Gate status = Confirmed`. Set `Gate status = Waived post-hoc` in `confirmations/feature.md` and record a `Post-hoc gap and waiver` entry with the missing gate, waiver date, human owner, `Source type = Human reply`, resolvable reply link, verbatim quote, waived scope, residual risk, and non-backdating guarantee.

## Common Commands

```sh
export PYTHONDONTWRITEBYTECODE=1
# Run all four record checkers + --base diff gate against main:
python3 -B "$PITON_SCRIPTS/piton.py" check . --base main
# Scaffold a new task and append to piton/status.md:
python3 -B "$PITON_SCRIPTS/piton.py" new-task . --tier feature --title "Short title"
# Build a clean read-only review bundle with an immutable version hash:
python3 -B "$PITON_SCRIPTS/piton.py" review-bundle . --task 1
```
