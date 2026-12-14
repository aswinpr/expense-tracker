# Data Model: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Feature**: `008-quick-entry-multi-filter`  
**Date**: 2026-12-14

## Schema Impact

**No database migrations required.** All filtering and quick-entry enhancements operate on existing `Transaction`, `PaymentAccount`, `UserCategory`, and `EMIPlan` models.

## Filter Parameters & Validation (`backend/expenses/filters.py`)

- `accounts`: Comma-separated positive integer `PaymentAccount.id` values (`transaction.account_id IN [...]`).
- `payment_ways`: Comma-separated `payment_way` strings (`transaction.payment_way IN [...]`) — supports multi-select including legacy unlinked payment ways.
- `categories`: Comma-separated positive integer `UserCategory.id` values (`transaction.category_id IN [...]`).
- `entry_type`: `"expense"` | `"income"` | `"emi"` (`"emi"` filters `emi_plan__isnull=False`).
- `start_date` / `end_date`: ISO `YYYY-MM-DD` range; `start_date <= end_date` enforced in `TransactionFilterForm.clean()`.
- `min_amount` / `max_amount`: `Decimal(12, 2)` range (`amount >= min_amount`, `amount <= max_amount`); `min_amount <= max_amount` enforced in `TransactionFilterForm.clean()`.
- `search`: Case-insensitive substring match across `Transaction.notes`, `Transaction.category.name`, and `Transaction.payment_way`.
