# Research: Accounts & Balances System

**Feature**: `006-accounts-and-balances`  
**Date**: 2026-12-14

## Decisions & Rationale

### 1. Subquery Aggregations vs. Multi-Join `Sum()` Annotations
- **Decision**: Compute `total_inflows`, `total_outflows`, `repayments_received`, and `repayments_paid` on `PaymentAccount` using correlated Django ORM `Subquery` + `Coalesce(..., ZERO)` annotations in PostgreSQL.
- **Rationale**: Joining multiple reverse foreign keys (`transactions`, `repayments_received`, `repayments_paid`) in a single SQL `GROUP BY` causes row multiplication (Cartesian product) and inflates sums. Correlated `Subquery` annotations execute exact per-account sums in PostgreSQL with zero join-multiplication bugs and maintain `Decimal(12, 2)` precision.
- **Alternatives considered**: Separate Python loops per account (N+1 queries). Rejected for query performance on multi-year ledgers.

### 2. Separate `BillRepayment` Model vs. Mixing Repayments into `Transaction`
- **Decision**: Introduce a dedicated `BillRepayment` model (`user`, `credit_account`, `source_account` nullable, `amount`, `repayment_date`, `notes`, `created_at`) rather than inserting repayment rows into `Transaction`.
- **Rationale**: Paying a credit card bill from a bank account is an internal liability settlement, not a new expense or income. Keeping `BillRepayment` separate prevents double-counting in `Summary` (`total_outflows`, `total_inflows`) and `Analytics` charts while accurately restoring `available_credit` on the credit account and deducting `current_balance` on the funding liquid account.
- **Alternatives considered**: Adding a third `EntryType.REPAYMENT` to `Transaction`. Rejected because existing `summary`, `analytics`, and CSV `export` logic assumes `Transaction` rows are `expense` or `income`.

### 3. Non-Destructive Data Migration for 183+ Historical Transactions
- **Decision**: Add nullable `Transaction.account` FK and run a data migration (`0004_payment_accounts.py`) that seeds the 7 default `PaymentAccount` rows per existing user and populates `Transaction.account` by matching `payment_way` (including mapping legacy `"Amazon Pay Gift Card"` to `"Amazon Gift Card"`), without modifying `Transaction.payment_way` or deleting any rows.
- **Rationale**: Preserves 100% of historical `payment_way` strings for filtering, editing, and CSV export while enabling fast foreign-key aggregation on `PaymentAccount`.
- **Alternatives considered**: Rewriting `Transaction.payment_way` from `"Amazon Pay Gift Card"` to `"Amazon Gift Card"`. Rejected because the user explicitly required preserving all existing database records without altering legacy rows.

### 4. Account Category Grouping in UI vs. Granular Enum in Backend
- **Decision**: Store granular `account_category` (`bank`, `wallet`, `gift_card`, `credit_card`, `pay_later`) on `PaymentAccount` and group them into two UI account types: `Bank / Wallet / Gift Card` (liquid) and `Credit Card / Pay Later` (credit).
- **Rationale**: Preserves rich per-account metadata (`bank` vs `wallet` vs `gift_card`, `credit_card` vs `pay_later`) while keeping the `+ Add Account` UX simple.
