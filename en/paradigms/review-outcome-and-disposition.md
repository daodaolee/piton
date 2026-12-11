# Review outcomes and dispositions

Record the independent review result, issues, and recheck evidence (F15–F16).

## Required fields

- **Current status** follows [task status](task-record.md). Capture waiting and timeout details and link a fresh review if resumed. Use Unfinished for open blockers after review.
- **Review outcome** links the returned independent result. Record when review or the specified check is unavailable. **Change version** matches what was actually reviewed and [delivered](verification-and-delivery.md).
- Under **Issue**, give every finding a stable ID, concrete trigger, location, evidence, and delivery impact. **Disposition decision** gives the decision and confirmed scenario. If evidence cannot resolve a specification disagreement, link the human's ruling (M3).
- **Disposition status** identifies Rechecked or Confirmed only with a matching link. **Recheck evidence** names the actual version, scenario, and evidence. Record pending recheck explicitly.

## Minimal example

```text
Current status = Unfinished
Review outcome = Whitespace-only addresses still reach the send path.
Change version = <TODO: reviewed commit>

## Issue

- P1 [Original finding](evidence/review.md#P1). A row with a space in the email field reaches the mail call.
  Disposition decision = Trim the address and add TS4.
  Disposition status = Pending
```

After the independent reviewer rechecks the fix, add the new conclusion and link its evidence and version. Preserve the original finding.

## Checks

Scripts check the result link, status, and evidence links and compare the delivered version. Review confirms actual coverage and the disposition of remaining issues. A change after review can require a new recheck.

## Common mistakes

- Replace the original findings and disposition evidence with the final outcome. (Scenario 30)
- Record a disagreement without the disputed scenario, evidence, or human ruling. (Scenario 31)
- Link a review request without recording that it is waiting or timed out. (Scenario 32)
- Omit a remaining blocker when the outcome returns. (Scenario 33)
