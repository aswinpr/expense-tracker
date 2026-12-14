---

description: "Task list for updating default Payment Way options with zero-loss backward compatibility"
---

# Tasks: Update Default Payment Way Options

**Input**: Design documents from `/specs/005-update-payment-ways/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/spec.md), [research.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/005-update-payment-ways/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`, `US4`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Baseline Verification)

**Purpose**: Verify the existing backend test suite passes before making changes.

- [X] T001 Run baseline backend test suite in `backend/` with `pytest` to confirm existing tests pass before modifications

---

## Phase 2: Foundational (Shared Constants & Fallbacks)

**Purpose**: Update the canonical Payment Way and Credit lists shared across backend views, serializers, analytics, and frontend API helpers.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T002 Update `DEFAULT_PAYMENT_WAYS` to the 7 core accounts (`"SBI Bank Account"`, `"Kotak Bank Account"`, `"Amazon Pay Wallet"`, `"Amazon Pay Later"`, `"Amazon Gift Card"`, `"ICICI Credit Card"`, `"Flipkart Pay Later"`), update `CREDIT_PAYMENT_WAYS` to include `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"`, and retain `INFLOW_PAYMENT_WAYS` (`"Salary"`, `"Send by Brother"`) for legacy inflow compatibility in `backend/expenses/models.py` (per `data-model.md` domain constants)
- [X] T003 [P] Update `PAYMENT_WAYS` fallback array to the 7 core accounts in `frontend/src/api/expenses.js`

**Checkpoint**: Shared constants are aligned across backend and frontend — user story work can now begin.

---

## Phase 3: User Story 1 - Updated Core Payment Way Dropdown with Custom Support (Priority: P1) 🎯 MVP

**Goal**: Deliver the updated 7 default Payment Ways + user custom `UserPaymentWay` options + `+ Add Custom` in `GET /api/payment-ways/` (`selectable_options`) and the Add/Edit Transaction form dropdown.

**Independent Test**: `GET /api/payment-ways/` returns `selectable_options` with the 7 defaults followed by user's `UserPaymentWay` records; `POST /api/payment-ways/` rejects duplicates against the 7 defaults; Add Transaction form renders the 7 defaults + customs + `+ Add Custom`.

### Tests for User Story 1

- [X] T004 [P] [US1] Update and add `pytest` tests in `backend/expenses/tests/test_payment_ways.py` verifying `GET /api/payment-ways/` returns `selectable_options` with the exact 7 `DEFAULT_PAYMENT_WAYS` + user's `UserPaymentWay` entries, and `POST /api/payment-ways/` enforces uniqueness against the 7 defaults
- [X] T005 [P] [US1] Update `pytest` tests in `backend/expenses/tests/test_transactions.py` to create transactions with the 7 new defaults and custom payment ways while rejecting unrecognized strings on new transactions

### Implementation for User Story 1

- [X] T006 [US1] Update `UserPaymentWaySerializer.validate_name` in `backend/expenses/serializers.py` to check case-insensitive uniqueness against `DEFAULT_PAYMENT_WAYS` (per `data-model.md` `UserPaymentWay.name`)
- [X] T007 [US1] Update `PaymentWayView.get` in `backend/expenses/views.py` to build and return `selectable_options` (the 7 `DEFAULT_PAYMENT_WAYS` objects followed by serialized `UserPaymentWay` objects for `request.user`) per `contracts/api-contracts.md`
- [X] T008 [US1] Update `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx` to store `selectableOptions` from `GET /api/payment-ways/` and pass them to `TransactionFormModal`
- [X] T009 [US1] Update `TransactionFormModal.jsx` in `frontend/src/components/TransactionFormModal.jsx` to render `selectableOptions` followed by `+ Add Custom` in the Add/Edit Payment Way dropdown

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Zero-Loss Backward Compatibility for Historical Transactions (Priority: P1)

