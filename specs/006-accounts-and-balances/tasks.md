---

description: "Task list for Accounts & Balances system with non-destructive historical transaction linking"
---

# Tasks: Accounts & Balances System

**Input**: Design documents from `/specs/006-accounts-and-balances/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/spec.md), [research.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/006-accounts-and-balances/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`, `US4`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Baseline Verification)

**Purpose**: Verify the existing backend test suite passes before adding Accounts & Balances models and migrations.

- [X] T001 Run baseline backend test suite via `docker compose exec backend pytest` to confirm all 29 existing tests pass

---

## Phase 2: Foundational (Models & Non-Destructive Seed Migration)

**Purpose**: Create `PaymentAccount`, `BillRepayment`, nullable `Transaction.account` FK, and the non-destructive migration that seeds the 7 default accounts and links matching historical transactions.

**⚠️ CRITICAL**: No user story implementation can begin until this phase is complete.

- [X] T002 Add `AccountCategory`, `DEFAULT_ACCOUNTS`, `PaymentAccount`, `BillRepayment`, `ensure_default_accounts_for_user`, and nullable `Transaction.account` FK (plus automatic account resolution on `Transaction.save`) in `backend/expenses/models.py` (per `data-model.md` `PaymentAccount.name`, `PaymentAccount.account_category`, `PaymentAccount.opening_balance`, `PaymentAccount.credit_limit`, `BillRepayment.amount`, `Transaction.account`)
- [X] T003 Create non-destructive migration `backend/expenses/migrations/0004_payment_accounts.py` adding `PaymentAccount`, `BillRepayment`, and `Transaction.account`, seeding the 7 default `PaymentAccount` rows per existing user, and linking matching historical `Transaction` rows (including `"Amazon Pay Gift Card"` → `"Amazon Gift Card"`) without altering `Transaction.payment_way`
- [X] T004 Run `docker compose exec backend python manage.py migrate` and verify existing transactions remain intact
- [X] T005 [P] Add `fetchAccounts`, `createAccount`, `updateAccount`, and `repayAccount` API client functions in `frontend/src/api/expenses.js`

**Checkpoint**: Database schema, seeded default accounts, historical links, and frontend API helpers are ready.

---

## Phase 3: User Story 1 - Accounts & Balances Dashboard with Opening Balances & Credit Limits (Priority: P1) 🎯 MVP

**Goal**: Expose `GET /api/accounts/` and `PATCH /api/accounts/{id}/` with PostgreSQL correlated `Subquery` aggregations for live `current_balance`, `used_amount`, `available_credit`, `total_liquid_cash`, and `total_credit_dues`, and render the `AccountsOverview` strip and `AccountBalanceModal` on the dashboard.

**Independent Test**: `GET /api/accounts/` returns the 7 seeded accounts and `summary` totals; `PATCH /api/accounts/{id}/` updates `opening_balance` or `credit_limit` with `Decimal(12, 2)` precision; `AccountsOverview.jsx` renders liquid cards, credit cards with progress bars, and `AccountBalanceModal.jsx` edits balances/limits inline.

### Tests for User Story 1

- [X] T006 [P] [US1] Add `pytest` tests in `backend/expenses/tests/test_accounts.py` verifying `GET /api/accounts/` seeds/returns all 7 default accounts, computes `current_balance`, `used_amount`, `available_credit`, `utilization_percent`, `total_liquid_cash`, and `total_credit_dues`, and `PATCH /api/accounts/{id}/` updates `opening_balance` / `credit_limit` while rejecting negative values and cross-user access

### Implementation for User Story 1

- [X] T007 [US1] Implement `PaymentAccountSerializer` (with `current_balance`, `used_amount`, `available_credit`, `utilization_percent`, and `opening_balance`/`credit_limit` validation per `data-model.md` `PaymentAccount.opening_balance`, `PaymentAccount.credit_limit`) in `backend/expenses/serializers.py`
- [X] T008 [US1] Implement `_annotated_accounts_queryset`, `PaymentAccountListCreateView` (`GET`), and `PaymentAccountDetailView` (`PATCH`) using PostgreSQL correlated `Subquery` + `Coalesce(Sum(...), ZERO)` aggregations in `backend/expenses/views.py` and register `/api/accounts/` and `/api/accounts/<int:pk>/` in `backend/expenses/urls.py`
- [X] T009 [P] [US1] Build `AccountsOverview.jsx` in `frontend/src/components/AccountsOverview.jsx` displaying `Total Liquid Cash`, `Total Credit Dues`, liquid account cards, credit/pay-later cards with utilization progress bars, and action buttons (`Set Balance` / `Set Limit`, `Pay Bill`, `+ Add Account`)
- [X] T010 [P] [US1] Build `AccountBalanceModal.jsx` in `frontend/src/components/AccountBalanceModal.jsx` for inline editing of `opening_balance` or `credit_limit` via `updateAccount`
- [X] T011 [US1] Integrate `AccountsOverview` and `AccountBalanceModal` at the top of `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx`

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Transaction & Bill Repayment Linking (Priority: P1)

