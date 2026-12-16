---

description: "Task list for Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer"
---

# Tasks: Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer

**Input**: Design documents from `/specs/010-transfers-and-importer/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/spec.md), [research.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`, `US4`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational (Models, Dependencies & Migration)

**Purpose**: Add `openpyxl`, extend `Transaction` with `EntryType.TRANSFER`, `destination_account`, `external_ref`, nullable `category`, and `TransactionSplit`, and apply additive migration `0006`.

- [X] T001 Run baseline `pytest` via `docker compose exec backend pytest` and add `openpyxl>=3.1,<4.0` to `backend/requirements.txt` (installing `openpyxl` in the running backend container if needed)
- [X] T002 Update `backend/expenses/models.py` with `EntryType.TRANSFER`, nullable `Transaction.category`, `Transaction.destination_account`, `Transaction.external_ref` (indexed + per-user unique constraint when non-null), and `TransactionSplit` model per `data-model.md`
- [X] T003 Create additive migration `backend/expenses/migrations/0006_transfers_splits_external_ref.py` and run `docker compose exec backend python manage.py migrate`
- [X] T004 [P] Add `previewWorkbookImport` and `commitWorkbookImport` API helpers in `frontend/src/api/expenses.js`

**Checkpoint**: Database schema and dependencies are ready for Transfers, Splits, and Workbook Import.

---

## Phase 2: User Story 1 - Inter-Account Transfers & Credit/Pay-Later Bill Repayments (Priority: P1) 🎯 MVP

**Goal**: Support `entry_type="transfer"` (`source_account` → `destination_account`), update `PaymentAccount` aggregations for incoming/outgoing transfers, exclude transfers from `Summary` and `Analytics` totals, and add a `"Transfer"` tab in `QuickEntryBar.jsx` + `"Transfer"` badge in `DailyGroupedList.jsx`.

**Independent Test**: `SBI -> Kotak` (`₹5,000.00`) and `SBI -> ICICI Credit Card` (`₹10,390.08`) update both accounts' balances/available credit accurately while `Summary` inflows/outflows and `Analytics` totals remain unchanged.

### Tests for User Story 1

- [X] T005 [P] [US1] Add `pytest` tests in `backend/expenses/tests/test_transfers_splits_import.py` verifying SBI↔Kotak transfers, SBI→ICICI Credit Card & SBI→Amazon Pay Later bill repayments, same-account rejection, and zero impact on `Summary` / `Analytics` spend totals

### Implementation for User Story 1

- [X] T006 [US1] Update `TransactionSerializer` in `backend/expenses/serializers.py` to validate and create `entry_type="transfer"` transactions with `source_account` / `destination_account` (rejecting same-account transfers)
- [X] T007 [US1] Update `_annotated_accounts_queryset`, `PaymentAccountSerializer`, and `analytics.py` (`build_analytics_payload`) in `backend/expenses/views.py`, `backend/expenses/serializers.py`, and `backend/expenses/analytics.py` to include `transfers_in`/`transfers_out` in balances/credit math and exclude `entry_type="transfer"` from Analytics
- [X] T008 [P] [US1] Add a `"Transfer"` tab (`Source Account` → `Destination Account`) to `QuickEntryBar.jsx` (`frontend/src/components/QuickEntryBar.jsx`) and `"Transfer"` badge + `source -> destination` display to `DailyGroupedList.jsx` (`frontend/src/components/DailyGroupedList.jsx`)

**Checkpoint**: Inter-account transfers and credit/pay-later bill repayments work end-to-end.

---

## Phase 3: User Story 2 - Split-Account Expense Payments (Priority: P1)

**Goal**: Support splitting an expense across two accounts (`TransactionSplit`), validating exact two-decimal sum equality, updating both account balances in `_annotated_accounts_queryset`, and adding a `"Split Payment"` toggle in `QuickEntryBar.jsx`.

**Independent Test**: A `₹1,150.00` expense split across `Amazon Gift Card` (`₹144.71`) and `Amazon Pay Wallet` (`₹1,005.29`) deducts exact amounts from both accounts, counts `₹1,150.00` once in outflows, and rejects mismatched split sums.

