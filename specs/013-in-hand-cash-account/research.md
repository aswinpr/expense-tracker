# Research: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Feature**: `013-in-hand-cash-account`  
**Date**: 2026-12-18

## Decisions & Rationale

### 1. Adding `AccountCategory.CASH` & Synchronizing `DEFAULT_PAYMENT_WAYS`
- **Decision**: Add `CASH = "cash", "Cash"` to `AccountCategory` and `LIQUID_ACCOUNT_CATEGORIES`, add `("In-Hand Cash", AccountCategory.CASH)` to `DEFAULT_ACCOUNTS`, and add `"In-Hand Cash"` to `DEFAULT_PAYMENT_WAYS` (8 core defaults).
- **Rationale**: Keeps `GET /api/accounts/`, `GET /api/payment-ways/` (`selectable_options` & `filter_options`), `TransactionSerializer`, `QuickEntryBar`, `MultiFilterBar`, and `Total Liquid Balance` 100% synchronized.

### 2. Idempotent Non-Destructive Seed Migration (`0008_in_hand_cash_account.py`)
- **Decision**: Alter `PaymentAccount.account_category` choices and run a `RunPython` forward function that checks `PaymentAccount.objects.filter(user=user, name__iexact="In-Hand Cash").exists()` before creating `"In-Hand Cash"` (`is_default=True`, `opening_balance=0.00`), without touching any `Transaction` rows.
- **Rationale**: Safe to re-run, preserves any existing user-created `"In-Hand Cash"` account, and leaves all historical `"ATM"` transactions untouched.

### 3. SBI Statement Classifier for ATM Withdrawals
- **Decision**: In `_classify_sbi_transfer(desc, is_credit)` (`backend/expenses/importer.py`), classify debit rows containing `"atm wdl"` or `"atm cash"` as `EntryType.TRANSFER` (`"SBI Bank Account"` → `"In-Hand Cash"`).
- **Rationale**: Prevents ATM cash withdrawals from double-counting as expenses when the user logs cash spending against `"In-Hand Cash"`.
