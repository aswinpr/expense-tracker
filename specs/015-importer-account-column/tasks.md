# Tasks: Importer Account / Payment Way Column Support

**Input**: Design documents from `specs/015-importer-account-column/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/api-contracts.md`, `quickstart.md`

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story mapping (`[US1]`, `[US2]`)
- Exact file paths included in every task description.

---

## Phase 1: Foundational Alias Mapping

**Purpose**: Define canonical alias mapping and `resolve_account_from_column()` helper.

- [X] T001 Add `IMPORT_ACCOUNT_ALIASES` (per `data-model.md`) and `resolve_account_from_column(raw_value, user_accounts, user_payment_ways=None)` helper in `backend/expenses/importer.py`

**Checkpoint**: Account alias & custom account resolution helper ready.

---

## Phase 2: User Story 1 - Direct Account / Payment Way Mapping in Excel & CSV Imports (Priority: P1) 🎯 MVP

**Goal**: Parse optional `Account` / `Payment Way` / `Payment Mode` / `Payment Account` columns in `_parse_all_transactions` and route rows to `"In-Hand Cash"`, `"Kotak Bank Account"`, other core accounts, and custom user accounts.

**Independent Test**: Preview and commit a CSV/Excel file with `Payment Way="Cash"`, `"In-Hand Cash"`, `"Kotak"`, `"ICICI"`, and a custom account, verifying each row resolves to the exact target account and updates balances.

### Tests for User Story 1

- [X] T002 [P] [US1] Add pytest tests verifying CSV/Excel rows with `Payment Way="Cash"` -> `In-Hand Cash`, `"Kotak"` -> `Kotak Bank Account`, core aliases, custom `PaymentAccount` matching, and commit balance updates in `backend/expenses/tests/test_importer_account_column.py`

### Implementation for User Story 1

- [X] T003 [US1] Update `_parse_all_transactions` and `parse_statement_workbook` to detect `account` / `payment_way` / `payment_mode` / `payment_account` columns and assign resolved `source_account` / `payment_way` in `backend/expenses/importer.py`

**Checkpoint**: User Story 1 is independently functional and testable.

---

## Phase 3: User Story 2 - Backward Compatibility & Priority Rules (Priority: P2)

**Goal**: Preserve `"SBI Bank Account"` fallback when the column is absent or blank, preserve `MerchantTagRule.default_account` fallback for blank cells without overwriting explicit `Account` cells, and preserve `"atm wdl"` / `"atm cash"` transfer routing.

**Independent Test**: Preview and commit statements with missing/blank `Account` columns, `MerchantTagRule` overrides, and `"ATM WDL"` rows, confirming exact backward compatibility.

### Tests for User Story 2

- [X] T004 [P] [US2] Add pytest tests covering blank/missing `Account` column defaulting to `SBI Bank Account`, `MerchantTagRule` priority (applying to blank cells, not overwriting explicit `Account`), and `"ATM WDL"` routing as `SBI Bank Account -> In-Hand Cash` transfer in `backend/expenses/tests/test_importer_account_column.py`

### Implementation for User Story 2

- [X] T005 [US2] Ensure `parse_statement_workbook` respects `explicit_account` flag when applying `MerchantTagRule.default_account` and keeps `_classify_sbi_transfer` precedence intact in `backend/expenses/importer.py`

**Checkpoint**: User Stories 1 and 2 work independently.

---

## Phase 4: Polish & Verification

**Purpose**: Run full backend test suite to verify zero regressions.

- [X] T006 Run `docker compose exec backend pytest` and confirm all tests pass

---

## Dependencies & Execution Order

- `T001` → `T003` → `T005` (sequential edits in `backend/expenses/importer.py`)
- `T002` & `T004` can be written in `backend/expenses/tests/test_importer_account_column.py` alongside or right after `T003`/`T005`
- `T006` runs after all code and tests are in place.
