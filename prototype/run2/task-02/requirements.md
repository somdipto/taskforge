# Implement Recurring Scheduled Transfers Engine

Build a recurring transfer scheduler that allows users to set up automated periodic transfers between accounts, leveraging the existing Teller and Journal infrastructure to execute them over simulated time steps.

## Requirements
- Create a new module ledger/recurring.py containing a Scheduler and RecurringTransfer definition.
- Allow registering recurring transfers with source account, destination account, amount in cents, frequency interval in days, and total occurrence limits.
- Implement a processing method on the scheduler that advances time by a given number of days and executes due transfers via the Teller.
- Handle execution failures (such as insufficient funds or frozen source/destination accounts) gracefully by pausing or skipping the failed occurrence without crashing the scheduler.

## Acceptance criteria
- A recurring transfer can be successfully registered and tracked via the scheduler.
- Advancing the scheduler by the specified frequency interval automatically executes the transfer using Teller, logging entries in the Journal.
- Insufficient funds or frozen accounts prevent the scheduled transfer from executing while keeping the schedule intact for future attempts.
- Unit tests cover successful recurring transfers, skipped intervals, and failure handling.
