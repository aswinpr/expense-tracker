# Implementation Plan: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Branch**: `008-quick-entry-multi-filter` | **Date**: 2026-12-14 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/spec.md)

## Summary

Extend `TransactionFilter` in `backend/expenses/filters.py` to support comma-separated multi-select `accounts`, `payment_ways`, and `categories`, `entry_type` (`expense`/`income`/`emi`), `min_amount`/`max_amount`, and multi-field `search` (`notes`, `category__name`, `payment_way`), return `filtered_totals` alongside paginated results in `TransactionViewSet.list`, and build `QuickEntryBar.jsx` (sticky desktop bar + mobile slide-over drawer, keyboard shortcuts `N`/`Enter`, `+50/+100/+500` chips, `Today/Yesterday` pills, searchable category + inline `+ New Category`, grouped accounts with live balances/limits, `Save & Add Another`) and `MultiFilterBar.jsx` (multi-select dropdowns, date presets, amount range, debounced search, removable chips, live filtered totals, mobile drawer, and `URLSearchParams` sync).

## Technical Context

**Language/Version**: Python 3.12/3.13 (Django / DRF backend), JavaScript ES2022+ (`.js`/`.jsx` React frontend — no TypeScript)

**Primary Dependencies**: Django 5.1, Django REST Framework, `django-filter`, React, Vite, Tailwind CSS, Axios

**Storage**: PostgreSQL (no schema migrations required)

**Testing**: `pytest` / `pytest-django` (`docker compose exec backend pytest`), `npm run build` (Vite production build)

**Target Platform**: Docker Compose (`postgres`, `backend`, `frontend`) — desktop & mobile (`< 640px`)

**Project Type**: Web application (`backend/` + `frontend/`)

**Performance Goals**: Single filtered aggregate + paginated query per `GET /api/transactions/` call; `300ms` debounced search input

**Constraints**: Exact `Decimal(12, 2)` INR (`₹`) precision; 100% backward compatibility with existing single-value filters and legacy payment ways; zero TypeScript

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)**: PASS — `filtered_totals` uses PostgreSQL `Decimal(12, 2)` `Coalesce(Sum(...), ZERO)` and `₹` formatting.
- **II. Multi-Year Data Durability & Persistence**: PASS — No schema or data migrations required.
- **III. Query Performance & Composite Indexing**: PASS — Multi-filter lookups align with `(user, transaction_date, payment_way, category)`.
- **IV. Strict Validation & User Isolation**: PASS — `start_date <= end_date` and `min_amount <= max_amount` validated; all queries scoped to `request.user`.
- **V. Automated Endpoint Testing (NON-NEGOTIABLE)**: PASS — `test_filters_and_precision.py` expanded with multi-account, multi-category, `entry_type=emi`, `min_amount`/`max_amount`, multi-field `search`, and `filtered_totals` assertions.
- **Technology Stack & Architecture Constraints**: PASS — Plain `.js`/`.jsx` React + Tailwind CSS.

## Project Structure

### Documentation (this feature)

```text
specs/008-quick-entry-multi-filter/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── api-contracts.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
└── expenses/
    ├── filters.py                           # Multi-value accounts, payment_ways, categories, entry_type, min/max amount, multi-field search
    ├── views.py                             # TransactionViewSet.list returning filtered_totals
    └── tests/
        └── test_filters_and_precision.py    # Multi-filter + filtered_totals pytest coverage

frontend/
└── src/
    ├── pages/
    │   └── DashboardPage.jsx                # URLSearchParams sync + QuickEntryBar + MultiFilterBar integration
    └── components/
        ├── QuickEntryBar.jsx                # Sticky Quick-Add bar + mobile slide-over drawer + keyboard shortcuts
        └── MultiFilterBar.jsx               # Simultaneous multi-filter bar + active chips + live totals + mobile drawer
```

## Complexity Tracking

No constitution violations or exceptions required.
