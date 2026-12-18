# Research: Cash Spending, Split Payments & Cash Reconciliation

**Feature**: `014-cash-spending-reconciliation`
**Date**: 2026-12-18

## Decisions & Rationale

### 1. Cash Balance & Analytics Aggregation
- **Decision**: Reuse the existing `_annotated_accounts_queryset(user)` and `LIQUID_ACCOUNT_CATEGORIES` (`{"bank", "wallet", "gift_card", "cash"}`) in `backend/expenses/views.py`, plus `TransactionSplit` aggregations (`splits_out_sq`, `splits_in_sq`).
- **Rationale**: `PaymentAccount` with `account_category = "cash"` already participates in `agg_inflows`, `agg_outflows`, `agg_splits_out`, `agg_splits_in`, `agg_transfers_out`, and `agg_transfers_in`, and Analytics endpoints already include `entry_type="expense"` while excluding `entry_type="transfer"`. No duplicate ledger or separate cash table is needed.
- **Alternatives Considered**: Creating a separate `CashLedger` model; rejected because `PaymentAccount` + `Transaction` + `TransactionSplit` already handle unified INR `Decimal(12, 2)` precision and analytics.

### 2. Cash Reconciliation Endpoint Design (`POST /api/accounts/<id>/reconcile-cash/`)
- **Decision**: Add a dedicated `CashReconcileView` (`POST /api/accounts/<int:pk>/reconcile-cash/`) that validates `actual_balance >= 0` (`Decimal(12, 2)`), verifies the account belongs to `request.user` and has `account_category == "cash"` (or is a liquid account), computes `delta = actual_balance - current_balance`, and if `create_adjustment=True` and `delta != 0`, atomically ensures the user has a `"Cash Adjustment / Misc"` `Category` (`get_or_create`) and creates a `Transaction` (`entry_type="expense"` if `delta < 0` with `amount=abs(delta)`, or `entry_type="income"` if `delta > 0` with `amount=delta`).
- **Rationale**: Computing `delta` server-side with `Decimal(12, 2)` guarantees exact paisa precision, prevents floating-point drift, and returns both the computed delta and the updated account balance in one atomic request.
- **Alternatives Considered**: Creating the adjustment transaction purely from the frontend via `POST /api/transactions/`; rejected because it would require two round-trips (ensuring category exists + creating transaction) and risk race conditions or client-side float rounding.

### 3. Overdraft / Low-Cash Inline Warning in `QuickEntryBar`
- **Decision**: Add a purely informational, non-blocking inline warning banner in `QuickEntryBar.jsx` whenever `entryType === "expense"` and either (a) the selected single account has `account_category === "cash"` and `amount > current_balance`, or (b) Split Payment mode is active and the `"In-Hand Cash"` split portion exceeds its `current_balance`.
- **Rationale**: Users often forget to log an ATM withdrawal or update their opening balance before recording a cash purchase; blocking submission would cause friction, whereas a subtle amber warning immediately surfaces the mismatch while allowing save.
- **Alternatives Considered**: Hard validation error blocking submit; rejected by spec (FR-003).

### 4. Split Payment & Live Balance Pickers
- **Decision**: Ensure `QuickEntryBar.jsx` renders `"In-Hand Cash (₹X,XXX.XX)"` in both the single-account `<select>` and the Split Payment row `<select>`s (which already iterate `accounts`).
- **Rationale**: Formatting balances consistently across single and split pickers gives immediate visibility before typing split amounts.