**Goal**: Automatically link new/updated `Transaction` rows to matching `PaymentAccount` records, implement `POST /api/accounts/{id}/repay/` for recording credit card / pay-later bill repayments (with optional source liquid account deduction), and build `BillRepaymentModal.jsx`.

**Independent Test**: Creating/editing/deleting a `Transaction` updates the linked account's `current_balance` or `used_amount`/`available_credit`; `POST /api/accounts/{id}/repay/` reduces `used_amount`, restores `available_credit`, and deducts from `source_account` when specified.

### Tests for User Story 2

- [X] T012 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_accounts.py` verifying expense/inflow transactions update `current_balance` and `used_amount`, and `POST /api/accounts/{id}/repay/` (with and without `source_account`) restores `available_credit`, deducts `source_account.current_balance`, rejects invalid/cross-user accounts, and leaves `Transaction` summary totals unaffected

### Implementation for User Story 2

- [X] T013 [US2] Update `TransactionSerializer` (`create`, `update`, and `validate_payment_way`) in `backend/expenses/serializers.py` to accept custom `PaymentAccount` names and resolve `Transaction.account` automatically (per `data-model.md` `Transaction.account`)
- [X] T014 [US2] Implement `BillRepaymentSerializer` (validating `BillRepayment.amount`, `BillRepayment.credit_account`, and `BillRepayment.source_account` per `data-model.md`) in `backend/expenses/serializers.py`, `BillRepaymentCreateView` in `backend/expenses/views.py`, and `/api/accounts/<int:pk>/repay/` in `backend/expenses/urls.py`
- [X] T015 [P] [US2] Build `BillRepaymentModal.jsx` in `frontend/src/components/BillRepaymentModal.jsx` allowing users to pay down any credit/pay-later account with optional source liquid account selection
- [X] T016 [US2] Wire `BillRepaymentModal` and refresh `accounts` on transaction save/delete and repayment creation in `frontend/src/pages/DashboardPage.jsx`

**Checkpoint**: Transactions and bill repayments automatically keep all account balances and credit limits live.

---

## Phase 5: User Story 3 - Custom Account Creation (+ Add Account / Payment Method) (Priority: P2)

**Goal**: Support `POST /api/accounts/` for creating custom liquid (`bank`, `wallet`, `gift_card`) or credit (`credit_card`, `pay_later`) accounts, merge custom `PaymentAccount` names into `GET /api/payment-ways/` (`selectable_options` & `filter_options`), and build `AddAccountModal.jsx` integrated with the transaction dropdown.

**Independent Test**: `POST /api/accounts/` creates a private custom account with validation; `GET /api/payment-ways/` includes the custom account name; `AddAccountModal.jsx` adds the account to `AccountsOverview` and makes it immediately selectable in `TransactionFormModal.jsx`.

### Tests for User Story 3

- [X] T017 [P] [US3] Add `pytest` tests in `backend/expenses/tests/test_accounts.py` verifying `POST /api/accounts/` creates liquid and credit accounts, rejects duplicates (case-insensitive) / empty / >50-char names / negative limits, enforces per-user isolation, and exposes custom accounts in `GET /api/payment-ways/`

### Implementation for User Story 3

- [X] T018 [US3] Enable `POST /api/accounts/` in `PaymentAccountListCreateView` (`backend/expenses/views.py`) and validate unique per-user `PaymentAccount.name` in `PaymentAccountSerializer` (`backend/expenses/serializers.py`, per `data-model.md` `PaymentAccount.name`)
- [X] T019 [US3] Update `PaymentWayView.get` in `backend/expenses/views.py` to include custom `PaymentAccount` names (deduplicated) in `selectable_options` and `filter_options` per `contracts/api-contracts.md`
- [X] T020 [P] [US3] Build `AddAccountModal.jsx` in `frontend/src/components/AddAccountModal.jsx` with Account Type selector (`Bank / Wallet / Gift Card` vs. `Credit Card / Pay Later`), sub-category choice, and initial Opening Balance / Credit Limit input
- [X] T021 [US3] Integrate `AddAccountModal` into `DashboardPage.jsx` (`frontend/src/pages/DashboardPage.jsx`) and refresh both `accounts` and `paymentWays` on creation so `TransactionFormModal.jsx` updates immediately

**Checkpoint**: Custom accounts integrate seamlessly across `AccountsOverview` and the transaction dropdown.

---

## Phase 6: User Story 4 - Non-Destructive Historical Data Mapping (Priority: P1)

**Goal**: Verify and test that all existing historical transactions (including `"Amazon Pay Wallet"`, `"Amazon Pay Later"`, `"Amazon Pay Gift Card"` → `"Amazon Gift Card"`, and unmapped legacy ways like `"GPay UPI"` / `"ATM"`) remain 100% intact while accurately feeding `AccountsOverview`.

**Independent Test**: Historical transactions seeded before migration `0004` retain their original `payment_way` strings while contributing to their mapped `PaymentAccount` balances/credit usage, and unmapped legacy rows remain intact without distorting account totals.

### Tests for User Story 4

- [X] T022 [P] [US4] Add `pytest` tests in `backend/expenses/tests/test_accounts.py` verifying non-destructive mapping of historical `Transaction` records (`"Amazon Pay Wallet"`, `"Amazon Pay Later"`, `"Amazon Pay Gift Card"` → `"Amazon Gift Card"`, and unmapped `"GPay UPI"`) preserves `payment_way` strings while computing exact account balances and credit usage

### Implementation for User Story 4

- [X] T023 [US4] Verify `backend/expenses/models.py` (`ensure_default_accounts_for_user` / `resolve_account_for_payment_way`) and `0004_payment_accounts.py` handle `"Amazon Pay Gift Card"` → `"Amazon Gift Card"` mapping idempotently without mutating `Transaction.payment_way`

**Checkpoint**: 100% of existing historical records are preserved and accurately reflected in `AccountsOverview`.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final full-suite verification, frontend build check, and quickstart validation.

- [X] T024 Run full backend `pytest` suite via `docker compose exec backend pytest` and verify all tests pass with zero failures or skipped assertions
- [X] T025 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
- [X] T026 Validate `specs/006-accounts-and-balances/quickstart.md` scenarios

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — run immediately.
- **Phase 2 (Foundational)**: Depends on Phase 1 — **BLOCKS** all user stories.
- **Phase 3 (US1 - P1)**, **Phase 4 (US2 - P1)**, **Phase 5 (US3 - P2)**, **Phase 6 (US4 - P1)**: Depend on Phase 2 completion. Backend tasks within each story run before or alongside frontend tasks; `T011`, `T016`, `T021` integrate into `DashboardPage.jsx` sequentially.
- **Phase 7 (Polish)**: Depends on all user stories complete.

### Parallel Opportunities

- `T005` (`frontend/src/api/expenses.js`) can run in parallel with `T002`–`T004`.
- `T009` (`AccountsOverview.jsx`) and `T010` (`AccountBalanceModal.jsx`) can run in parallel.
- `T015` (`BillRepaymentModal.jsx`) and `T020` (`AddAccountModal.jsx`) can run in parallel with backend tasks.
- `T024` (`pytest`) and `T025` (`npm run build`) can run in parallel.

---

## Implementation Strategy

### MVP First (Phase 1–4 + Phase 6)

1. Complete Phase 1 + Phase 2 (`PaymentAccount`, `BillRepayment`, `0004_payment_accounts.py` non-destructive migration).
2. Complete Phase 3 (US1: `GET`/`PATCH /api/accounts/` + `AccountsOverview` + `AccountBalanceModal`).
3. Complete Phase 4 (US2: Transaction account linking + `POST /api/accounts/{id}/repay/` + `BillRepaymentModal`).
4. Complete Phase 6 (US4: Historical mapping verification).
5. Complete Phase 5 (US3: Custom `+ Add Account` + dropdown integration) and Phase 7 (Full `pytest` + `npm run build`).