**Goal**: Preserve 100% of existing database records (e.g., `"GPay UPI"`, `"Send by Brother"`, `"Salary"`, `"ATM"`, `"Amazon Pay Gift Card"`, custom entries) without destructive migrations, allow editing legacy records without altering their `payment_way`, and keep legacy values pre-selected in the Edit form dropdown.

**Independent Test**: Existing transactions with `"GPay UPI"` and `"Send by Brother"` remain intact in DB, retain their `entry_type`/`Inflow` classification, can be edited via `PATCH /api/transactions/{id}/` without changing `payment_way`, and pre-select their legacy value in `TransactionFormModal.jsx`.

### Tests for User Story 2

- [X] T010 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_transactions.py` verifying legacy transactions (`"GPay UPI"`, `"Send by Brother"`, `"Salary"`, `"Amazon Pay Gift Card"`, custom entries) load intact, can be edited (`PATCH`) without changing `payment_way` (and allow any non-empty string up to 50 chars when editing legacy records), and preserve `entry_type="income"` for legacy inflows
- [X] T011 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_export_and_mutations.py` verifying CSV export and mutation endpoints preserve legacy payment ways and `Inflow`/`Outflow` flow types

### Implementation for User Story 2

- [X] T012 [US2] Update `TransactionSerializer.validate_payment_way` in `backend/expenses/serializers.py` to accept any option in `filter_options` (7 defaults, user's `UserPaymentWay`, or user's distinct historical `Transaction.payment_way` values) and allow any non-empty trimmed string up to 50 characters when editing an existing legacy record (per `data-model.md` `Transaction.payment_way`)
- [X] T013 [US2] Update `TransactionFormModal.jsx` in `frontend/src/components/TransactionFormModal.jsx` so that when `initialData?.payment_way` is not in `selectableOptions`, that legacy `payment_way` is included in the `<select>` options and remains pre-selected during editing

**Checkpoint**: User Stories 1 and 2 both work independently with 100% backward compatibility.

---

## Phase 5: User Story 3 - Merged Filter & Analytics Coverage for Default, Custom, and Historical Ways (Priority: P2)

**Goal**: Populate `filter_options` in `GET /api/payment-ways/` with the merged deduplicated list of the 7 defaults, user's `UserPaymentWay` names, and distinct historical `Transaction.payment_way` values for `request.user`, and wire `filter_options` into `FilterBar.jsx` so all historical transactions remain filterable and visible in Analytics & Graphs.

**Independent Test**: `GET /api/payment-ways/` returns `filter_options` containing legacy values used by `request.user` (and isolated from other users); `FilterBar.jsx` lists all `filter_options`; filtering and Analytics breakdown return accurate results for legacy payment ways.

### Tests for User Story 3

- [X] T014 [P] [US3] Add `pytest` tests in `backend/expenses/tests/test_payment_ways.py` verifying `filter_options` merges the 7 defaults, user's `UserPaymentWay` names, and distinct historical `Transaction.payment_way` values scoped strictly to `request.user`
- [X] T015 [P] [US3] Add `pytest` tests in `backend/expenses/tests/test_filters_and_precision.py` and `backend/expenses/tests/test_analytics.py` verifying filtering by legacy payment ways (`"GPay UPI"`, `"Send by Brother"`) and `payment_way_breakdown` include all historical transactions

### Implementation for User Story 3

- [X] T016 [US3] Update `PaymentWayView.get` in `backend/expenses/views.py` to query distinct historical `Transaction.payment_way` values for `request.user` and return `filter_options` (deduplicated `selectable_options` names + sorted historical-only names) per `contracts/api-contracts.md`
- [X] T017 [US3] Update `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx` to store `filterOptions` from `GET /api/payment-ways/` and pass them to `FilterBar`
- [X] T018 [US3] Update `FilterBar.jsx` in `frontend/src/components/FilterBar.jsx` to render `filterOptions` in the Payment Way filter dropdown

**Checkpoint**: All historical, custom, and new default payment ways are filterable and visible in Analytics.

---

## Phase 6: User Story 4 - Updated Credit & Pay-Later Liability Tracking (Priority: P2)

