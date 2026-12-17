# Implementation Plan: Bulk Selection & Merchant Auto-Tagging Rules

**Branch**: `011-bulk-tagging-rules` | **Date**: 2026-12-16 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/011-bulk-tagging-rules/spec.md)

## Summary

Add `Transaction.merchant_tag` and `MerchantTagRule` via additive migration `0007_merchant_tags_and_rules.py`; implement `find_matching_merchant_rule` auto-tagging helper invoked on `TransactionSerializer.create` and `importer.py` statement preview/commit; add `POST /api/transactions/bulk-update/`, `POST /api/transactions/bulk-delete/`, and `/api/merchant-rules/` CRUD endpoints; and build the React `BulkActionBar`, `BulkTagModal` (with `"Save as auto-tag rule"`), `MerchantRulesDrawer`, and row/select-all checkboxes in `DailyGroupedList.jsx`.

## Technical Context

**Language/Version**: Python 3.12 (Django 5.1, DRF), JavaScript ES2022+ (`.js`/`.jsx` React + Tailwind CSS)

**Storage**: PostgreSQL 16 (additive migration `0007_merchant_tags_and_rules.py`)

**Testing**: `pytest` (`docker compose exec backend pytest`), `npm run build`

## Constitution Check

- **I. Exact Financial Precision**: PASS — Bulk updates never alter `amount` or `transaction_date`.
- **II. Multi-Year Data Durability**: PASS — Additive migration only.
- **III. Query Performance**: PASS — `merchant_tag` is indexed and searchable via `TransactionFilter`.
- **IV. Strict Validation & User Isolation**: PASS — All bulk operations and `MerchantTagRule` endpoints enforce JWT auth and `request.user` ownership.
- **V. Automated Endpoint Testing**: PASS — Dedicated `test_bulk_and_rules.py` covering bulk update/delete, filtered bulk selection, rule creation, Quick-Entry & workbook auto-tagging, and isolation.

## Project Structure

```text
backend/expenses/
├── models.py                                   # Transaction.merchant_tag, MerchantTagRule, find_matching_merchant_rule
├── migrations/0007_merchant_tags_and_rules.py  # Additive migration
├── filters.py                                  # Search includes merchant_tag
├── importer.py                                 # Auto-tag rules applied during preview & commit
├── serializers.py                              # MerchantTagRuleSerializer, BulkUpdateSerializer, TransactionSerializer.merchant_tag
├── views.py                                    # bulk_update, bulk_delete, MerchantTagRuleViewSet
├── urls.py                                     # /api/merchant-rules/
└── tests/test_bulk_and_rules.py                # Automated tests

frontend/src/
├── api/expenses.js                             # bulkUpdateTransactions, bulkDeleteTransactions, merchant-rules CRUD
├── pages/DashboardPage.jsx                     # Selection state, BulkActionBar, BulkTagModal, MerchantRulesDrawer
└── components/
    ├── DailyGroupedList.jsx                    # Checkboxes, Select All on Page, Select All Matching banner, merchant_tag pill
    ├── BulkActionBar.jsx                       # Sticky floating bulk action bar
    ├── BulkTagModal.jsx                        # Bulk Category/Merchant/Account/Note + Save as auto-tag rule
    └── MerchantRulesDrawer.jsx                 # Manage Auto-Tag Rules drawer
```
