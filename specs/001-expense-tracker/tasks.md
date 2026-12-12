# Tasks: Multi-Year Personal Expense Tracker

**Input**: Design documents from `specs/001-expense-tracker/`
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/spec.md), [research.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/data-model.md), [api.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/contracts/api.md), [quickstart.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/quickstart.md)

**Tests**: Automated backend unit/API tests (`pytest` with `pytest-django`) are mandatory per the project constitution and user request.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`..`[US5]`)

---

## Phase 1: Setup (Docker Compose, PostgreSQL & Project Scaffolding)

**Purpose**: Initialize repository container orchestration, persistent PostgreSQL volume, Django backend project, and React + Vite + Tailwind CSS frontend project.

- [X] T001 Create `.env.example` and `docker-compose.yml` at repository root with `postgres` (`postgres:16-alpine`, healthcheck, named volume `pgdata:/var/lib/postgresql/data`), `backend`, and `frontend` services
- [X] T002 [P] Create `backend/Dockerfile`, `backend/requirements.txt` (Django, `djangorestframework`, `django-filter`, `djangorestframework-simplejwt`, `psycopg[binary]`, `django-cors-headers`, `pytest`, `pytest-django`), and `backend/pytest.ini`
- [X] T003 [P] Scaffold Django project (`backend/manage.py`, `backend/config/__init__.py`, `backend/config/wsgi.py`, `backend/config/urls.py`) and `expenses` app (`backend/expenses/__init__.py`, `backend/expenses/apps.py`)
- [X] T004 [P] Scaffold React + Vite + TypeScript + Tailwind CSS frontend (`frontend/Dockerfile`, `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/index.html`, `frontend/src/index.css`, `frontend/src/main.tsx`)

---

## Phase 2: Foundational (Core Backend Configuration & Frontend Utilities)

**Purpose**: Configure PostgreSQL connection, DRF, `django-filter`, JWT settings, CORS, healthcheck endpoint, and shared frontend API/currency utilities.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T005 Configure PostgreSQL database, DRF (`COERCE_DECIMAL_TO_STRING = True`, `DEFAULT_AUTHENTICATION_CLASSES` with `JWTAuthentication`, `DEFAULT_PERMISSION_CLASSES` with `IsAuthenticated`, `DEFAULT_FILTER_BACKENDS` with `DjangoFilterBackend`), `SIMPLE_JWT`, and `CORS_ALLOWED_ORIGINS` in `backend/config/settings.py`
- [X] T006 [P] Implement unauthenticated `GET /api/health/` endpoint in `backend/expenses/views.py` and wire root `/api/` routing in `backend/config/urls.py` and `backend/expenses/urls.py`
- [X] T007 [P] Create frontend API client with JWT token attach/refresh interceptor in `frontend/src/api/client.ts` and exact `en-IN` INR (`₹`) currency formatting + decimal validation helpers in `frontend/src/utils/currency.ts`

**Checkpoint**: Foundation ready — `docker compose up --build -d` boots PostgreSQL with `pgdata`, `/api/health/` returns `200 OK`, and frontend Vite server starts cleanly.

---

## Phase 3: User Story 1 - Private Account Registration & Multi-Year Login (Priority: P1) 🎯 MVP

**Goal**: Allow users to register and log in with JWT authentication so each user's workspace is private and isolated.

**Independent Test**: Register two users, log in as each, verify JWT tokens are issued, `/api/auth/me/` returns the authenticated user, and unauthenticated requests to protected endpoints return `401 Unauthorized`.

### Tests for User Story 1

- [X] T008 [P] [US1] Write pytest unit/API tests for registration, duplicate username/email rejection, login, token refresh, `/api/auth/me/`, and unauthenticated `401` rejection in `backend/expenses/tests/test_auth.py`

### Implementation for User Story 1

- [X] T009 [US1] Implement `RegisterSerializer` and `UserSerializer` enforcing unique `User.username`, unique `User.email`, and password validation (`User.password`) per [data-model.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/data-model.md) in `backend/expenses/serializers.py`
- [X] T010 [US1] Implement `RegisterView`, `LoginView`, `RefreshView`, and `MeView` matching [api.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/contracts/api.md) in `backend/expenses/views.py` and register `/api/auth/` routes in `backend/expenses/urls.py`
- [X] T011 [P] [US1] Implement `AuthContext` (login, register, logout, persisted JWT tokens, current user hydration) in `frontend/src/context/AuthContext.tsx` and auth API calls in `frontend/src/api/auth.ts`
- [X] T012 [US1] Build `LoginPage.tsx` and `RegisterPage.tsx` in `frontend/src/pages/` and configure protected/public routes in `frontend/src/App.tsx`

**Checkpoint**: User Story 1 is independently testable — users can register, log in, persist session across reloads, and log out.

---

## Phase 4: User Story 2 - Manual Daily Expense & Inflow Entry (Priority: P1)

**Goal**: Enable authenticated users to create transactions with exact `Decimal(12, 2)` amounts in `₹`, calendar date defaulting to today, strict 11-option `PaymentWay` dropdown, and `UserCategory` ("For What") dropdown with custom category support.

**Independent Test**: Log in, create a custom category, submit a valid transaction with `Decimal(12, 2)` amount, verify invalid amounts (`0.00`, `-5`, `1.234`) and invalid `payment_way`/foreign `category` are rejected, and confirm per-user isolation.

### Tests for User Story 2

- [X] T013 [P] [US2] Write pytest unit/API tests for listing default + user custom categories, creating custom categories, case-insensitive duplicate rejection, and deleting unreferenced/referenced custom categories in `backend/expenses/tests/test_categories.py`
- [X] T014 [P] [US2] Write pytest unit/API tests for `Transaction` creation, `Decimal(12, 2)` validation, strict 11-option `payment_way` validation, `entry_type` derivation, foreign-category rejection, and cross-user isolation in `backend/expenses/tests/test_transactions.py`

### Implementation for User Story 2

- [X] T015 [US2] Implement `UserCategory` (`UserCategory.user`, `UserCategory.name`, `UserCategory.is_default`, `UserCategory.created_at`) and `Transaction` (`Transaction.user`, `Transaction.amount`, `Transaction.transaction_date`, `Transaction.category`, `Transaction.payment_way`, `Transaction.entry_type`, `Transaction.notes`, `Transaction.created_at`, `Transaction.updated_at`) with `PaymentWay` (11 choices), `EntryType`, and composite index `tx_user_date_pay_cat_idx` per [data-model.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/data-model.md) in `backend/expenses/models.py`
- [X] T016 [US2] Generate initial schema migration (`0001_initial.py`) and data migration (`0002_seed_default_categories.py`) seeding the 10 system default `UserCategory` rows (`Food`, `Fuel`, `Groceries`, `Bills & Recharge`, `Shopping`, `Travel`, `Medical`, `Subscriptions`, `Family`, `Other`) in `backend/expenses/migrations/`
- [X] T017 [US2] Implement `UserCategorySerializer` and `TransactionSerializer` (strict `amount >= Decimal("0.01")`, 2-decimal validation, `payment_way` choice check, `entry_type` derivation, and user-accessible `category` validation) in `backend/expenses/serializers.py`
- [X] T018 [US2] Implement `CategoryViewSet` and `TransactionViewSet` (scoped to `request.user`) in `backend/expenses/views.py` and register `/api/categories/` and `/api/transactions/` routes in `backend/expenses/urls.py`
- [X] T019 [P] [US2] Create frontend category and transaction API helpers in `frontend/src/api/expenses.ts`
- [X] T020 [US2] Build `CustomCategoryModal.tsx` and `TransactionFormModal.tsx` (amount input in `₹`, date picker defaulting to today, "For What" dropdown + add custom option, strict 11-option "Payment Way" dropdown, optional note) in `frontend/src/components/`

**Checkpoint**: User Stories 1 and 2 work together — authenticated users can log entries with strict validation and custom categories.

---

## Phase 5: User Story 3 - Daily Grouped Ledger & Monthly/Yearly Summaries (Priority: P2)

**Goal**: Display transactions grouped day-by-day with daily totals, plus monthly and yearly summary cards for Inflows (`Salary`, `Send by Brother`), Outflows (remaining 9 payment ways), Net Balance, and Credit Usage (`ICICI Credit Card`, `Amazon Pay Later`).

**Independent Test**: Seed transactions across multiple dates, months, and years covering inflows, outflows, and credit usage; verify `/api/transactions/summary/` returns exact `Decimal(12, 2)` sums and the UI renders daily groups and summary cards in `₹`.

### Tests for User Story 3

- [X] T021 [P] [US3] Write pytest unit/API tests for `/api/transactions/summary/` verifying `total_inflows`, `total_outflows`, `net_balance`, `credit_usage`, `daily_totals`, `monthly_totals`, and `yearly_totals` with exact `Decimal(12, 2)` precision in `backend/expenses/tests/test_summaries.py`

### Implementation for User Story 3

- [X] T022 [US3] Implement `summary` action (`GET /api/transactions/summary/`) using PostgreSQL `Decimal` aggregations (`Coalesce`, `Sum`, `Case`, `When`) in `backend/expenses/views.py` matching [api.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/contracts/api.md)
- [X] T023 [P] [US3] Build `SummaryCards.tsx` (Total Inflows, Total Outflows, Net Balance, Credit Usage, plus monthly/yearly breakdown selector formatted in `₹`) in `frontend/src/components/SummaryCards.tsx`
- [X] T024 [US3] Build `DailyGroupedList.tsx` (grouping entries by `transaction_date` descending with each day's exact `₹` total and flow/credit badges) in `frontend/src/components/DailyGroupedList.tsx` and integrate into `frontend/src/pages/DashboardPage.tsx`

**Checkpoint**: User Story 3 is functional — users see day-grouped ledgers and accurate monthly/yearly financial summaries.

---

## Phase 6: User Story 4 - Multi-Filter Search Across Years (Priority: P2)

**Goal**: Enable simultaneous filtering by specific date, date range (`start_date` to `end_date`), month, year, `payment_way`, `category`, and text `search` in notes across both the transaction list and summary aggregations.

**Independent Test**: Seed multi-year records, apply combined query parameters (`year`, `month`, `payment_way`, `category`, `search`, `start_date`/`end_date`), verify only matching rows and recalculated totals return, and verify `start_date > end_date` returns `400 Bad Request`.

### Tests for User Story 4

- [X] T025 [P] [US4] Write pytest unit/API tests for `TransactionFilter` covering `date`, `start_date`, `end_date`, `month`, `year`, `payment_way`, `category`, `search`, combined filters, and invalid `start_date > end_date` in `backend/expenses/tests/test_filters_and_precision.py`

### Implementation for User Story 4

- [X] T026 [US4] Implement `TransactionFilter` (`django_filters.FilterSet`) supporting `date`, `start_date`, `end_date`, `month`, `year`, `payment_way`, `category`, and `search` (`notes__icontains`) with `start_date <= end_date` validation in `backend/expenses/filters.py` and attach it to `TransactionViewSet` list and `summary` actions in `backend/expenses/views.py`
- [X] T027 [US4] Build `FilterBar.tsx` (specific date, start/end date range, month/year dropdowns, Payment Way dropdown, For What dropdown, note search input, and Clear Filters button) in `frontend/src/components/FilterBar.tsx` and wire filter state to list + summary fetches in `frontend/src/pages/DashboardPage.tsx`

**Checkpoint**: User Story 4 is functional — multi-year records can be filtered simultaneously across all 6 criteria.

---

## Phase 7: User Story 5 - Edit, Delete & CSV Export (Priority: P3)

**Goal**: Allow users to edit or delete existing transactions and export filtered or full-year records as CSV.

**Independent Test**: Edit an entry's amount and category, delete an entry with confirmation, export filtered CSV and full-year CSV (`?year=2026`), and verify CSV headers, escaping, and totals.

### Tests for User Story 5

- [X] T028 [P] [US5] Write pytest unit/API tests for `PATCH`/`PUT`/`DELETE /api/transactions/{id}/` (including cross-user `404`) and `GET /api/transactions/export/` (filtered and full-year CSV output, escaping notes with commas/quotes) in `backend/expenses/tests/test_export_and_mutations.py`

### Implementation for User Story 5

- [X] T029 [US5] Implement `export` action (`GET /api/transactions/export/`) streaming CSV (`Date,Amount (INR),For What,Payment Way,Flow Type,Note`) respecting `TransactionFilter` in `backend/expenses/views.py`
- [X] T030 [US5] Add Edit and Delete buttons (with confirmation dialog) to `frontend/src/components/DailyGroupedList.tsx`, reuse `TransactionFormModal.tsx` for editing, and add Export Filtered CSV + Export Full Year CSV actions in `frontend/src/pages/DashboardPage.tsx`

**Checkpoint**: All 5 user stories are complete and independently testable.

---

## Phase 8: Polish & Cross-Cutting Verification

**Purpose**: Verify full-stack integration, automated test suite, frontend build, and multi-year Docker Compose persistence.

- [X] T031 Run full backend `pytest` suite (`docker compose exec backend pytest`) and verify 100% pass rate with zero skipped/relaxed assertions
- [X] T032 [P] Run frontend TypeScript/Vite production build (`npm run build` in `frontend/`) and verify zero build or type errors
- [ ] T033 Execute end-to-end persistence and validation checks from [quickstart.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/quickstart.md) across `docker compose down` and `docker compose up -d`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)** → No dependencies
- **Phase 2 (Foundational)** → Depends on Phase 1; blocks all user stories
- **Phase 3 (US1 - Auth, P1)** → Depends on Phase 2
- **Phase 4 (US2 - Manual Entry, P1)** → Depends on Phase 2 and Phase 3 (`User` ownership & JWT auth)
- **Phase 5 (US3 - Daily View & Summaries, P2)** → Depends on Phase 4 (`Transaction` & `UserCategory` models)
- **Phase 6 (US4 - Multi-Filter, P2)** → Depends on Phase 4 (can run in parallel with Phase 5, integrates with summary action)
- **Phase 7 (US5 - Edit, Delete & CSV Export, P3)** → Depends on Phase 4 and Phase 6 (CSV export reuses `TransactionFilter`)
- **Phase 8 (Polish)** → Depends on Phases 3–7

### Parallel Opportunities

- Phase 1: `T002`, `T003`, `T004` can run in parallel after `T001`
- Phase 2: `T006` and `T007` can run in parallel after `T005`
- Within each User Story: `[P]` test tasks and frontend API/component tasks can run alongside backend implementation once contracts are fixed
- Phase 8: `T031` and `T032` can run in parallel

### Suggested MVP Scope

- **MVP**: Phases 1–4 (`US1` + `US2`) deliver a secure, multi-user, Dockerized Expense Tracker with persistent PostgreSQL storage, JWT auth, strict `Decimal(12, 2)` `₹` entry creation, and custom categories.
- **Full Release**: Phases 5–8 add daily grouped ledger, inflow/outflow/credit summaries, 6-way multi-filtering, edit/delete, and CSV export.
