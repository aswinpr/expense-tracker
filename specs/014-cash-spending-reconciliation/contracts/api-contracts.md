# API Contracts: Cash Spending, Split Payments & Cash Reconciliation

**Feature**: `014-cash-spending-reconciliation`
**Date**: 2026-12-18

## 1. `POST /api/accounts/{id}/reconcile-cash/`

Reconciles a user's `"In-Hand Cash"` (cash-category) account against physical cash on hand.

- **Auth**: JWT Bearer token required (`IsAuthenticated`). Account must belong to `request.user`.
- **Validation**:
  - Account `account_category` must be `"cash"`. Returns `400 Bad Request` otherwise.
  - `actual_balance`: Required decimal (`>= 0`, `max_digits=12`, `decimal_places=2`).
  - `create_adjustment`: Optional boolean (default `true`). When `false`, returns preview calculation (`app_balance`, `actual_balance`, `difference`, `adjustment_type`) without writing a transaction.
  - `transaction_date`: Optional `YYYY-MM-DD` date (defaults to today).
  - `notes`: Optional string (defaults to `"Cash reconciliation adjustment"`).

### Request Body
```json
{
  "actual_balance": "1100.00",
  "create_adjustment": true,
  "transaction_date": "2026-12-18",
  "notes": "Counted wallet cash"
}
```

### Response (`200 OK`)
```json
{
  "account_id": 8,
  "account_name": "In-Hand Cash",
  "app_balance": "1250.00",
  "actual_balance": "1100.00",
  "difference": "-150.00",
  "adjustment_type": "expense",
  "adjustment_amount": "150.00",
  "transaction_id": 245,
  "new_balance": "1100.00"
}
```
- When `difference == "0.00"`, `adjustment_type` is `"none"`, `adjustment_amount` is `"0.00"`, `transaction_id` is `null`, and no transaction is created.
- When `difference > 0`, `adjustment_type` is `"income"` and an Income transaction of `difference` is created under category `"Cash Adjustment / Misc"`.
- When `difference < 0`, `adjustment_type` is `"expense"` and an Expense transaction of `abs(difference)` is created under category `"Cash Adjustment / Misc"`.

## 2. Existing Endpoints Verified

- `POST /api/transactions/`: Supports `entry_type="expense"` on `"In-Hand Cash"` and `splits` array containing `"In-Hand Cash"` + another account (e.g., `"SBI Bank Account"`).
- `GET /api/accounts/`: Returns `"In-Hand Cash"` with updated `current_balance` and `summary.total_liquid_balance`.
- `GET /api/analytics/summary/` & `GET /api/analytics/trends/`: Includes `"In-Hand Cash"` expenses (and `"Cash Adjustment / Misc"` expense adjustments) in outflows/categories/trends while excluding `entry_type="transfer"`.
