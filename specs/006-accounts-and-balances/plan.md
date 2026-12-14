# Implementation Plan: Accounts & Balances System

**Branch**: `006-accounts-and-balances` | **Date**: 2026-12-14 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/spec.md)

## Summary

Introduce a `PaymentAccount` model (`user`, `name`, `account_category`, `opening_balance`, `credit_limit`, `is_default`, `created_at`) and `BillRepayment` model (`user`, `credit_account`, `source_account`, `amount`, `repayment_date`, `notes`, `created_at`), add a nullable `Transaction.account` foreign key with a non-destructive data migration (`0004_payment_accounts.py`) that seeds the 7 default accounts per user and links matching historical transactions (including legacy `"Amazon Pay Gift Card"` → `"Amazon Gift Card"`), expose `GET`/`POST`/`PATCH` `/api/accounts/` and `POST /api/accounts/{id}/repay/` using PostgreSQL correlated `Subquery` aggregations, integrate custom accounts with `GET /api/payment-ways/`, and build the React `AccountsOverview` strip with inline balance/limit setup, `+ Add Account`, and bill-repayment modals.

## Technical Context

**Language/Version**: Python 3.12/3.13 (Django / DRF backend), JavaScript ES2022+ (`.js`/`.jsx` React frontend — no TypeScript)

**Primary Dependencies**: Django 5.1, Django REST Framework, `django-filter`, `djangorestframework-simplejwt`, React, Vite, Tailwind CSS, Axios

**Storage**: PostgreSQL (Docker Compose named volume `pgdata`) with additive non-destructive migration `0004_payment_accounts.py`

**Testing**: `pytest` / `pytest-django` (run via `docker compose exec backend pytest`), `npm run build` (Vite production build)

**Target Platform**: Docker Compose (`postgres`, `backend`, `frontend`)

**Project Type**: Web application (`backend/` + `frontend/`)

**Performance Goals**: Single annotated `PaymentAccount` query using PostgreSQL correlated `Subquery` + `Coalesce(Sum(...), ZERO)` aggregations per `GET /api/accounts/` request

**Constraints**: Zero destructive data migrations (100% of 183+ existing `Transaction` rows and `payment_way` strings preserved); exact `Decimal(12, 2)` INR (`₹`) precision; strict per-user JWT isolation

**Scale/Scope**: Personal multi-year ledger with 7 default accounts + unlimited custom accounts per user

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)**: PASS — `opening_balance`, `credit_limit`, `BillRepayment.amount`, and all aggregated balances/credit metrics use `Decimal(12, 2)` and `₹` formatting.
- **II. Multi-Year Data Durability & Persistence**: PASS — Additive migration `0004_payment_accounts.py` only adds `PaymentAccount`, `BillRepayment`, and nullable `Transaction.account`; zero rows or legacy `payment_way` strings are altered or deleted.
- **III. Query Performance & Composite Indexing**: PASS — Correlated `Subquery` aggregations filter by `user` / `account_id` and `entry_type` without join multiplication; existing `tx_user_date_pay_cat_idx` remains intact.
- **IV. Strict Validation & User Isolation**: PASS — `PaymentAccount` and `BillRepayment` enforce JWT auth, `request.user` ownership, non-negative `opening_balance` / `credit_limit`, positive `amount >= 0.01`, and case-insensitive per-user name uniqueness.
- **V. Automated Endpoint Testing (NON-NEGOTIABLE)**: PASS — Full `pytest` suite will cover `/api/accounts/`, `/api/accounts/{id}/`, `/api/accounts/{id}/repay/`, transaction linking, historical mapping, and user isolation.
- **Technology Stack & Architecture Constraints**: PASS — Plain `.js`/`.jsx` React + Vite + Tailwind frontend, DRF + PostgreSQL backend.

*Post-Phase 1 Re-Check*: All design artifacts (`research.md`, `data-model.md`, `contracts/api-contracts.md`, `quickstart.md`) comply with every constitution principle.

## Project Structure

### Documentation (this feature)

```text
specs/006-accounts-and-balances/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api-contracts.md
└── tasks.md             # Phase 2 output (/speckit-tasks command)
```

### Source Code (repository root)

```text
backend/
└── expenses/
    ├── models.py                           # AccountCategory, PaymentAccount, BillRepayment, Transaction.account FK
    ├── migrations/
    │   └── 0004_payment_accounts.py        # Non-destructive schema + seed 7 defaults + link historical transactions
    ├── serializers.py                      # PaymentAccountSerializer, BillRepaymentSerializer, TransactionSerializer account linking
    ├── views.py                            # PaymentAccountListCreateView, PaymentAccountDetailView, BillRepaymentCreateView, PaymentWayView integration
    ├── urls.py                             # /api/accounts/, /api/accounts/<id>/, /api/accounts/<id>/repay/
    └── tests/
        └── test_accounts.py                # Automated tests for accounts, balances, credit limits, repayments, historical mapping, isolation

frontend/
└── src/
    ├── api/
    │   └── expenses.js                     # fetchAccounts, createAccount, updateAccount, repayAccount
    ├── pages/
    │   └── DashboardPage.jsx               # AccountsOverview integration + refresh on transaction/repayment mutations
    └── components/
        ├── AccountsOverview.jsx            # Liquid Cash & Credit Dues totals + individual balance/limit cards + utilization bar
        ├── AccountBalanceModal.jsx         # Inline Set Opening Balance / Set Credit Limit modal
        ├── AddAccountModal.jsx             # + Add Account / Payment Method modal
        └── BillRepaymentModal.jsx          # Record Credit Card / Pay Later bill repayment modal
```

**Structure Decision**: Extends the existing `backend/expenses/` app and `frontend/src/` structure cleanly with additive models, endpoints, and components.

## Complexity Tracking

No constitution violations or exceptions required.
