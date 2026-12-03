# Implement Transfer and Withdrawal Fee Surcharges

Extend the Teller service to support optional flat transaction fees on withdrawals and transfers, ensuring fees are deducted from the source account and separately logged in the journal.

## Requirements
- Add a Fee configuration or parameter supporting flat cent amounts for withdrawals and transfers.
- Update Teller.withdraw and Teller.transfer to optionally accept and apply a transaction fee.
- Deduct the fee amount from the source account in addition to the primary transaction amount.
- Record the fee as a separate entry in the Journal with kind 'fee'.

## Acceptance criteria
- A withdrawal of 1000 cents with a 50 cent fee reduces the account balance by 1050 cents total.
- A transaction fails with an 'insufficient funds' error if the account balance covers the amount but not the combined amount plus fee.
- The journal records a distinct entry with kind 'fee' linking to the account and amount charged.
- Transfers properly apply the fee to the source account while transferring the exact principal to the destination account.
