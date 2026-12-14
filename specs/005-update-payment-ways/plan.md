# Implementation Plan: Update Default Payment Way Options

**Branch**: `005-update-payment-ways` | **Date**: 2026-12-14 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/spec.md)

## Summary

Replace the 11-item built-in `PaymentWay` list in the Django backend and React frontend with the 7 core default accounts (`"SBI Bank Account"`, `"Kotak Bank Account"`, `"Amazon Pay Wallet"`, `"Amazon Pay Later"`, `"Amazon Gift Card"`, `"ICICI Credit Card"`, `"Flipkart Pay Later"`), update `GET /api/payment-ways/` to return both `selectable_options` (7 defaults + user's `UserPaymentWay` records) and `filter_options` (`selectable_options` + distinct historical `Transaction.payment_way` values for `request.user`), update `TransactionSerializer` to accept `filter_options` and legacy edits without destructive migrations, and expand credit-usage aggregations across backend and frontend to include `"Flipkart Pay Later"` alongside `"ICICI Credit Card"` and `"Amazon Pay Later"`.

## Technical Context

**Language/Version**: Python 3.13 (Django / DRF backend), JavaScript ES2022+ (`.js`/`.jsx` React frontend — no TypeScript)

**Primary Dependencies**: Django, Django REST Framework, `django-filter`, `djangorestframework-simplejwt`, React, Vite, Tailwind CSS, Axios, Recharts

**Storage**: PostgreSQL (Docker Compose named volume) — no schema or data migrations required; `Transaction.payment_way` is already `CharField(max_length=50)`

**Testing**: `pytest` / `pytest-django` (backend unit & API tests); `npm run build` (frontend build verification)

**Target Platform**: Docker Compose (`db`, `backend`, `frontend`) on Linux/Windows

**Project Type**: Web application (`backend/` + `frontend/`)

**Performance Goals**: Single indexed query (`tx_user_date_pay_cat_idx`) for distinct historical `payment_way` lookup per user; zero full-table scans across users

**Constraints**: Zero destructive data migrations (100% of 183+ existing transactions preserved); exact `Decimal(12, 2)` INR (`₹`) precision; strict per-user JWT isolation

**Scale/Scope**: Single-user / multi-user personal ledger with multi-year transaction history (183+ existing transactions)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)**: PASS — All `credit_usage` and `credit_exposure` aggregations continue to use `Decimal(12, 2)` via Django ORM `Coalesce(Sum(...), ZERO)` and `₹` formatting.
- **II. Multi-Year Data Durability & Persistence**: PASS — No schema or data migration is executed; all 183+ existing `Transaction` and `UserPaymentWay` records remain untouched in PostgreSQL.
- **III. Query Performance & Composite Indexing**: PASS — Distinct historical `payment_way` lookup filters by `user=request.user` on the existing `(user, transaction_date, payment_way, category)` composite index.
- **IV. Strict Validation & User Isolation**: PASS — `GET /api/payment-ways/` scopes `UserPaymentWay` and historical `Transaction.payment_way` strictly to `request.user`; `TransactionSerializer` validates new entries against `filter_options` (defaults + user's custom + user's historical) while allowing legacy edits up to 50 chars.
- **V. Automated Endpoint Testing (NON-NEGOTIABLE)**: PASS — Full `pytest` suite will be updated and verified for `payment-ways`, `transactions`, `summaries`, `analytics`, `filters`, and `export`.
- **Technology Stack & Architecture Constraints**: PASS — Plain `.js`/`.jsx` React + Vite + Tailwind frontend, DRF + `django-filter` + PostgreSQL backend.

*Post-Phase 1 Re-Check*: All design artifacts (`research.md`, `data-model.md`, `contracts/api-contracts.md`, `quickstart.md`) preserve every constitution principle with zero violations.

## Project Structure

### Documentation (this feature)

```text
specs/005-update-payment-ways/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── api-contracts.md
└── tasks.md             # Phase 2 output (/speckit-tasks command)
```

### Source Code (repository root)

```text
backend/
└── expenses/
    ├── models.py        # DEFAULT_PAYMENT_WAYS (7 items), CREDIT_PAYMENT_WAYS (3 items), INFLOW_PAYMENT_WAYS (legacy compatibility)
    ├── serializers.py   # UserPaymentWaySerializer (7-default uniqueness), TransactionSerializer (filter_options + legacy edit validation)
    ├── views.py         # PaymentWayView.get returning { selectable_options, filter_options }
    ├── analytics.py     # Uses CREDIT_PAYMENT_WAYS (3 items) & INFLOW_PAYMENT_WAYS
    └── tests/
        ├── test_payment_ways.py
        ├── test_transactions.py
        ├── test_summaries.py
        ├── test_analytics.py
        ├── test_filters_and_precision.py
        └── test_export_and_mutations.py

frontend/
└── src/
    ├── api/
    │   └── expenses.js                # PAYMENT_WAYS fallback (7 items)
    ├── pages/
    │   └── DashboardPage.jsx          # Consumes selectable_options & filter_options from /api/payment-ways/
    └── components/
        ├── TransactionFormModal.jsx   # Uses selectable_options + preserves legacy payment_way when editing
        ├── FilterBar.jsx              # Uses filter_options
        ├── SummaryCards.jsx           # Updates Credit Usage subtitle to include Flipkart Pay Later
        └── DailyGroupedList.jsx       # Updates CREDIT_WAYS set to include Flipkart Pay Later
```

**Structure Decision**: Existing `backend/` + `frontend/` web application layout is preserved. All changes are localized to the `expenses` Django app and its corresponding React API/components.

## Complexity Tracking

No constitution violations or exceptions required.
