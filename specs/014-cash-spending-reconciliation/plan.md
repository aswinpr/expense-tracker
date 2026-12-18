# Implementation Plan: Cash Spending, Split Payments & Cash Reconciliation

**Branch**: `014-cash-spending-reconciliation` | **Date**: 2026-12-18 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/014-cash-spending-reconciliation/spec.md)

**Input**: Feature specification from `/specs/014-cash-spending-reconciliation/spec.md`

## Summary

Verify and expose seamless physical cash spending, Cash + Digital split payments, and a one-step Cash Reconciliation ("Count & Adjust Cash") workflow. On the backend, leverage existing `PaymentAccount` (`account_category="cash"`) and `TransactionSplit` aggregations (no schema migration required) and add `POST /api/accounts/{id}/reconcile-cash/` with exact `Decimal(12, 2)` delta computation and automatic `"Cash Adjustment / Misc"` category provisioning. On the React (`.jsx`) frontend, add a non-blocking inline low-cash warning in `QuickEntryBar.jsx` when cash spending or a cash split exceeds the live `"In-Hand Cash"` balance, ensure `"In-Hand Cash"` is selectable with live balance in single and split pickers, and add a `ReconcileCashModal.jsx` triggered from a **Reconcile** button on the `"In-Hand Cash"` card in `AccountsOverview.jsx`.

## Technical Context

**Language/Version**: Python 3.12 (Django 5.1 / DRF), JavaScript ES2022+ (React 18 + Vite 5, `.jsx`/`.js` only)
**Primary Dependencies**: Django REST Framework, `django-filter`, SimpleJWT, PostgreSQL 16, Tailwind CSS
**Storage**: PostgreSQL (`Decimal(12, 2)` exact financial precision; no destructive migrations)
**Testing**: `pytest` + `pytest-django` (backend), `vite build` (frontend)
**Target Platform**: Docker Compose (`postgres`, `backend`, `frontend`) locally; AWS EC2 + Netlify in production
**Project Type**: Web application (`backend/` + `frontend/`)
**Performance Goals**: Single-query annotated account balance lookup + atomic reconciliation transaction creation (<100ms)
**Constraints**: Zero float arithmetic; strict JWT per-user isolation; non-blocking low-cash UX warning
**Scale/Scope**: Single-user multi-year personal ledger

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting**: PASS — All reconciliation math (`actual_balance - app_balance`) uses `Decimal(12, 2)` (`decimal.Decimal`) without float intermediates; frontend formats amounts in `₹` (`en-IN`).
- **II. Multi-Year Data Durability & Persistence**: PASS — No schema or destructive migrations; existing transactions and legacy `"ATM"` records remain untouched.
- **III. Query Performance & Composite Indexing**: PASS — Reuses indexed `Transaction` and `PaymentAccount` queries.
- **IV. Strict Validation & User Isolation**: PASS — `POST /api/accounts/{id}/reconcile-cash/` enforces `IsAuthenticated`, filters `PaymentAccount` by `user=request.user`, validates `account_category == "cash"`, and validates `actual_balance >= 0`.
- **V. Automated Endpoint Testing**: PASS — Dedicated `pytest` tests will cover cash expenses, analytics inclusion vs ATM transfer exclusion, cash+digital splits, and all reconciliation cases.

## Project Structure

### Documentation (this feature)

```text
specs/014-cash-spending-reconciliation/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── api-contracts.md
```

### Source Code (repository root)

```text
backend/
└── expenses/
    ├── serializers.py          # CashReconcileSerializer (actual_balance >= 0, optional create_adjustment, date, notes)
    ├── views.py                # CashReconcileView (POST /api/accounts/<pk>/reconcile-cash/)
    ├── urls.py                 # Route accounts/<int:pk>/reconcile-cash/
    └── tests/
        └── test_cash_reconciliation.py  # Cash spend, analytics, split, and reconcile-cash endpoint tests

frontend/
└── src/
    ├── api/
    │   └── expenses.js         # reconcileCashAccount(accountId, payload)
    ├── components/
    │   ├── AccountsOverview.jsx    # "Reconcile" button on account_category === "cash" card
    │   ├── QuickEntryBar.jsx       # Live balance label + non-blocking low-cash inline warning (single & split)
    │   └── ReconcileCashModal.jsx  # Modal showing App Balance, Actual Cash input, computed delta, and confirm action
    └── pages/
        └── DashboardPage.jsx       # Wire ReconcileCashModal state and refresh accounts/transactions/analytics
```

**Structure Decision**: Extends the existing `backend/expenses/` and `frontend/src/` structure directly with minimal surface area and zero new dependencies.

## Complexity Tracking

No constitution violations.
