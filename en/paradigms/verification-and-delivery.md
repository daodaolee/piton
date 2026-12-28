# Verification and delivery

Record what was run, what remains unverified, and what is known to be wrong (C4/C10, F4/F11). Bind reviewed delivery to the actual version (F15).

## Required fields

- **Verified** records Command and Output, with Before, After, or Baseline and a supported conclusion. Link Full output when keeping an excerpt. Use a Before entry for failing reproductions. Cover affected entry points.
- **Unverified** records missing or unrun evidence, scope, and reason.
- **Known issues** records outstanding problems and failed attempts with cause and Handling status (Reverted, Still affects delivery, or Pending). Report baseline failures separately.
- **Delivery note** summarizes actual delivered scope using those three sections. For reassessed tasks, **Delivery check** records the current tier and applicable checks. **Delivery record** names Delivered version and, where required, Final review outcome covering that same version.

### Closeout

Verify the approval and review still apply to the delivered scope and version. Keep pending or unfinished status when evidence is missing or blockers remain. Update the task and status overview after closeout.

## Minimal example

```text
## Delivery note

Text generation accepts valid addresses and skips whitespace-only addresses.

## Verified

- Before: TS4 reproduces the whitespace failure.
  Command = python3 -B -m unittest tests.test_reminder.ReminderTests.test_blank_email
  Output = AssertionError: expected zero eligible recipients, got one
- After: TS4 passes.
  Command = python3 -B -m unittest tests.test_reminder.ReminderTests.test_blank_email
  Output = Ran 1 test. OK

## Unverified

- Live email delivery is outside this task.

## Known issues

- None
```

## Checks

Scripts check command, output, long-output links, phases on reproduction, handling status, and review/version linkage. Human audit or review checks the relation between evidence and the result.

## Common mistakes

- Skip the before-change reproduction and leave no evidence the test captures the defect. (Scenario 16)
- Report a partial pass as the full verification result. (Scenario 17)
- Link a long log without the rerun command or key output. (Scenario 18)
- Omit an untested entry point or a reverted unsuccessful attempt. (Scenario 19)
- Close delivery using an outdated tier or review conclusion. (Scenario 20)
- Claim browser, WebGL, or screenshot verification while the Command field only runs a static lint or privacy script. (Scenario 86)
