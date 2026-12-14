---

description: "Task list for Quick-Entry UI & Simultaneous Multi-Filter Bar"
---

# Tasks: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Input**: Design documents from `/specs/008-quick-entry-multi-filter/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/spec.md), [research.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/008-quick-entry-multi-filter/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Baseline Verification)

**Purpose**: Verify the existing backend test suite passes before extending `TransactionFilter` and UI components.

- [X] T001 Run baseline backend test suite via `docker compose exec backend pytest` to confirm all 36 existing tests pass

---

## Phase 2: Foundational (Backend Multi-Filter & Filtered Totals)

**Purpose**: Extend `TransactionFilter` and `TransactionViewSet.list` in `backend/` to support comma-separated multi-select filters, `entry_type`, `min_amount`/`max_amount`, multi-field `search`, and `filtered_totals` in paginated responses.

**⚠️ CRITICAL**: Must complete before User Story 2 & 3 frontend filter integration.

- [X] T002 Extend `TransactionFilter` and `TransactionFilterForm` in `backend/expenses/filters.py` to support `accounts`, `payment_ways`, `categories`, `entry_type` (`expense`/`income`/`emi`), `min_amount`, `max_amount` (with `min_amount <= max_amount` validation), and multi-field `search` (`notes`, `category__name`, `payment_way`) per `data-model.md`
- [X] T003 Override `TransactionViewSet.list` in `backend/expenses/views.py` to compute and include `filtered_totals` (`count`, `total_inflows`, `total_outflows`, `net_balance`) alongside paginated results per `contracts/api-contracts.md`
- [X] T004 [P] Add `pytest` tests in `backend/expenses/tests/test_filters_and_precision.py` verifying comma-separated `accounts`/`payment_ways`/`categories`, `entry_type=emi`, `min_amount`/`max_amount`, invalid range rejection, multi-field `search`, and `filtered_totals` `Decimal(12, 2)` precision

**Checkpoint**: Backend multi-filter API and `filtered_totals` are implemented and verified.

---

## Phase 3: User Story 1 - Rapid Quick-Add Transaction Bar & Batch Entry (Priority: P1) 🎯 MVP

**Goal**: Build `QuickEntryBar.jsx` (sticky Quick-Add bar on desktop + floating `+ Add Entry` button and slide-over drawer on mobile) with `Expense/Income` toggle, `Amount (₹)` + `+50/+100/+500` chips, `Today/Yesterday` pills, searchable `For What` category selector with inline `+ New Category`, grouped Payment Account selector showing live balances/limits, `Save & Add Another`, and `N`/`Enter` keyboard shortcuts.

**Independent Test**: Pressing `N` focuses Amount; `+100`/`+50` increments Amount; `Today`/`Yesterday` updates Date; `Save & Add Another` persists the entry, refreshes account balances, and clears Amount/Note for the next entry; mobile viewport shows floating `+ Add Entry` slide-over drawer.

### Implementation for User Story 1

- [X] T005 [P] [US1] Build `QuickEntryBar.jsx` in `frontend/src/components/QuickEntryBar.jsx` with sticky desktop bar, mobile floating `+ Add Entry` slide-over drawer, `Expense/Income` toggle, `+50/+100/+500` chips, `Today/Yesterday` pills, searchable category selector + inline `+ New Category`, grouped account selector with live balance/limit hints, `Save & Add Another`, and `N`/`Enter` keyboard shortcuts
- [X] T006 [US1] Integrate `QuickEntryBar` into `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx`, refreshing `transactions`, `summary`, `accounts`, and `categories` on save

**Checkpoint**: User Story 1 is functional and independently testable.

---

## Phase 4: User Story 2 - Simultaneous Multi-Filter Bar, Active Chips & Live Totals (Priority: P1)

**Goal**: Build reusable `MultiSelectDropdown.jsx`, `ActiveFilterChips.jsx`, and `MultiFilterBar.jsx` supporting simultaneous multi-select accounts/payment ways, searchable multi-select categories, `Entry Type` (`All/Expense/Income/EMI`), Date Presets + custom `From/To Date`, `Min/Max ₹`, debounced search, removable filter chips, `Clear All Filters`, and live `Filtered Count / Outflows / Inflows / Net` totals.

**Independent Test**: Selecting 2 accounts + 2 categories + `Min ₹500` + `This Month` + search keyword simultaneously updates the ledger, removable pill chips, and live `filtered_totals`; `Clear All Filters` resets all filters.

### Implementation for User Story 2

- [X] T007 [P] [US2] Build reusable `MultiSelectDropdown.jsx` in `frontend/src/components/MultiSelectDropdown.jsx` with checkbox multi-selection, optional search input, and selected-count badge
- [X] T008 [P] [US2] Build reusable `ActiveFilterChips.jsx` in `frontend/src/components/ActiveFilterChips.jsx` rendering removable pill chips for each active filter and a `Clear All Filters` button
- [X] T009 [US2] Build `MultiFilterBar.jsx` in `frontend/src/components/MultiFilterBar.jsx` combining `MultiSelectDropdown` (accounts/ways & categories), `Entry Type` toggle (`All/Expense/Income/EMI`), Date Presets (`Today`, `Yesterday`, `Last 7 Days`, `This Month`, `Last Month`, `This Year`) + custom `From/To Date`, `Min/Max ₹` inputs, `300ms` debounced search, `ActiveFilterChips`, and live filtered totals strip
- [X] T010 [US2] Wire `MultiFilterBar` and `filteredTotals` from `fetchTransactions` into `DashboardPage.jsx` in `frontend/src/pages/DashboardPage.jsx`

**Checkpoint**: Simultaneous multi-filtering, active chips, and live filtered totals work end-to-end.

---

## Phase 5: User Story 3 - URL Query Synchronization & Mobile Filter Drawer (Priority: P2)

**Goal**: Persist active multi-filter selections in `URLSearchParams` across refreshes and tab switches, and collapse `MultiFilterBar` into a mobile filter drawer with an active-filter count badge.

**Independent Test**: Applying filters updates the browser URL query string; refreshing the page restores all active filters and results; resizing below `640px` collapses filters into a toggleable `Filters (N)` drawer with zero horizontal overflow.

### Implementation for User Story 3

- [X] T011 [US3] Implement `URLSearchParams` filter serialization/deserialization in `DashboardPage.jsx` (`frontend/src/pages/DashboardPage.jsx`) so active filters persist across page reloads and tab switches
- [X] T012 [US3] Add responsive collapsible mobile `Filters` drawer with active-filter count badge to `MultiFilterBar.jsx` (`frontend/src/components/MultiFilterBar.jsx`)

**Checkpoint**: Filter state persists across reloads and mobile layout is clean and responsive.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final full-suite verification and frontend build check.

- [X] T013 Run full backend `pytest` suite via `docker compose exec backend pytest` and verify all tests pass with zero failures
- [X] T014 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
- [X] T015 Validate `specs/008-quick-entry-multi-filter/quickstart.md` scenarios

---

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational backend `T002`–`T004`)** → **Phase 3 (US1 `T005`–`T006`)**, **Phase 4 (US2 `T007`–`T010`)**, **Phase 5 (US3 `T011`–`T012`)** → **Phase 6 (Polish `T013`–`T015`)**.
- **Parallel Opportunities**: `T005` (`QuickEntryBar.jsx`), `T007` (`MultiSelectDropdown.jsx`), and `T008` (`ActiveFilterChips.jsx`) can be built in parallel with `T002`–`T004`.
