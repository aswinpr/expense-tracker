# Implementation Plan: Multi-Year Personal Expense Tracker

**Branch**: `001-expense-tracker` | **Date**: 2026-12-12 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/spec.md)

## Summary

Build a multi-year personal Expense Tracker web application using React, Vite, and Tailwind CSS on the frontend, Django REST Framework (DRF) with `django-filter` and PostgreSQL on the backend, stateless JWT authentication (`djangorestframework-simplejwt`), and Docker Compose with persistent named volumes (`pgdata`). The backend enforces exact `Decimal(12, 2)` monetary storage formatted in INR (`₹`), a composite database index on `(user, transaction_date, payment_way, category)`, strict dropdown validation for the 11 `payment_way` choices and `UserCategory` ("For What") options, daily/monthly/yearly inflow/outflow/credit-usage aggregations, CSV export, and comprehensive automated endpoint tests.

## Technical Context

**Language/Version**: Python 3.12 (Backend), TypeScript / JavaScript ES2022 + Node 20 (Frontend)

**Primary Dependencies**:
- Backend: Django 5.x, Django REST Framework, `django-filter`, `djangorestframework-simplejwt`, `psycopg[binary]`, `django-cors-headers`
- Frontend: React 18, Vite, Tailwind CSS, Axios (or Fetch API wrapper)

**Storage**: PostgreSQL 16 (via Docker Compose named volume `pgdata` for multi-year persistence)

**Testing**: Django `APITestCase` (`python manage.py test`) for all backend endpoints, validation, permissions, aggregations, and CSV export; Vite production build check (`npm run build`)

**Target Platform**: Dockerized Linux containers (`postgres`, `backend`, `frontend`) orchestrated by Docker Compose

**Project Type**: Full-stack web application (decoupled SPA frontend + REST API backend)

**Performance Goals**: Sub-second filtered ledger and summary responses across 5+ years of personal transactions (5,000+ rows per user) backed by composite indexing

**Constraints**:
- Exact `Decimal(12, 2)` storage and string-serialized JSON decimal transport (no floating-point arithmetic)
- INR (`₹`) formatting across all UI amounts
- Strict 11-option `PaymentWay` enum and user-scoped `UserCategory` validation
- Composite index on `(user, transaction_date, payment_way, category)`

**Scale/Scope**: Personal multi-year ledger per authenticated user; 10+ endpoints, 4 core UI views (Auth, Daily Ledger + Summaries, Entry/Edit Modal, Filter/Export Controls)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Constraint | Status | Verification |
|------------------------|--------|--------------|
| I. Exact Financial Precision & INR Formatting | PASS | `DecimalField(max_digits=12, decimal_places=2)` in PostgreSQL, string serialization in DRF, `en-IN` `₹` formatting in React |
| II. Multi-Year Data Durability & Persistence | PASS | PostgreSQL 16 service in `docker-compose.yml` backed by named volume `pgdata` |
| III. Query Performance & Composite Indexing | PASS | Composite index `tx_user_date_pay_cat_idx` on `(user, transaction_date, payment_way, category)` aligned with `TransactionFilter` |
| IV. Strict Validation & User Isolation | PASS | `PaymentWay` `TextChoices` (11 exact options), `UserCategory` validation, JWT auth + `user=request.user` queryset scoping |
| V. Automated Endpoint Testing | PASS | `APITestCase` suite covering auth, categories, CRUD, filters, summaries, CSV export, precision, and isolation |

*Post-Phase 1 Re-Check*: All Phase 1 artifacts (`data-model.md`, `contracts/api.md`, `quickstart.md`) satisfy all five constitution principles with zero violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-expense-tracker/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   └── api.md           # REST API & JWT contracts
└── tasks.md             # Phase 2 output (/speckit-tasks command)
```

### Source Code (repository root)

```text
docker-compose.yml
.env.example

backend/
├── Dockerfile
├── requirements.txt
├── manage.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── expenses/
    ├── models.py        # UserCategory, Transaction, PaymentWay, EntryType, composite index
    ├── migrations/      # Initial schema + default UserCategory data migration
    ├── serializers.py   # Auth, UserCategory, Transaction serializers + Decimal/choice validation
    ├── filters.py       # TransactionFilter (date, start_date, end_date, month, year, payment_way, category, search)
    ├── views.py         # Auth views, CategoryViewSet, TransactionViewSet (summary + csv export actions)
    ├── urls.py
    └── tests/
        ├── test_auth.py
        ├── test_categories.py
        ├── test_transactions.py
        ├── test_summaries_and_export.py
        └── test_filters_and_precision.py

frontend/
├── Dockerfile
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── postcss.config.js
├── index.html
└── src/
    ├── main.tsx
    ├── App.tsx
    ├── api/             # Axios/fetch client with JWT interceptor & typed endpoints
    ├── context/         # AuthContext (JWT storage, login/register/logout)
    ├── utils/           # INR (₹) formatter & decimal helpers
    ├── components/      # TransactionFormModal, FilterBar, SummaryCards, DailyGroupedList, CustomCategoryModal
    └── pages/           # LoginPage, RegisterPage, DashboardPage
```

**Structure Decision**: Decoupled two-service web application (`backend/` + `frontend/`) orchestrated with PostgreSQL via `docker-compose.yml` at the repository root.

## Complexity Tracking

No constitution violations; no complexity exceptions required.
