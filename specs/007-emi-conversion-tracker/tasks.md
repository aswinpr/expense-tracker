---

description: "Task list for Convert to EMI & Installment Tracker"
---

# Tasks: Convert to EMI & Installment Tracker

**Input**: Design documents from `/specs/007-emi-conversion-tracker/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/spec.md), [research.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/007-emi-conversion-tracker/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`, `US4`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Baseline Verification)

**Purpose**: Verify the existing backend test suite passes before adding EMI models and migrations.

- [X] T001 Run baseline backend test suite via `docker compose exec backend pytest` to confirm all 33 existing tests pass

---

## Phase 2: Foundational (Models, Amortization Helper & Migration)

**Purpose**: Create `EMIStatus`, `EMIPlan`, `EMIInstallment`, additive migration `0005_emi_plans.py`, `Decimal` amortization engine (`emi.py`), and frontend EMI API helpers.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T002 Add `EMIStatus`, `EMIPlan`, and `EMIInstallment` models in `backend/expenses/models.py` (per `data-model.md` `EMIPlan.principal_amount`, `EMIPlan.interest_rate`, `EMIPlan.processing_fee`, `EMIPlan.tenure_months`, `EMIPlan.monthly_emi`, `EMIPlan.status`, `EMIInstallment.installment_number`, `EMIInstallment.principal_component`, `EMIInstallment.total_amount`)
- [X] T003 [P] Implement `generate_emi_schedule` (`0%` No-Cost EMI, reducing-balance interest EMI, flat monthly EMI override, processing fee on month 1, and calendar month-stepping with exact paisa remainder absorption) in `backend/expenses/emi.py`
- [X] T004 Create additive migration `backend/expenses/migrations/0005_emi_plans.py` and run `docker compose exec backend python manage.py migrate`
- [X] T005 [P] Add `fetchEmis`, `createEmi`, `convertTransactionToEmi`, and `payEmiInstallment` API client functions in `frontend/src/api/expenses.js`

**Checkpoint**: EMI schema, migration, amortization engine, and frontend API helpers are ready.

---

## Phase 3: User Story 1 - Convert Credit Purchase to EMI or Create New EMI Purchase (Priority: P1) 🎯 MVP

**Goal**: Enable `POST /api/transactions/{id}/convert-to-emi/` and `POST /api/emis/` (direct new EMI purchase) with strict validation, duplicate-conversion prevention, and UI modals (`ConvertToEmiModal.jsx`, ledger row `"Convert to EMI"` button, and optional EMI toggle in `TransactionFormModal.jsx`).

**Independent Test**: Converting a `₹20,000.00` `ICICI Credit Card` expense (or creating a new EMI purchase) generates the full `EMIPlan` + `EMIInstallment` schedule, prevents duplicate conversion, and exposes `emi_plan_id` on `TransactionSerializer`.

### Tests for User Story 1

- [X] T006 [P] [US1] Add `pytest` tests in `backend/expenses/tests/test_emi.py` verifying `₹20,000.00` transaction conversion (`0%` No-Cost EMI and reducing-balance interest EMI), direct `POST /api/emis/` creation, exact paisa principal sum, rejection of non-credit/duplicate conversions, and per-user isolation

### Implementation for User Story 1

- [X] T007 [US1] Add `EMIInstallmentSerializer`, `EMIPlanSerializer`, `ConvertToEMISerializer`, `CreateEMISerializer`, and `emi_plan_id` on `TransactionSerializer` in `backend/expenses/serializers.py` (per `data-model.md` `EMIPlan` and `EMIInstallment`)
- [X] T008 [US1] Implement `TransactionViewSet.convert_to_emi` (`POST /api/transactions/{id}/convert-to-emi/`) and `EMIListCreateView` (`GET`/`POST /api/emis/`) in `backend/expenses/views.py`, and register `/api/emis/` in `backend/expenses/urls.py`
- [X] T009 [P] [US1] Build `ConvertToEmiModal.jsx` in `frontend/src/components/ConvertToEmiModal.jsx` with Tenure presets (`3, 6, 9, 12, 18, 24`), Interest Rate `% p.a.` / Flat Monthly EMI toggle, Processing Fee, Start Date, and live EMI preview
- [X] T010 [P] [US1] Update `DailyGroupedList.jsx` in `frontend/src/components/DailyGroupedList.jsx` to show an `"EMI"` badge on converted rows and a `"Convert to EMI"` button on unconverted Credit Card / Pay Later expense rows
- [X] T011 [US1] Update `TransactionFormModal.jsx` in `frontend/src/components/TransactionFormModal.jsx` to support optional `"Convert this purchase to EMI"` inputs when creating a new Credit Card / Pay Later expense

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Credit Limit Blocking & Installment Repayment Math (Priority: P1)

**Goal**: Update `_annotated_accounts_queryset` so converted `source_transaction` rows are excluded from `agg_outflows` while unpaid `EMIInstallment.principal_component` blocks credit (`Available Credit = Credit Limit − Unbilled Regular Spend − Remaining EMI Principal`), and implement `POST /api/emis/{id}/pay-installment/` to restore credit limit and deduct from the paying bank/wallet account without double-counting principal.

