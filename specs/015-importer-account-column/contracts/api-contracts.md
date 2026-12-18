# API Contracts: Importer Account / Payment Way Column Support

**Feature**: `015-importer-account-column`
**Date**: 2026-12-19

## Existing Endpoints (Unchanged Signatures, Enhanced Parsing)

- **`POST /api/import/workbook/preview/`**:
  - Accepts `.xlsx` or `.csv` multipart upload.
  - When `All_Transactions`, single-sheet Excel fallback, or `.csv` includes an optional `Account` / `Payment Way` / `Payment Mode` / `Payment Account` column, preview rows reflect the resolved `source_account` and `payment_way` (e.g., `"In-Hand Cash"`).
- **`POST /api/import/workbook/commit/`**:
  - Commits the previewed rows, linking each `Transaction.account` to the resolved `PaymentAccount` (or `UserPaymentWay` if custom payment way only).
