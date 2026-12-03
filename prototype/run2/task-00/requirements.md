# Add Account Overdraft Protection via Linked Backup Accounts

Implement overdraft protection where an account can automatically draw funds from a designated backup savings account when a withdrawal or transfer would otherwise fail due to insufficient funds.

## Requirements
- Extend the Account class to optionally store a backup_account_id string attribute.
- Modify Teller.withdraw to check for insufficient funds and, if a backup account is configured and not frozen, attempt to withdraw the deficit amount from the backup account before completing the primary withdrawal.
- Record appropriate journal entries for both the primary transaction and the supporting backup account transfer or withdrawal.

## Acceptance criteria
- An account with overdraft protection configured successfully completes a withdrawal exceeding its balance by drawing the remaining amount from its backup account.
- If both the primary account and backup account have insufficient combined funds, the transaction raises a ValueError('insufficient funds') and neither account is modified.
- If the backup account is frozen, the overdraft attempt fails and raises a ValueError('account frozen').
- Detailed journal entries are created for both the primary withdrawal and the backup funding leg.
