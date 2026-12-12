# Data Model: Custom Payment Way Options

**Feature**: `004-custom-payment-ways` | **Date**: 2026-12-12

## Models

### 1. `UserPaymentWay` (New)

| Field | Type | Constraints / Rules |
|-------|------|---------------------|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey(User, on_delete=CASCADE)` | Required owner |
| `name` | `CharField(max_length=50)` | Trimmed, non-empty, max 50 chars; case-insensitive unique per user and against the 11 built-in defaults |
| `default_entry_type` | `CharField(max_length=16, choices=EntryType.choices)` | `"expense"` (default) or `"income"` |
| `created_at` | `DateTimeField(auto_now_add=True)` | Creation timestamp |

**Constraints**:
- `models.UniqueConstraint(Lower("name"), "user", name="uniq_user_payment_way_lower_name")`

### 2. `Transaction` (Updated)

- `Transaction.payment_way`: Altered from `CharField(max_length=32, choices=PaymentWay.choices)` to `CharField(max_length=50)`.
- `Transaction.entry_type`: Derived from `INFLOW_PAYMENT_WAYS` (`Salary`, `Send by Brother`) OR matching `UserPaymentWay.default_entry_type` for `user`.
- Composite index `tx_user_date_pay_cat_idx` on `(user, transaction_date, payment_way, category)` remains intact.
