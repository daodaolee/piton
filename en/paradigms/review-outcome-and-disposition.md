# Review outcomes and dispositions

Record the independent review result, issues, and recheck evidence (F15–F16).

## Required fields

- **Current status** follows [task status](task-record.md). Capture waiting and timeout details and link a fresh review if resumed. Use Unfinished for open blockers after review.
- **Review outcome** links the returned independent result. Record when review or the specified check is unavailable. **Change version** matches what was actually reviewed and [delivered](verification-and-delivery.md).
- Under **Issue**, give every finding a stable ID, concrete trigger, location, evidence, and delivery impact. **Disposition decision** gives the decision and confirmed scenario. If evidence cannot resolve a specification disagreement, link the human's ruling (M3).
- **Disposition status** identifies Rechecked or Confirmed only with a matching link. **Recheck evidence** names the actual version, scenario, and evidence. Record pending recheck explicitly.

### Format pitfalls

- Never overwrite an earlier review outcome or finding when rechecking; append the recheck outcome with its new **Change version** and keep the original `P1/P2...` finding and reproduction intact.
- Use exact **Disposition status** values (`Pending`, `Rechecked`, `Confirmed`, `Withdrawn`). Marking an issue `Rechecked` requires a resolvable **Recheck evidence** link; marking it `Confirmed` requires a resolvable human ruling link.
- Keep **Change version** identical to **Delivered version** in the task's Delivery record, and never use mutable placeholders like `latest` or `HEAD`.
- After a bug fix or architecture/pattern replacement, check whether stale bad patterns or deprecated examples remain elsewhere in the repo for future agents to copy; clean them up or mark an explicit retention exception. When the same class of defect recurs a second time or more, assess encoding it as a static rule, lint check, unit test, or validation script instead of piling verbal reminders into `AGENTS.md` or docs (M1).

## Minimal example

```text
Current status = Delivered
Review outcome = [Recheck conclusion](evidence/recheck.md). All blocking issues resolved on the rechecked version.
Change version = worktree-diff:7e8f9a0b1c2d@a1b2c3d

## Issue

- P1 [Original finding](evidence/review.md#P1). Whitespace-only email reaches the send path.
  Disposition decision = Trim whitespace and skip empty emails per S3; added regression test TS4.
  Disposition status = Rechecked
  Recheck evidence = [Recheck report](evidence/recheck.md#P1) (verified on worktree-diff:7e8f9a0b1c2d@a1b2c3d)
```

## Checks

Scripts check the result link, status, and evidence links and compare the delivered version. Review confirms actual coverage and the disposition of remaining issues. A change after review can require a new recheck.

## Common mistakes

- Replace the original findings and disposition evidence with the final outcome. (Scenario 30)
- Record a disagreement without the disputed scenario, evidence, or human ruling. (Scenario 31)
- Link a review request without recording that it is waiting or timed out. (Scenario 32)
- Omit a remaining blocker when the outcome returns. (Scenario 33)
- Fix only the immediate failure while leaving stale bad patterns or deprecated examples in the repo for future agents to copy. (Scenario 87)