### Tests for User Story 2

- [X] T009 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_transfers_splits_import.py` verifying `₹1,150.00` split (`₹144.71` Gift Card + `₹1,005.29` Wallet), exact account deductions, single-count outflow, and rejection of mismatched split sums or duplicate split accounts

### Implementation for User Story 2

- [X] T010 [US2] Add `TransactionSplitSerializer` and `splits` handling in `TransactionSerializer` (`backend/expenses/serializers.py`) and add `agg_splits_out` / `agg_splits_in` subqueries in `_annotated_accounts_queryset` (`backend/expenses/views.py`) and `PaymentAccountSerializer`
- [X] T011 [P] [US2] Add `"Split Payment"` 2-account toggle (Primary Account + Amount, Secondary Account + auto-computed remainder) to `QuickEntryBar.jsx` (`frontend/src/components/QuickEntryBar.jsx`) and split indicator in `DailyGroupedList.jsx` (`frontend/src/components/DailyGroupedList.jsx`)

**Checkpoint**: Split-account expenses reconcile both accounts accurately from one entry.

---

## Phase 4: User Story 3 - Multi-Sheet Excel Workbook Importer & Deduplicator (Priority: P2)

**Goal**: Build `backend/expenses/importer.py` and `POST /api/import/workbook/preview/` + `POST /api/import/workbook/commit/` endpoints parsing `All_Transactions`, `amazon`, and `icici credit card` sheets (and `.csv`), auto-classifying transfers, ignoring `₹0.00` rows, flagging cross-sheet duplicates and existing `external_ref` rows, extracting EMI plans, and building `ImportStatementModal.jsx`.

**Independent Test**: Uploading a multi-sheet `.xlsx` workbook previews classified transfers, skips `₹0.00` rows, flags duplicate `₹563.00` Pay-on-Delivery entries, imports active EMI plans, and skips already-imported `external_ref` rows on re-upload.

### Tests for User Story 3

- [X] T012 [P] [US3] Add `pytest` tests in `backend/expenses/tests/test_transfers_splits_import.py` constructing an in-memory multi-sheet `.xlsx` workbook (`All_Transactions`, `amazon`, `icici credit card`) verifying transfer classification (`kotak`, `amazonpayc`, `amazonpayl`, `amazonpayb`), `₹0.00` filtering, `₹563` cross-sheet duplicate flagging, EMI extraction, and `external_ref` re-import deduplication

### Implementation for User Story 3

- [X] T013 [US3] Implement multi-sheet `.xlsx` / `.csv` parser, transfer pattern classifier, `₹0.00` filter, cross-sheet duplicate detector, EMI extractor, and `external_ref` deduplicator in `backend/expenses/importer.py`
- [X] T014 [US3] Implement `WorkbookPreviewView` (`POST /api/import/workbook/preview/`) and `WorkbookCommitView` (`POST /api/import/workbook/commit/`) in `backend/expenses/views.py` and register routes in `backend/expenses/urls.py`
- [X] T015 [P] [US3] Build `ImportStatementModal.jsx` in `frontend/src/components/ImportStatementModal.jsx` with file upload, summary counts, row-by-row preview table with Transfer/Duplicate/Already-Imported badges & skip toggles, and Commit button
- [X] T016 [US3] Wire `"Import Statement"` button and `ImportStatementModal` into `DashboardPage.jsx` (`frontend/src/pages/DashboardPage.jsx`) refreshing `transactions`, `accounts`, `emis`, and `summary` on commit

**Checkpoint**: Multi-sheet workbook import, deduplication, and EMI extraction work end-to-end.

---

## Phase 5: User Story 4 & Final Verification

**Purpose**: Confirm backward compatibility with existing records, run full `pytest`, and verify `npm run build`.

- [X] T017 Run full backend `pytest` suite via `docker compose exec backend pytest` and verify all tests pass with zero failures
- [X] T018 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
