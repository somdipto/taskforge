# taskforge evidence report

Codebase under test: `fixtures/ledger`

- Tasks generated: **4**
- Validated discriminating (tests fail on base, pass on reference solution): **4/4**
- Total generated test functions: **25**
- Distinct categories: 4
- Files touched across tasks: `ledger/accounts.py`, `ledger/recurring.py`, `ledger/reports.py`, `ledger/transactions.py`, `tests/test_recurring.py`, `tests/test_reports.py`

| # | Task | Category | Difficulty | Tests | Base run | Solution run |
|---|---|---|---|---|---|---|
| task-00 | Add Account Overdraft Protection via Linked Backup Accounts | overdraft rules and credit limits | medium | 6 | 4 failed, 4 passed in 0.02s | 8 passed in 0.01s |
| task-01 | Implement Account Statement Generation | account statements and reporting | medium | 5 | 1 error in 0.07s | 7 passed in 0.01s |
| task-02 | Implement Recurring Scheduled Transfers Engine | recurring scheduled transfers | medium | 7 | 1 error in 0.08s | 9 passed in 0.02s |
| task-03 | Implement Transfer and Withdrawal Fee Surcharges | transaction fees and charges | medium | 7 | 6 failed, 3 passed in 0.01s | 9 passed in 0.01s |

Each task directory contains `task.json`, `requirements.md`, `solution.json` (reference implementation), `tests.json` (generated pytest suite) and `validation.json` (both execution runs).
