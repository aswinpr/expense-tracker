# Quickstart Validation Guide: Update Default Payment Way Options

**Feature**: `005-update-payment-ways`  
**Date**: 2026-12-14

## Prerequisites

- Backend Python environment or Docker Compose running (`backend` + `db`).
- Frontend Vite dev server or production build.

## 1. Run Backend Test Suite

From `backend/`:
```powershell
pytest
```

Expected: All tests in `expenses/tests/` pass with zero failures or skipped assertions, including:
- `GET /api/payment-ways/` returning `selectable_options` (7 defaults + user's `UserPaymentWay`) and `filter_options` (including distinct historical `Transaction.payment_way` values scoped to `request.user`).
- Creating transactions with each of the 7 defaults and custom payment ways.
- Editing legacy transactions (e.g., `"GPay UPI"`, `"Salary"`) without changing `payment_way`.
- Summary and analytics credit aggregations summing `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"`.

## 2. Verify Frontend Build

From `frontend/`:
```powershell
npm run build
```

Expected: Clean Vite production build with zero errors.

## 3. Manual End-to-End Checks

1. **Add Transaction Dropdown**: Open `+ Add Transaction` and verify the Payment Way dropdown lists the 7 defaults in order, followed by any custom payment ways, followed by `+ Add Custom`.
2. **Legacy Edit**: Open an existing historical transaction (e.g., `"GPay UPI"`), verify `"GPay UPI"` is pre-selected in the dropdown, update the amount or notes, save, and verify `"GPay UPI"` is preserved.
3. **Filter & Analytics**: Open the Payment Way filter in both Ledger and Analytics tabs and verify historical payment ways appear alongside the 7 defaults and custom options.
4. **Credit Usage**: Log or view transactions under `"Flipkart Pay Later"`, `"ICICI Credit Card"`, and `"Amazon Pay Later"` and verify the Credit Usage summary card and Analytics Credit Exposure total match their exact `₹` sum.
