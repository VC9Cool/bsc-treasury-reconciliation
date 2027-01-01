# Treasury reconciliation for 4 December 2026

[Full audit and transaction links](treasury-20261204-q129.txt) · [Taskmarket Q129](https://taskmarket.dev/tasks/TSK-SB50WW0E?chain=8453)

All eight transfers out of the specified treasury matched the reference ledger. The 160,000 FLAPJAX total covers one Colombian calendar day, from 05:00 UTC on 4 December up to 05:00 UTC on 5 December. The last transfer took place after midnight UTC and belongs to this same ledger day.

| Amount per transfer | Rows | Subtotal |
| ---: | --- | ---: |
| 25,000 | B1548, B1555 | 50,000 |
| 20,000 | B1549 through B1552 | 80,000 |
| 15,000 | B1553, B1554 | 30,000 |
| **Total** | **8 matched** | **160,000** |

## Reproduce the result

With Python 3.10 or newer and internet access, run `python verify.py`. No wallet, installation or login is needed.

The script checks boundary timestamps and transfer receipts on BNB Smart Chain. It compares the transaction list against the [Binplorer address history](https://github.com/EverexIO/Ethplorer/wiki/Ethplorer-API). For the reference ledger check, each original row is written as `ID lowercase_recipient whole_amount` with single spaces. The eight rows in ID order are joined with a single LF between them. The verifier compares their SHA-256 digest with the one computed from the task brief.

Completeness relies on the address index. The script rejects a page that does not reach before the start of the audit period. The requester independently checks whether an earlier accepted claim already used the designated receipt.
