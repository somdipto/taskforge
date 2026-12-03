# Implement Account Statement Generation

Add a reporting utility to generate a structured account statement summarizing transaction history, total deposits, total withdrawals, and current balances for a specified account using the journal entries.

## Requirements
- Create a new module ledger/reports.py providing a statement generation function or class that accepts an AccountBook and a Journal.
- The generated statement must include account metadata (id, owner, currency, current balance), calculated total deposits, calculated total withdrawals, and a filtered list of journal entries involving the account.
- Properly identify and include both direct transactions (deposits/withdrawals) and transfer entries associated with the account.
- Raise a KeyError if the specified account ID does not exist in the AccountBook.

## Acceptance criteria
- Calling the statement generator for a valid account returns a dictionary with accurate transaction aggregates and history.
- Accounts with zero transactions return zero totals and an empty entry list without throwing errors.
- Requesting a statement for a non-existent account properly raises a KeyError.
- Unit tests thoroughly verify the reporting logic against various transaction scenarios.
