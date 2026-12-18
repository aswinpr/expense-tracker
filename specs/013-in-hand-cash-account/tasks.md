---

description: "Task list for In-Hand Cash Core Account & ATM Withdrawal Transfers"
---

# Tasks: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Input**: Design documents from `/specs/013-in-hand-cash-account/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/spec.md), [research.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/013-in-hand-cash-account/contracts/api-contracts.md)

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational (Models, Seed Migration & Classifier)

- [X] T001 [US1] Add `AccountCategory.CASH = "cash"`, include `AccountCategory.CASH` in `LIQUID_ACCOUNT_CATEGORIES`, add `("In-Hand Cash", AccountCategory.CASH)` to `DEFAULT_ACCOUNTS`, and add `"In-Hand Cash"` to `DEFAULT_PAYMENT_WAYS` in `backend/expenses/models.py`
- [X] T002 [US1] Create idempotent non-destructive migration `backend/expenses/migrations/0008_in_hand_cash_account.py` altering `PaymentAccount.account_category` choices and seeding `"In-Hand Cash"` for every user without modifying existing transactions, then run `docker compose exec backend python manage.py migrate`
- [X] T003 [P] [US2] Update `_classify_sbi_transfer` in `backend/expenses/importer.py` to classify `"ATM WDL"` / `"ATM CASH"` debit rows as `Transfer` (`SBI Bank Account` → `In-Hand Cash`)

---

## Phase 2: Backend Tests (`US1`, `US2`, `US3`)

- [X] T004 [P] [US1] Update 8-default assertions in `backend/expenses/tests/test_payment_ways.py` and add cash opening balance / `Total Liquid Balance` test in `backend/expenses/tests/test_accounts.py`
- [X] T005 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_transfers_splits_import.py` covering `SBI → In-Hand Cash` ATM withdrawal transfer (zero double-counting), cash expense + split payment, `"ATM WDL"` / `"ATM CASH"` importer classification, and legacy `"ATM"` data preservation

---

## Phase 3: Frontend Updates (`US1`, `US2`)

- [X] T006 [P] [US1] Add `"In-Hand Cash"` to `PAYMENT_WAYS` in `frontend/src/api/expenses.js` and add `cash` option in `frontend/src/components/AddAccountModal.jsx`
- [X] T007 [P] [US1] Add `"cash"` label and banknote icon badge (`💵`) in `frontend/src/components/AccountsOverview.jsx` and `frontend/src/components/dashboard/AccountsQuickStrip.jsx`, and update `Total Liquid Balance` subtitle in `frontend/src/pages/DashboardPage.jsx`

---

## Phase 4: Verification

- [X] T008 Run full backend `pytest` suite via `docker compose exec backend pytest`
- [X] T009 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
