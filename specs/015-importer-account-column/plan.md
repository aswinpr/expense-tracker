# Implementation Plan: Importer Account / Payment Way Column Support

**Branch**: `015-importer-account-column` | **Date**: 2026-12-19 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/015-importer-account-column/spec.md)

**Input**: Feature specification from `/specs/015-importer-account-column/spec.md`

## Summary

Add `resolve_account_from_column(raw_value, user_accounts, user_payment_ways=None)` in `backend/expenses/importer.py` to normalize built-in account aliases (`"cash"` / `"in-hand cash"` → `"In-Hand Cash"`, `"kotak"` → `"Kotak Bank Account"`, etc.) and match user-created custom `PaymentAccount` and `UserPaymentWay` records case-insensitively. Update `_parse_all_transactions` and `parse_statement_workbook` to read optional `Account` / `Payment Way` / `Payment Mode` / `Payment Account` columns while preserving `"SBI Bank Account"` fallback for blank/absent cells, `MerchantTagRule` enrichment, and `"atm wdl"` / `"atm cash"` transfer detection.

## Technical Context

**Language/Version**: Python 3.12 (Django 5.1 / DRF)
**Primary Dependencies**: `openpyxl`, Python `csv`, Django ORM
**Storage**: PostgreSQL (no schema changes required)
**Testing**: `pytest` + `pytest-django`
**Target Platform**: Docker Compose (`backend` service)
**Project Type**: Backend parser enhancement (`backend/expenses/importer.py`)
**Performance Goals**: O(1) dictionary lookup per row after pre-loading user's `PaymentAccount` and `UserPaymentWay` names once per import preview
**Constraints**: Preserve existing behavior for blank/missing columns, `MerchantTagRule`, and ATM transfer detection
**Scale/Scope**: Single-file backend parser + comprehensive pytest coverage

## Constitution Check

- **I. Exact Financial Precision & INR Formatting**: PASS — No change to `Decimal(12, 2)` amount parsing.
- **II. Multi-Year Data Durability & Persistence**: PASS — No database migrations or alterations to existing records.
- **III. Query Performance & Composite Indexing**: PASS — Pre-loads user accounts once per preview call.
- **IV. Strict Validation & User Isolation**: PASS — Custom account lookup is strictly scoped to `user=request.user`.
- **V. Automated Endpoint Testing**: PASS — Automated pytest tests will verify all aliases, custom accounts, fallback priority, ATM transfers, and commit balance updates.

## Project Structure

### Documentation (this feature)

```text
specs/015-importer-account-column/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── api-contracts.md
```

### Source Code (repository root)

```text
backend/
└── expenses/
    ├── importer.py                           # Add IMPORT_ACCOUNT_ALIASES, resolve_account_from_column(), update _parse_all_transactions & parse_statement_workbook
    └── tests/
        └── test_importer_account_column.py   # Pytest tests for Account/Payment Way column resolution, fallback, rules, and commit
```

**Structure Decision**: Pure backend change in `backend/expenses/importer.py` and dedicated unit/API tests in `backend/expenses/tests/test_importer_account_column.py`. No frontend changes needed because `ImportStatementModal.jsx` already displays `source_account` / `payment_way` from the preview response.

## Complexity Tracking

No constitution violations.
