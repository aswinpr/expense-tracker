# Data Model: Cash Spending, Split Payments & Cash Reconciliation

**Feature**: `014-cash-spending-reconciliation`
**Date**: 2026-12-18

## Existing Entities Leveraged (No Schema Migration Required)

1. **`PaymentAccount`** (`backend/expenses/models.py`):
   - `account_category = "cash"` (`AccountCategory.CASH`) is part of `LIQUID_ACCOUNT_CATEGORIES`.
   - `current_balance = opening_balance + agg_inflows - agg_outflows - agg_repayments_paid - agg_emi_principal_paid + agg_splits_in - agg_splits_out + agg_transfers_in - agg_transfers_out`.
   - `entry_type="expense"` on `"In-Hand Cash"` increments `agg_outflows` (or `agg_splits_out` when split) and reduces `current_balance` by the exact `Decimal(12, 2)` amount.

2. **`Transaction` & `TransactionSplit`** (`backend/expenses/models.py`):
   - Single cash expense: `Transaction(user=..., entry_type="expense", account=cash_account, payment_way="In-Hand Cash", amount=Decimal(...), category=...)`.
   - Cash + Digital split expense: `Transaction(entry_type="expense", amount=total, account=primary_split_account)` with `TransactionSplit` rows for `"In-Hand Cash"` and e.g. `"SBI Bank Account"` summing to `total`.
   - Cash reconciliation adjustment: `Transaction(user=..., entry_type="expense" | "income", account=cash_account, payment_way="In-Hand Cash", amount=abs(delta), category=cash_adj_category, transaction_date=today, notes=note)`.

3. **`Category`** (`backend/expenses/models.py`):
   - `"Cash Adjustment / Misc"` provisioned via `Category.objects.get_or_create(user=request.user, name="Cash Adjustment / Misc", defaults={"is_default": False})` when a user reconciles cash (no destructive migration or alteration of existing categories).
