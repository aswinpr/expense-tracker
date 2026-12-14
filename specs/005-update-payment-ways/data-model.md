# Data Model: Update Default Payment Way Options

**Feature**: `005-update-payment-ways`  
**Date**: 2026-12-14

## Schema Impact

**No database migrations required.** Both `Transaction.payment_way` (`CharField(max_length=50)`) and `UserPaymentWay.name` (`CharField(max_length=50)`) already store arbitrary strings up to 50 characters without database-level enum constraints. All existing `Transaction` and `UserPaymentWay` rows are preserved untouched.

## Domain Constants (`backend/expenses/models.py`)

### `DEFAULT_PAYMENT_WAYS` (Ordered List)
1. `"SBI Bank Account"`
2. `"Kotak Bank Account"`
3. `"Amazon Pay Wallet"`
4. `"Amazon Pay Later"`
5. `"Amazon Gift Card"`
6. `"ICICI Credit Card"`
7. `"Flipkart Pay Later"`

### `CREDIT_PAYMENT_WAYS` (Frozenset)
- `"ICICI Credit Card"`
- `"Amazon Pay Later"`
- `"Flipkart Pay Later"`

### `INFLOW_PAYMENT_WAYS` (Frozenset — Historical Compatibility)
- `"Salary"`
- `"Send by Brother"`

Retained so existing historical transactions using `"Salary"` or `"Send by Brother"` continue to resolve as `EntryType.INCOME` / `is_inflow = True` in `Transaction.save()`, summaries, analytics, and CSV exports.

## Existing Entities (Unchanged Tables)

- **`Transaction`**:
  - `user`: ForeignKey to `AUTH_USER_MODEL`
  - `amount`: `DecimalField(max_digits=12, decimal_places=2)`
  - `transaction_date`: `DateField`
  - `category`: ForeignKey to `UserCategory`
  - `payment_way`: `CharField(max_length=50)` (indexed via `tx_user_date_pay_cat_idx`)
  - `entry_type`: `CharField(max_length=16)` (`"expense"` | `"income"`)
  - `notes`: `TextField`
- **`UserPaymentWay`**:
  - `user`: ForeignKey to `AUTH_USER_MODEL`
  - `name`: `CharField(max_length=50)` (case-insensitive unique per user)
  - `default_entry_type`: `CharField(max_length=16)` (`"expense"` | `"income"`)

## Validation Rules

- **`UserPaymentWaySerializer.validate_name`**:
  - Trimmed, non-empty, max 50 characters.
  - Case-insensitive unique against `DEFAULT_PAYMENT_WAYS` and existing `UserPaymentWay` rows for `request.user`.
- **`TransactionSerializer.validate_payment_way`**:
  - Trimmed, non-empty, max 50 characters.
  - Allowed if in `DEFAULT_PAYMENT_WAYS`, `UserPaymentWay` for `request.user`, or distinct historical `Transaction.payment_way` values for `request.user` (`filter_options`).
  - When updating an existing legacy record (`self.instance is not None` and `self.instance.payment_way` is not in `DEFAULT_PAYMENT_WAYS` or `UserPaymentWay`), any non-empty trimmed string up to 50 characters is accepted so legacy edits never fail.
