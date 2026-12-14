# Quickstart Validation Guide: Accounts & Balances System

**Feature**: `006-accounts-and-balances`  
**Date**: 2026-12-14

## 1. Apply Non-Destructive Migration

```powershell
docker compose exec backend python manage.py migrate
```

Expected: Migration `0004_payment_accounts` applies cleanly, seeds the 7 default `PaymentAccount` rows per existing user, and links matching historical `Transaction` records without altering `payment_way` strings.

## 2. Run Backend Test Suite

```powershell
docker compose exec backend pytest
```

Expected: All existing and new tests in `expenses/tests/` pass with zero failures or skipped assertions.

## 3. Verify Frontend Build

```powershell
cd frontend; npm run build
```

Expected: Clean Vite production build with zero errors.

## 4. End-to-End Dashboard Checks

1. **AccountsOverview Strip**: Verify `Total Liquid Cash`, `Total Credit Dues`, 4 liquid cards, and 3 credit/pay-later cards render at the top of the dashboard.
2. **Set Opening Balance & Credit Limit**: Click `"Set Balance"` on `SBI Bank Account` and `"Set Limit"` on `ICICI Credit Card`, save values, and verify `Current Balance`, `Available Credit`, and the progress bar update immediately.
3. **Bill Repayment**: Click `"Pay Bill"` on `Amazon Pay Later`, select `SBI Bank Account` as source, submit, and verify `Amazon Pay Later` `Available Credit` increases and `SBI Bank Account` `Current Balance` decreases by the exact `₹` amount.
4. **+ Add Account**: Create a custom account (e.g., `HDFC Credit Card`) and verify it appears both as a card in `AccountsOverview` and as an option in the Add Transaction dropdown.
