# Tasks: Cash Spending, Split Payments & Cash Reconciliation

**Input**: Design documents from `specs/014-cash-spending-reconciliation/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/api-contracts.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story mapping (`[US1]`, `[US2]`, `[US3]`)
- Exact file paths included in every task description.

---

## Phase 1: Foundational Verification (Shared Backend Ledger)

**Purpose**: Confirm `PaymentAccount` (`account_category="cash"`) and Analytics aggregations count cash expenses accurately while excluding bank-to-cash ATM transfers.

- [X] T001 Verify `_annotated_accounts_queryset` and analytics summary/trends queries count `entry_type="expense"` on `PaymentAccount` (`data-model.md` `PaymentAccount.account_category="cash"`) as outflows while excluding `entry_type="transfer"` in `backend/expenses/views.py`

**Checkpoint**: Backend cash expense & transfer exclusion behavior confirmed.

---

## Phase 2: User Story 1 - Fast Cash Expense Entry with Live Balance & Overdraft Hint (Priority: P1) 🎯 MVP

**Goal**: Enable fast cash expense entry in `QuickEntryBar.jsx` with live `"In-Hand Cash (₹...)"` balance display, exact balance deduction + analytics inclusion, and a subtle non-blocking inline low-cash warning.

**Independent Test**: Set `"In-Hand Cash"` opening balance to ₹1,500.00, log an ATM withdrawal transfer (`SBI -> In-Hand Cash`) and a ₹250.00 cash expense, verify balance & analytics totals, and enter an amount exceeding current cash balance to verify the non-blocking inline warning.

### Tests for User Story 1

- [X] T002 [P] [US1] Add pytest test verifying ATM withdrawal transfer (`SBI Bank Account -> In-Hand Cash`) followed by cash expense deducts `"In-Hand Cash"` remaining balance and counts the cash expense (while excluding the ATM transfer) in Analytics summary/trends in `backend/expenses/tests/test_cash_reconciliation.py`

### Implementation for User Story 1

- [X] T003 [US1] Ensure `QuickEntryBar.jsx` displays `"In-Hand Cash (₹...)"` with live remaining balance in the Expense Payment Account selector and shows a subtle non-blocking inline warning when the entered expense exceeds the live `"In-Hand Cash"` balance in `frontend/src/components/QuickEntryBar.jsx`

**Checkpoint**: User Story 1 is independently functional and testable.

---

## Phase 3: User Story 2 - Cash + Digital Split Purchases (Priority: P2)

**Goal**: Ensure `"In-Hand Cash"` is selectable with live balance in Split Payment pickers and displays the non-blocking low-cash warning if the cash split portion exceeds the current cash balance.

**Independent Test**: Enable Split Payment on a ₹500.00 expense, assign ₹200.00 to `"In-Hand Cash"` and ₹300.00 to `"SBI Bank Account"`, save, and verify both balances deduct accurately and Analytics records ₹500.00 once.

### Tests for User Story 2

- [X] T004 [P] [US2] Add pytest test verifying a Cash + SBI Bank Account split expense (`TransactionSplit` per `data-model.md`) deducts each portion from its respective `PaymentAccount` and counts once in Analytics in `backend/expenses/tests/test_cash_reconciliation.py`

### Implementation for User Story 2

- [X] T005 [US2] Update Split Payment account pickers in `QuickEntryBar.jsx` to include `"In-Hand Cash"` with its live formatted balance and trigger the non-blocking inline low-cash warning when the `"In-Hand Cash"` split amount exceeds its current balance in `frontend/src/components/QuickEntryBar.jsx`

**Checkpoint**: User Stories 1 and 2 work independently.

---

## Phase 4: User Story 3 - Quick Cash Reconciliation ("Count & Adjust Cash") (Priority: P3)

**Goal**: Add `POST /api/accounts/{id}/reconcile-cash/` and a `"Reconcile"` action + `ReconcileCashModal` on the `"In-Hand Cash"` card in `AccountsOverview.jsx` to compute `Actual Cash − App Balance` and log a `"Cash Adjustment / Misc"` transaction.

**Independent Test**: Click **Reconcile** on `"In-Hand Cash"`, enter actual physical cash, inspect computed difference, confirm, and verify `"In-Hand Cash"` balance equals actual cash with a single `"Cash Adjustment / Misc"` transaction.

### Tests for User Story 3

- [X] T006 [P] [US3] Add pytest tests for `POST /api/accounts/{id}/reconcile-cash/` covering negative delta (Expense), positive delta (Income), zero delta (no-op), `"Cash Adjustment / Misc"` auto-provisioning (`data-model.md` `Category`), non-cash account `400` rejection, and cross-user isolation (`404`) in `backend/expenses/tests/test_cash_reconciliation.py`

### Implementation for User Story 3

- [X] T007 [P] [US3] Add `CashReconcileSerializer` validating `actual_balance >= 0` (`Decimal(12, 2)`), optional `create_adjustment`, `transaction_date`, and `notes` per `contracts/api-contracts.md` in `backend/expenses/serializers.py`
- [X] T008 [US3] Implement `CashReconcileView` (`POST /api/accounts/<int:pk>/reconcile-cash/`) computing exact `Decimal(12, 2)` delta and atomically creating a `"Cash Adjustment / Misc"` Expense/Income `Transaction` (`data-model.md` `Transaction` & `Category`) in `backend/expenses/views.py` and register route in `backend/expenses/urls.py`
- [X] T009 [P] [US3] Add `reconcileCashAccount(accountId, payload)` API helper in `frontend/src/api/expenses.js`
- [X] T010 [US3] Create `ReconcileCashModal.jsx` displaying current App Balance, Actual Physical Cash input, live computed difference, and confirm button in `frontend/src/components/ReconcileCashModal.jsx`
- [X] T011 [US3] Add `"Reconcile"` button on `account_category === "cash"` cards in `frontend/src/components/AccountsOverview.jsx` and wire `ReconcileCashModal` + data refresh in `frontend/src/pages/DashboardPage.jsx`

**Checkpoint**: All 3 user stories are independently functional.

---

## Phase 5: Polish & Cross-Cutting Verification

**Purpose**: Verify full backend suite and production Vite build pass cleanly.

- [X] T012 Run full backend `pytest` suite (`docker compose exec backend pytest`) and confirm all tests pass without regressions
- [X] T013 Run `cd frontend; npm run build` and confirm zero Vite build errors

---

## Dependencies & Execution Order

- **Phase 1 (`T001`)**: Immediate verification, no prerequisites.
- **Phase 2 (`T002`–`T003`)**: Depends on Phase 1. `T002` (backend test) and `T003` (frontend `QuickEntryBar.jsx`) can run in parallel.
- **Phase 3 (`T004`–`T005`)**: `T004` (backend test) can run in parallel with `T002`; `T005` modifies `QuickEntryBar.jsx` after `T003`.
- **Phase 4 (`T006`–`T011`)**: `T007` & `T009` can run in parallel; `T008` depends on `T007`; `T006` verifies `T008`; `T010` & `T011` depend on `T009`.
- **Phase 5 (`T012`–`T013`)**: Run after all implementation tasks complete.

## Implementation Strategy

- **MVP First**: Complete `T001`–`T003` first to deliver fast cash expense entry with live balance and non-blocking low-cash warning.
- **Incremental Delivery**: Add split payment verification (`T004`–`T005`), then Cash Reconciliation (`T006`–`T011`), followed by final test/build verification (`T012`–`T013`).
