# Data Model: Multi-Year Personal Expense Tracker

**Feature**: `001-expense-tracker` | **Date**: 2026-12-12

## Entity-Relationship Overview

```mermaid
erDiagram
    User ||--o{ UserCategory : owns_custom
    User ||--o{ Transaction : owns
    UserCategory ||--o{ Transaction : categorizes

    User {
        bigint id PK
        string username UK
        string email UK
        string password
        datetime date_joined
    }

    UserCategory {
        bigint id PK
        bigint user_id FK "NULL for system defaults"
        string name "max 64, trimmed"
        boolean is_default
        datetime created_at
    }

    Transaction {
        bigint id PK
        bigint user_id FK
        decimal amount "NUMERIC(12,2), > 0"
        date transaction_date
        bigint category_id FK
        string payment_way "11 strict choices"
        string entry_type "expense | income"
        text notes "optional"
        datetime created_at
        datetime updated_at
    }
```

## Models

### 1. `User` (Django Built-in `django.contrib.auth.models.User` or Custom User)

- Uses Django's `auth.User` with unique `email` enforced at registration.
- Password hashed with Django's default PBKDF2/Argon2 password hasher.

### 2. `UserCategory`

Represents "For What" dropdown options.

| Field | Type | Constraints / Rules |
|-------|------|---------------------|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey(User, null=True, blank=True, on_delete=CASCADE)` | `NULL` for the 10 system-wide defaults; non-null for user-created custom categories |
| `name` | `CharField(max_length=64)` | Trimmed, non-empty |
| `is_default` | `BooleanField(default=False)` | `True` for the 10 seeded defaults; `False` for custom categories |
| `created_at` | `DateTimeField(auto_now_add=True)` | Creation timestamp |

**Seeded Default Categories** (`user=None, is_default=True`):
1. `Food`
2. `Fuel`
3. `Groceries`
4. `Bills & Recharge`
5. `Shopping`
6. `Travel`
7. `Medical`
8. `Subscriptions`
9. `Family`
10. `Other`

**Validation & Constraints**:
- Case-insensitive uniqueness: a user cannot create a custom category whose `name.strip().lower()` matches any default category or any of their own existing custom categories.
- Database unique constraints on `(user, Lower("name"))` and partial unique constraint on `Lower("name")` where `user IS NULL`.
- Users can list all defaults + their own custom categories, and create/delete only their own custom categories (`is_default=False`, `user=request.user`) when not referenced by existing transactions (`on_delete=PROTECT` on `Transaction.category`).

### 3. `Transaction`

Represents a single dated financial entry.

| Field | Type | Constraints / Rules |
|-------|------|---------------------|
| `id` | `BigAutoField` | Primary key |
| `user` | `ForeignKey(User, on_delete=CASCADE)` | Required owner |
| `amount` | `DecimalField(max_digits=12, decimal_places=2)` | Required, `>= Decimal("0.01")`, max `9999999999.99` |
| `transaction_date` | `DateField` | Required, ISO `YYYY-MM-DD` |
| `category` | `ForeignKey(UserCategory, on_delete=PROTECT)` | Required; must be a default category or owned by `user` |
| `payment_way` | `CharField(max_length=32, choices=PaymentWay.choices)` | Required; strict 11-value enum |
| `entry_type` | `CharField(max_length=16, choices=EntryType.choices)` | `expense` or `income`; derived from `payment_way` (`Salary`, `Send by Brother` -> `income`; others -> `expense`) |
| `notes` | `TextField(blank=True, default="")` | Optional free-text note |
| `created_at` | `DateTimeField(auto_now_add=True)` | Immutable creation timestamp |
| `updated_at` | `DateTimeField(auto_now=True)` | Last modification timestamp |

**`PaymentWay` Enum Values (Exact 11 Options)**:
- Outflows (`entry_type = "expense"`):
  - `"GPay UPI"`
  - `"GPay Rewards"`
  - `"Amazon Pay UPI"`
  - `"Amazon Pay Later"` *(also counted in Credit Usage)*
  - `"Amazon Pay Wallet"`
  - `"Amazon Pay Gift Card"`
  - `"Debit Card"`
  - `"ATM"`
  - `"ICICI Credit Card"` *(also counted in Credit Usage)*
- Inflows (`entry_type = "income"`):
  - `"Send by Brother"`
  - `"Salary"`

**Indexes**:
- Composite index: `models.Index(fields=["user", "transaction_date", "payment_way", "category"], name="tx_user_date_pay_cat_idx")`
- Default ordering: `["-transaction_date", "-created_at"]`
