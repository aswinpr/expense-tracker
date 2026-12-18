# Quickstart Validation: Cash Spending, Split Payments & Cash Reconciliation

**Feature**: `014-cash-spending-reconciliation`

## Prerequisites
- Docker Compose stack running (`postgres`, `backend`, `frontend`) with `013-in-hand-cash-account` migration applied.

## Validation Scenarios

1. **Backend Test Suite**:
   - Run `docker compose exec backend pytest`
   - Verify new tests in `backend/expenses/tests/test_cash_reconciliation.py` (or `test_accounts.py`) pass alongside all existing tests:
     - Cash expense deducts from `"In-Hand Cash"` and appears in Analytics outflows/category breakdown while ATM transfer stays excluded.
     - Split expense (`₹200.00 In-Hand Cash + ₹300.00 SBI Bank Account`) deducts accurately from both accounts.
     - `POST /api/accounts/{id}/reconcile-cash/` handles negative delta (Expense), positive delta (Income), zero delta (no-op), non-cash account rejection (`400`), and per-user isolation (`404`).

2. **Frontend Build & Interactive Flows**:
   - Run `cd frontend; npm run build` and confirm zero build errors.
   - In `QuickEntryBar`, select `"In-Hand Cash"` on Expense tab, verify live balance (`In-Hand Cash (₹...)`), enter an amount higher than the cash balance, verify the non-blocking inline warning appears, and verify saving still succeeds.
   - Toggle Split Payment, choose `"In-Hand Cash"` + `"SBI Bank Account"`, and save.
   - On the `"In-Hand Cash"` card in `AccountsOverview`, click **Reconcile**, enter Actual Physical Cash, verify the computed difference, and confirm adjustment.
