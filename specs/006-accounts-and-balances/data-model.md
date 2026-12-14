# Data Model: Accounts & Balances System

**Feature**: `006-accounts-and-balances`  
**Date**: 2026-12-14

## Entities

### 1. `PaymentAccount` (`backend/expenses/models.py`)
- `user`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="accounts")`
- `name`: `CharField(max_length=50)` — trimmed, non-empty, case-insensitive unique per user (`uniq_payment_account_lower_name`)
- `account_category`: `CharField(max_length=20)` — `AccountCategory` choices:
  - Liquid: `"bank"`, `"wallet"`, `"gift_card"`
  - Credit: `"credit_card"`, `"pay_later"`
- `opening_balance`: `DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])`
- `credit_limit`: `DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.00"))])`
- `is_default`: `BooleanField(default=False)`
- `created_at`: `DateTimeField(auto_now_add=True)`

### 2. `BillRepayment` (`backend/expenses/models.py`)
- `user`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="bill_repayments")`
- `credit_account`: `ForeignKey(PaymentAccount, on_delete=CASCADE, related_name="repayments_received")` (must be `credit_card` or `pay_later`)
- `source_account`: `ForeignKey(PaymentAccount, on_delete=SET_NULL, null=True, blank=True, related_name="repayments_paid")` (must be `bank`, `wallet`, or `gift_card` when provided)
- `amount`: `DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])`
- `repayment_date`: `DateField()`
- `notes`: `TextField(blank=True, default="")`
- `created_at`: `DateTimeField(auto_now_add=True)`

### 3. `Transaction` Updates (`backend/expenses/models.py`)
- `account`: `ForeignKey(PaymentAccount, on_delete=SET_NULL, null=True, blank=True, related_name="transactions")`
  - Automatically linked on save/create/update when `payment_way` matches a user's `PaymentAccount.name` or legacy alias (`"Amazon Pay Gift Card"` → `"Amazon Gift Card"`).
  - Existing `payment_way`, `amount`, `entry_type`, and composite index `(user, transaction_date, payment_way, category)` remain unchanged.

## Default Seeding & Historical Mapping (`0004_payment_accounts.py`)

7 default `PaymentAccount` records seeded per user:
1. `"SBI Bank Account"` (`bank`, `is_default=True`)
2. `"Kotak Bank Account"` (`bank`, `is_default=True`)
3. `"Amazon Pay Wallet"` (`wallet`, `is_default=True`)
4. `"Amazon Gift Card"` (`gift_card`, `is_default=True`)
5. `"ICICI Credit Card"` (`credit_card`, `is_default=True`)
6. `"Amazon Pay Later"` (`pay_later`, `is_default=True`)
7. `"Flipkart Pay Later"` (`pay_later`, `is_default=True`)

Historical `Transaction` linking:
- Exact match on `payment_way` → linked to the user's matching `PaymentAccount`.
- `"Amazon Pay Gift Card"` → linked to the user's `"Amazon Gift Card"` `PaymentAccount`.
- Unmapped legacy values (`"GPay UPI"`, `"ATM"`, `"Salary"`, `"Send by Brother"`, etc.) → `account=None`, preserved intact.

## Balance & Credit Formulas

- **Liquid accounts** (`bank`, `wallet`, `gift_card`):
  - `current_balance = opening_balance + total_inflows - total_outflows - repayments_paid`
- **Credit / Pay-Later accounts** (`credit_card`, `pay_later`):
  - `used_amount = total_outflows - total_inflows - repayments_received`
  - `available_credit = credit_limit - used_amount` (when `credit_limit is not None`, else `null`)
- **Dashboard Totals**:
  - `total_liquid_cash = sum(current_balance for liquid accounts)`
  - `total_credit_dues = sum(max(Decimal("0.00"), used_amount) for credit accounts)`