**Goal**: Track `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"` in summary cards, daily/monthly/yearly totals, Analytics credit exposure, and transaction list credit badges.

**Independent Test**: Logging or viewing transactions across `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"` sums all three in `summary.credit_usage`, `analytics.credit_exposure` / `is_credit`, and displays credit badges/subtitles in the UI.

### Tests for User Story 4

- [X] T019 [P] [US4] Update and add `pytest` tests in `backend/expenses/tests/test_summaries.py` and `backend/expenses/tests/test_analytics.py` verifying `credit_usage` and `credit_exposure` / `is_credit` aggregate `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"` with exact `Decimal(12, 2)` precision

### Implementation for User Story 4

- [X] T020 [US4] Verify `backend/expenses/views.py` (`_summary_annotations`) and `backend/expenses/analytics.py` (`build_analytics_payload`) reference `CREDIT_PAYMENT_WAYS` from `models.py` for all credit/liability aggregations
- [X] T021 [P] [US4] Update `CREDIT_WAYS` set in `frontend/src/components/DailyGroupedList.jsx` to include `"Flipkart Pay Later"`
- [X] T022 [P] [US4] Update the Credit Usage card subtitle in `frontend/src/components/SummaryCards.jsx` to `"ICICI Credit Card, Amazon Pay Later & Flipkart Pay Later"`

**Checkpoint**: Credit & Pay-Later metrics are synchronized across backend and frontend.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final full-suite verification and frontend build check.

- [X] T023 Run full backend `pytest` suite in `backend/` and verify all tests pass with zero failures or skipped assertions
- [X] T024 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
- [X] T025 Validate end-to-end scenarios in `specs/005-update-payment-ways/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — run immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — **BLOCKS** all user stories.
- **Phase 3 (US1 - P1)** & **Phase 4 (US2 - P1)**: Both depend on Phase 2. US2's `TransactionSerializer` update (`T012`) and `TransactionFormModal.jsx` update (`T013`) build cleanly alongside or right after US1 (`T006`–`T009`).
- **Phase 5 (US3 - P2)**: Depends on Phase 2 (`T002`, `T003`) and `PaymentWayView.get` (`T007`).
- **Phase 6 (US4 - P2)**: Depends on Phase 2 (`T002` `CREDIT_PAYMENT_WAYS`).
- **Phase 7 (Polish)**: Depends on all user stories complete.

### Parallel Opportunities

- `T002` (backend `models.py`) and `T003` (frontend `expenses.js`) can run in parallel.
- Within each story, test tasks marked `[P]` (`T004`/`T005`, `T010`/`T011`, `T014`/`T015`) can run in parallel.
- Frontend polish/badge updates `T021` (`DailyGroupedList.jsx`) and `T022` (`SummaryCards.jsx`) can run in parallel.
- Final verification `T023` (`pytest`) and `T024` (`npm run build`) can run in parallel.

---

## Parallel Example: User Story 1

```bash
# Write US1 tests in parallel:
Task: "Update/add pytest tests in backend/expenses/tests/test_payment_ways.py"
Task: "Update pytest tests in backend/expenses/tests/test_transactions.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 + User Story 2)

1. Complete Phase 1 (Baseline) + Phase 2 (Foundational constants).
2. Complete Phase 3 (US1: 7 defaults + `selectable_options` + Add/Edit form).
3. Complete Phase 4 (US2: Zero-loss legacy edit compatibility in `TransactionSerializer` + `TransactionFormModal.jsx`).
4. **STOP and VALIDATE**: Run `pytest` to confirm new defaults and legacy edits both work cleanly.

### Incremental Delivery

5. Complete Phase 5 (US3: `filter_options` + `FilterBar.jsx` + Analytics historical coverage).
6. Complete Phase 6 (US4: 3-way Credit & Pay-Later tracking across `summary`, `analytics`, `SummaryCards.jsx`, and `DailyGroupedList.jsx`).
7. Complete Phase 7 (Full `pytest` + `npm run build` + `quickstart.md` verification).
