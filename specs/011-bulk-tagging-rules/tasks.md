---

description: "Task list for Bulk Selection & Merchant Auto-Tagging Rules"
---

# Tasks: Bulk Selection & Merchant Auto-Tagging Rules

**Input**: Design documents from `/specs/011-bulk-tagging-rules/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/spec.md), [research.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests are included per user request and Project Constitution Principle V (NON-NEGOTIABLE).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup & Foundational (Models, Migration & API Helpers)

- [X] T001 Add `Transaction.merchant_tag`, `MerchantTagRule` model, and `find_matching_merchant_rule` helper in `backend/expenses/models.py` per `data-model.md`
- [X] T002 Create additive migration `backend/expenses/migrations/0007_merchant_tags_and_rules.py` and run `docker compose exec backend python manage.py migrate`
- [X] T003 [P] Add `merchant_tag` to `TransactionFilter.filter_search` in `backend/expenses/filters.py`
- [X] T004 [P] Add `bulkUpdateTransactions`, `bulkDeleteTransactions`, `fetchMerchantRules`, `createMerchantRule`, `updateMerchantRule`, and `deleteMerchantRule` in `frontend/src/api/expenses.js`

---

## Phase 2: User Story 1 - Multi-Row Selection & Floating Bulk Action Bar (Priority: P1) 🎯 MVP

**Goal**: Support bulk updating (`category_id`, `merchant_tag`, `account_id`, `note_mode`/`note_text`) and bulk deleting by explicit `transaction_ids` or `apply_to_filtered`, plus React selection checkboxes, `Select All Matching Current Filter` banner, `BulkActionBar`, and `BulkTagModal`.

### Tests for User Story 1

- [X] T005 [P] [US1] Add `pytest` tests in `backend/expenses/tests/test_bulk_and_rules.py` verifying bulk tagging `"COCO MAR"` → `Fuel` + `"COCO Maradu"`, filter-wide bulk updates (`apply_to_filtered=true`), append/replace notes, bulk delete, and amount/date preservation

### Implementation for User Story 1

- [X] T006 [US1] Add `BulkUpdateSerializer`, `BulkDeleteSerializer`, and `merchant_tag` on `TransactionSerializer` in `backend/expenses/serializers.py`
- [X] T007 [US1] Implement `TransactionViewSet.bulk_update` (`POST /api/transactions/bulk-update/`) and `TransactionViewSet.bulk_delete` (`POST /api/transactions/bulk-delete/`) in `backend/expenses/views.py`
- [X] T008 [P] [US1] Update `DailyGroupedList.jsx` (`frontend/src/components/DailyGroupedList.jsx`) with row checkboxes, `Select All on Page` header checkbox, `Select All Matching Current Filter (N entries)` banner, and `merchant_tag` pill badge
- [X] T009 [P] [US1] Build `BulkActionBar.jsx` (`frontend/src/components/BulkActionBar.jsx`) and `BulkTagModal.jsx` (`frontend/src/components/BulkTagModal.jsx`)

---

## Phase 3: User Story 2 - Reusable Merchant Auto-Tag Rules (Priority: P1)

**Goal**: Support `/api/merchant-rules/` CRUD, `"Save as auto-tag rule"` in `BulkTagModal`, automatic rule matching on `TransactionSerializer.create` and `importer.py` preview/commit, and `MerchantRulesDrawer.jsx`.

### Tests for User Story 2

- [X] T010 [P] [US2] Add `pytest` tests in `backend/expenses/tests/test_bulk_and_rules.py` verifying `save_rule_keyword` creation, `/api/merchant-rules/` CRUD + per-user isolation, and automatic rule application on Quick-Entry and workbook statement import

### Implementation for User Story 2

- [X] T011 [US2] Implement `MerchantTagRuleSerializer` in `backend/expenses/serializers.py`, `MerchantTagRuleViewSet` in `backend/expenses/views.py`, and register `/api/merchant-rules/` in `backend/expenses/urls.py`
- [X] T012 [US2] Hook `find_matching_merchant_rule` into `TransactionSerializer.create` (`backend/expenses/serializers.py`) and `parse_statement_workbook` / `commit_workbook_import` (`backend/expenses/importer.py`)
- [X] T013 [P] [US2] Build `MerchantRulesDrawer.jsx` (`frontend/src/components/MerchantRulesDrawer.jsx`) and wire `"Auto-Tag Rules"`, selection state, `BulkActionBar`, `BulkTagModal`, and `MerchantRulesDrawer` into `DashboardPage.jsx` (`frontend/src/pages/DashboardPage.jsx`)

---

## Phase 4: User Story 3 & Final Verification

- [X] T014 Run full backend `pytest` suite via `docker compose exec backend pytest` and verify all tests pass
- [X] T015 [P] Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
