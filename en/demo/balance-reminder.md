# Case study: payment reminders

The record guides use this fictional project. The facts below keep their examples consistent.

Lin is an independent photographer with about twenty active clients. She knows her business but has never written code or a PRD. Four of the six jobs settled in the past three months were paid more than seven days late. She wants automatic email reminders for outstanding balances.

| Item | Project facts |
| --- | --- |
| Input | `customers.csv` contains customer, email, balance, due date, and paid status. |
| Program | A scheduler runs `reminder.py` daily at 9 AM. Tests live in `tests/test_reminder.py`. |
| Requirements | R1 reminds unpaid clients one day before the due date. R2 excludes paid clients. R3 skips and logs empty or whitespace-only addresses. R4 permits one reminder per customer per day, added after a duplicate-send incident. |
| Traceability | P1 is the late-payment problem. DS1 reads the CSV and selects clients. DS2 creates and sends reminders. TS1 checks R1, TS2 checks R2, TS3 checks missing email, TS4 checks whitespace email, and TS5 checks R4. |
| Tasks | 1 starts the project. 2 generates reminder text. 3 enables actual sending. 4 handles duplicate reminders. 5 adds installment balances. |

| Date | Event |
| --- | --- |
| Nov 2 | Lin confirms one email the day before payment is due. Post-due reminders are outside the first release. The agent records her intermediate product and limited development experience. |
| Nov 3–4 | Lin confirms the New project tier, intent and boundaries in the PRD, and the technical decision to use a CSV plus a scheduled script. |
| Nov 4–10 | The first milestone generates text. Independent review finds a whitespace-only email input. The reviewer rechecks the fix. A file-length exception for `reminder.py` is due Nov 15. |
| Nov 12 | Lin asks to archive paid customers. Rewriting the customer file requires a backup and confirmation. |
| Nov 16 | Task 3 escalates from Small change to New feature when actual sending proves irreversible. After confirmation, the first run sends to three customers. |
| Nov 24 | A manual rerun sends duplicate reminders to the same three customers. The scheduled-only assumption is false. A Hotfix restores safe operation. |
| Dec 1 | During the installment-balance feature, Lin also requests a copy of the reminder herself. This changes confirmed acceptance behavior and requires a new reply. |
