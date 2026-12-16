# Implementation Plan: Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer

**Branch**: `010-transfers-and-importer` | **Date**: 2026-12-16 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/010-transfers-and-importer/spec.md)

## Summary

Add `EntryType.TRANSFER`, `Transaction.destination_account`, `Transaction.external_ref` (per-user unique when non-null), nullable `Transaction.category`, and `TransactionSplit` via additive migration `0006_transfers_splits_external_ref.py`; update `PaymentAccount` correlated `Subquery` aggregations to include incoming/outgoing transfers and split allocations while excluding `transfer` from `Summary`/`Analytics` expense and income totals; implement `openpyxl`-based multi-sheet `.xlsx`/`.csv` preview and idempotent commit endpoints (`POST /api/import/workbook/preview/` and `POST /api/import/workbook/commit/`); and build the React `Transfer` tab in `QuickEntryBar.jsx`, `Split Payment` toggle, and `ImportStatementModal.jsx`.

## Technical Context

**Language/Version**: Python 3.12 (`openpyxl`, Django 5.1, DRF), JavaScript ES2022+ (`.js`/`.jsx` React + Tailwind CSS)

**Storage**: PostgreSQL 16 (additive migration `0006_transfers_splits_external_ref.py` preserving 100% of existing 183+ rows)

**Testing**: `pytest` (`docker compose exec backend pytest`), `npm run build`

## Constitution Check

- **I. Exact Financial Precision & INR Formatting**: PASS — All transfer, split, and imported amounts use `Decimal(12, 2)`.
- **II. Multi-Year Data Durability & Persistence**: PASS — Additive migration only; zero existing rows altered or deleted.
- **III. Query Performance & Composite Indexing**: PASS — `external_ref` indexed for fast duplicate detection; correlated `Subquery` aggregations avoid join multiplication.
- **IV. Strict Validation & User Isolation**: PASS — Same-account transfers rejected; split sum equality validated; all queries and `external_ref` uniqueness scoped to `request.user`.
- **V. Automated Endpoint Testing**: PASS — Comprehensive `pytest` suite in `test_transfers_splits_import.py`.

## Project Structure

```text
backend/
├── requirements.txt                                     # Add openpyxl>=3.1,<4.0
└── expenses/
    ├── models.py                                        # EntryType.TRANSFER, destination_account, external_ref, TransactionSplit
    ├── migrations/0006_transfers_splits_external_ref.py # Additive schema migration
    ├── importer.py                                      # Multi-sheet .xlsx/.csv parser, classifier, deduplicator, EMI extractor
    ├── serializers.py                                   # Transfer & Split validation, TransactionSplitSerializer
    ├── views.py                                         # Updated _annotated_accounts_queryset, summary/analytics transfer exclusion, WorkbookPreviewView, WorkbookCommitView
    ├── analytics.py                                     # Exclude entry_type="transfer" from expense/income analytics
    ├── urls.py                                          # /api/import/workbook/preview/ & /api/import/workbook/commit/
    └── tests/test_transfers_splits_import.py            # Automated tests for transfers, splits, multi-sheet import, deduplication

frontend/
└── src/
    ├── api/expenses.js                                  # previewWorkbookImport, commitWorkbookImport
    ├── pages/DashboardPage.jsx                          # "Import Statement" button + ImportStatementModal
    └── components/
        ├── QuickEntryBar.jsx                            # "Transfer" tab + "Split Payment" 2-account toggle
        ├── DailyGroupedList.jsx                         # Transfer & Split badges
        └── ImportStatementModal.jsx                     # Upload .xlsx/.csv, preview table with Transfer/Duplicate badges, commit
```
