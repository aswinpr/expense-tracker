# Implementation Plan: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Branch**: `013-in-hand-cash-account` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/spec.md)

## Summary

Add `AccountCategory.CASH` (`"cash"`), seed `"In-Hand Cash"` as the 8th pre-configured core account in `DEFAULT_ACCOUNTS` and `DEFAULT_PAYMENT_WAYS` via idempotent non-destructive migration `0008_in_hand_cash_account.py`, extend `importer.py` to auto-classify `"ATM WDL"` / `"ATM CASH"` rows as `SBI Bank Account` → `In-Hand Cash` transfers, update existing tests + add `test_in_hand_cash.py` (or tests in `test_accounts.py` / `test_transfers_splits_import.py`), and update React UI icons, badges, and fallback lists (`expenses.js`, `AccountsOverview.jsx`, `AccountsQuickStrip.jsx`, `AddAccountModal.jsx`, `DashboardPage.jsx`).

## Technical Context

**Language/Version**: Python 3.12 (Django 5.1, DRF), JavaScript ES2022+ (`.js`/`.jsx` React + Tailwind CSS)

**Storage**: PostgreSQL 16 (non-destructive migration `0008_in_hand_cash_account.py`)

**Testing**: `pytest` (`docker compose exec backend pytest`), `npm run build`

## Constitution Check

- **I. Exact Financial Precision**: PASS — `Decimal(12, 2)` and `₹` formatting preserved.
- **II. Multi-Year Data Durability**: PASS — Zero existing transactions altered or deleted.
- **IV. Strict Validation & User Isolation**: PASS — Case-insensitive per-user uniqueness preserved.
- **V. Automated Endpoint Testing**: PASS — Full `pytest` suite updated and expanded.

## Project Structure

```text
backend/expenses/
├── models.py                                  # AccountCategory.CASH, LIQUID_ACCOUNT_CATEGORIES, DEFAULT_ACCOUNTS (8), DEFAULT_PAYMENT_WAYS (8)
├── migrations/0008_in_hand_cash_account.py    # Idempotent seed for "In-Hand Cash"
├── importer.py                                # ATM WDL / ATM CASH -> Transfer (SBI -> In-Hand Cash)
└── tests/
    ├── test_payment_ways.py                   # Updated 8-default assertions
    ├── test_accounts.py                       # Cash account balance, opening balance, Total Liquid Cash
    └── test_transfers_splits_import.py        # SBI -> In-Hand Cash transfer & ATM WDL import classification

frontend/src/
├── api/expenses.js                            # PAYMENT_WAYS (8 items)
├── pages/DashboardPage.jsx                    # Updated KPI subtitle
└── components/
    ├── AccountsOverview.jsx                   # Cash label & banknote icon badge
    ├── AddAccountModal.jsx                    # Cash option under Liquid Account Type
    └── dashboard/AccountsQuickStrip.jsx       # Cash label & banknote icon badge
```