**Independent Test**: Converting a `₹20,000.00` `ICICI Credit Card` purchase keeps `Available Credit` blocked at `Limit - 20000` (not `Limit - 40000`) and `Summary.total_outflows` at `20000`; paying Installment 1 (`₹5,000.00` principal + interest/fee) from `SBI Bank Account` restores `ICICI Credit Card` `Available Credit` by `₹5,000.00` and deducts `total_amount` from `SBI Bank Account`.

### Tests for User Story 2

- [X] T012 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_emi.py` verifying credit limit blocking without double-counting, `POST /api/emis/{id}/pay-installment/` restoring `Available Credit` by principal only, deducting `total_amount` from `paid_from_account`, logging interest/fee separately, completing the plan on final installment, and rejecting already-paid installments

### Implementation for User Story 2

- [X] T013 [US2] Update `_annotated_accounts_queryset` and `PaymentAccountSerializer` in `backend/expenses/views.py` and `backend/expenses/serializers.py` to exclude `emi_plan__isnull=False` from `agg_outflows`, add `agg_emi_principal` (blocked credit) and `agg_emi_principal_paid` (bank deduction), and compute `used_amount = unbilled_regular_spend + remaining_emi_principal`
- [X] T014 [US2] Implement `PayInstallmentSerializer` in `backend/expenses/serializers.py` and `EMIPayInstallmentView` (`POST /api/emis/{id}/pay-installment/`) in `backend/expenses/views.py` + `backend/expenses/urls.py`, marking installment paid, updating `EMIPlan.status` to `completed` when finished, and logging `interest + fee` as a separate `Transaction` when `> 0`

**Checkpoint**: Credit limit blocking, restoration, and bank account deductions are 100% accurate.

---

## Phase 5: User Story 3 - Active EMIs Dashboard & Expandable Installment Schedule (Priority: P2)

**Goal**: Build `ActiveEmis.jsx` and `PayEmiModal.jsx` and integrate them into `DashboardPage.jsx` so users can inspect active/completed EMIs, expand month-by-month schedules, and pay upcoming installments in one click.

**Independent Test**: `ActiveEmis.jsx` renders active plans (`paid / total`, remaining principal, monthly EMI, next due date), expands the installment schedule table, and `PayEmiModal.jsx` pays an installment and refreshes `AccountsOverview`, `ActiveEmis`, `SummaryCards`, and `DailyGroupedList`.

### Implementation for User Story 3

- [X] T015 [P] [US3] Build `ActiveEmis.jsx` in `frontend/src/components/ActiveEmis.jsx` displaying each EMI plan card (`title`, `account_name`, `principal_amount`, `monthly_emi`, `paid_count / tenure_months`, `remaining_principal`, `next_due_date`, `Pay EMI` button) and expandable installment schedule table
- [X] T016 [P] [US3] Build `PayEmiModal.jsx` in `frontend/src/components/PayEmiModal.jsx` allowing selection of paying Bank / Wallet / Gift Card account and payment date
- [X] T017 [US3] Integrate `ActiveEmis`, `ConvertToEmiModal`, and `PayEmiModal` into `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx`, refreshing `emis`, `accounts`, `transactions`, and `summary` after every EMI action

**Checkpoint**: Full EMI dashboard, schedule, and one-click payment UI are integrated.

---

## Phase 6: User Story 4 - Backward Compatibility with Existing Records (Priority: P1)

**Goal**: Ensure all pre-existing transactions, account balances, and credit limits remain untouched and unconverted credit spend continues to calculate identically.

**Independent Test**: Pre-existing regular transactions and account balances remain identical before and after migration `0005_emi_plans`.

### Tests for User Story 4

- [X] T018 [P] [US4] Add `pytest` test in `backend/expenses/tests/test_emi.py` verifying pre-existing regular transactions, liquid balances, and credit limits remain unchanged when `EMIPlan` records exist on other transactions

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final full-suite verification and frontend build check.

- [X] T019 Run full backend `pytest` suite via `docker compose exec backend pytest` and verify all tests pass with zero failures or skipped assertions
- [X] T020 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
- [X] T021 Validate `specs/007-emi-conversion-tracker/quickstart.md` scenarios

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — run immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — **BLOCKS** all user stories.
- **Phase 3 (US1 - P1)** & **Phase 4 (US2 - P1)** & **Phase 6 (US4 - P1)**: Depend on Phase 2 completion.
- **Phase 5 (US3 - P2)**: Depends on Phase 3 & Phase 4 backend endpoints (`GET /api/emis/`, `POST /api/emis/{id}/pay-installment/`).
- **Phase 7 (Polish)**: Depends on all user stories complete.

### Parallel Opportunities

- `T003` (`emi.py`) and `T005` (`expenses.js`) can run in parallel with `T002`/`T004`.
- `T009` (`ConvertToEmiModal.jsx`) and `T010` (`DailyGroupedList.jsx`) can run in parallel.
- `T015` (`ActiveEmis.jsx`) and `T016` (`PayEmiModal.jsx`) can run in parallel.
- `T019` (`pytest`) and `T020` (`npm run build`) can run in parallel.
