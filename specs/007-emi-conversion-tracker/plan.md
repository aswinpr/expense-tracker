# Implementation Plan: Convert to EMI & Installment Tracker

**Branch**: `007-emi-conversion-tracker` | **Date**: 2026-12-14 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/spec.md)

## Summary

Add `EMIPlan` and `EMIInstallment` models via additive migration `0005_emi_plans.py`, implement `Decimal` amortization schedule generation in `backend/expenses/emi.py`, update `PaymentAccount` PostgreSQL `Subquery` aggregations so unpaid EMI principal blocks credit without double-counting `source_transaction`, expose `POST /api/transactions/{id}/convert-to-emi/`, `GET`/`POST /api/emis/`, and `POST /api/emis/{id}/pay-installment/`, and build the React `ConvertToEmiModal`, `ActiveEmis`, `PayEmiModal`, and ledger/form EMI controls.

## Technical Context

**Language/Version**: Python 3.12/3.13 (Django / DRF backend), JavaScript ES2022+ (`.js`/`.jsx` React frontend — no TypeScript)

**Primary Dependencies**: Django 5.1, Django REST Framework, `django-filter`, `djangorestframework-simplejwt`, React, Vite, Tailwind CSS, Axios

**Storage**: PostgreSQL (Docker Compose named volume `pgdata`) with additive migration `0005_emi_plans.py`

**Testing**: `pytest` / `pytest-django` (`docker compose exec backend pytest`), `npm run build` (Vite production build)

**Target Platform**: Docker Compose (`postgres`, `backend`, `frontend`)

**Project Type**: Web application (`backend/` + `frontend/`)

**Performance Goals**: Single correlated `Subquery` aggregation query on `PaymentAccount` (`GET /api/accounts/`) and `prefetch_related("installments")` on `GET /api/emis/`

**Constraints**: Zero double-counting of converted purchases; exact `Decimal(12, 2)` INR (`₹`) precision; zero alteration of unrelated historical records; strict per-user JWT isolation

**Scale/Scope**: Multi-year personal ledger with 3–24 month EMI schedules per plan

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)**: PASS — Schedule generation and aggregations use `Decimal(12, 2)` (`ROUND_HALF_UP`), with final-installment remainder adjustment so `sum(principal_component) == principal_amount`.
- **II. Multi-Year Data Durability & Persistence**: PASS — Additive migration `0005_emi_plans.py` creates `EMIPlan` and `EMIInstallment` only; existing `Transaction` and `PaymentAccount` rows remain untouched.
- **III. Query Performance & Composite Indexing**: PASS — Correlated `Subquery` filters on indexed FK columns (`emi_plan__account_id`, `paid_from_account_id`, `is_paid`).
- **IV. Strict Validation & User Isolation**: PASS — JWT auth and `request.user` ownership enforced on all EMI endpoints; credit-account-only conversion, duplicate conversion guard, and positive tenure/amount validation.
- **V. Automated Endpoint Testing (NON-NEGOTIABLE)**: PASS — `backend/expenses/tests/test_emi.py` covers conversion, direct EMI creation, 0% & interest-bearing schedules, credit limit blocking/restoration, bank deduction, and isolation.
- **Technology Stack & Architecture Constraints**: PASS — Plain `.js`/`.jsx` React + Vite + Tailwind frontend, DRF + PostgreSQL backend.

*Post-Phase 1 Re-Check*: All design artifacts (`research.md`, `data-model.md`, `contracts/api-contracts.md`, `quickstart.md`) satisfy every constitution principle.

## Project Structure

### Documentation (this feature)

```text
specs/007-emi-conversion-tracker/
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
    ├── models.py                    # EMIStatus, EMIPlan, EMIInstallment
    ├── emi.py                       # Decimal amortization & due-date schedule generator
    ├── migrations/
    │   └── 0005_emi_plans.py        # Additive migration for EMIPlan & EMIInstallment
    ├── serializers.py               # EMIPlanSerializer, EMIInstallmentSerializer, ConvertToEMISerializer, CreateEMISerializer, PayInstallmentSerializer, TransactionSerializer.emi_plan_id
    ├── views.py                     # Updated _annotated_accounts_queryset, EMIListCreateView, EMIPayInstallmentView, TransactionViewSet.convert_to_emi
    ├── urls.py                      # /api/emis/, /api/emis/<id>/pay-installment/
    └── tests/
        └── test_emi.py              # Automated EMI conversion, math, repayment, and isolation tests

frontend/
└── src/
    ├── api/
    │   └── expenses.js              # fetchEmis, createEmi, convertTransactionToEmi, payEmiInstallment
    ├── pages/
    │   └── DashboardPage.jsx        # ActiveEmis + ConvertToEmiModal + PayEmiModal integration
    └── components/
        ├── ActiveEmis.jsx           # Active EMIs summary cards + expandable installment schedule
        ├── ConvertToEmiModal.jsx    # Convert to EMI modal with live EMI preview
        ├── PayEmiModal.jsx          # Pay Installment modal with bank/wallet selector
        ├── DailyGroupedList.jsx     # "Convert to EMI" button + "EMI" badge on credit/pay-later rows
        └── TransactionFormModal.jsx # Optional "Convert this purchase to EMI" toggle for new credit purchases
```

**Structure Decision**: Extends `backend/expenses/` and `frontend/src/` cleanly with modular EMI schedule logic (`emi.py`) and dedicated React components.

## Complexity Tracking

No constitution violations or exceptions required.
