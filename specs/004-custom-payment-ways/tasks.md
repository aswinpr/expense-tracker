# Tasks: Custom Payment Way Options

**Input**: Design documents from `specs/004-custom-payment-ways/`
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/spec.md), [research.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/data-model.md), [payment-ways-api.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/contracts/payment-ways-api.md)

**Tests**: Automated `pytest` unit/API tests are mandatory per the project constitution.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)

---

## Phase 1: Foundational Schema & Migration

- [X] T001 [US1] Add `UserPaymentWay` (`UserPaymentWay.user`, `UserPaymentWay.name`, `UserPaymentWay.default_entry_type`, `UserPaymentWay.created_at`, unique constraint `uniq_user_payment_way_lower_name`) and alter `Transaction.payment_way` to `CharField(max_length=50)` + `Transaction.entry_type` derivation per [data-model.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/data-model.md) in `backend/expenses/models.py`
- [X] T002 [US1] Create migration `0003_userpaymentway_alter_transaction_payment_way.py` in `backend/expenses/migrations/`

---

## Phase 2: User Story 1 & 2 - `/api/payment-ways/` Endpoint, Validation & Isolation (Priority: P1)

### Tests

- [X] T003 [P] [US1] Write pytest tests for `GET /api/payment-ways/` (11 defaults + user customs), `POST /api/payment-ways/` (creation with `expense`/`income` default_entry_type, whitespace trimming), and transaction creation with custom payment ways in `backend/expenses/tests/test_payment_ways.py`
- [X] T004 [P] [US2] Add pytest tests for empty/over-50-char rejection, case-insensitive duplicate rejection against defaults and user customs, and cross-user isolation in `backend/expenses/tests/test_payment_ways.py`

### Implementation

- [X] T005 [US1] Implement `UserPaymentWaySerializer` and update `TransactionSerializer` (`payment_way` validated against 11 defaults + `request.user`'s `UserPaymentWay` rows, `entry_type` derived from `INFLOW_PAYMENT_WAYS` or `UserPaymentWay.default_entry_type`) in `backend/expenses/serializers.py`
- [X] T006 [US1] Implement `PaymentWayView` (`GET` merged defaults + custom list, `POST` custom creation) in `backend/expenses/views.py` and register `/api/payment-ways/` in `backend/expenses/urls.py`

---

## Phase 3: User Story 3 - Filter, CSV Export & Analytics Integration (Priority: P2)

### Tests

- [X] T007 [P] [US3] Add pytest tests verifying filtering by custom `payment_way`, CSV export `Flow Type` (`Inflow`/`Outflow`), and `/api/transactions/analytics/` `payment_way_breakdown` (`is_inflow` flag for custom `income` payment ways) in `backend/expenses/tests/test_payment_ways.py`

### Implementation

- [X] T008 [US3] Update `TransactionFilter.payment_way` to `CharFilter` in `backend/expenses/filters.py` and update `build_analytics_payload` in `backend/expenses/analytics.py` so custom `income` payment ways set `is_inflow=True`

---

## Phase 4: Frontend `.jsx` / `.js` Integration

- [X] T009 [P] [US1] Add `fetchPaymentWays()` and `createPaymentWay()` in `frontend/src/api/expenses.js`
- [X] T010 [US1] Fetch merged `paymentWays` in `frontend/src/pages/DashboardPage.jsx` and pass `paymentWays` + `onPaymentWayCreated` to `TransactionFormModal`, `FilterBar`, and `AnalyticsView`
- [X] T011 [US1] Update `frontend/src/components/TransactionFormModal.jsx` to render defaults + user custom payment ways + `+ Add Custom` option with inline name input + Expense/Income selector that persists and auto-selects the new option
- [X] T012 [P] [US3] Update `frontend/src/components/FilterBar.jsx` and `frontend/src/components/analytics/AnalyticsView.jsx` to populate the Payment Way filter dropdown from `paymentWays`

---

## Phase 5: Verification

- [X] T013 Run `python manage.py makemigrations --check --dry-run` and full `python -m pytest -v` in `backend/`
- [X] T014 [P] Run `npm run build` in `frontend/`, apply migrations in Docker (`docker compose exec backend python manage.py migrate`), and verify zero `.ts`/`.tsx` files exist in `frontend/`
