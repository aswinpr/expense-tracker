# API Contracts: Transfers, Splits & Workbook Importer

**Feature**: `010-transfers-and-importer`  
**Date**: 2026-12-16

## 1. `POST /api/transactions/` (Transfers & Split Payments)

- **Transfer**:
```json
{
  "entry_type": "transfer",
  "amount": "10390.08",
  "transaction_date": "2026-12-14",
  "source_account": 1,
  "destination_account": 5,
  "notes": "ICICI Credit Card BBPS Bill"
}
```
- **Split Payment**:
```json
{
  "entry_type": "expense",
  "amount": "1150.00",
  "transaction_date": "2026-12-14",
  "category": 5,
  "notes": "Amazon order",
  "splits": [
    { "account": 4, "amount": "144.71" },
    { "account": 3, "amount": "1005.29" }
  ]
}
```

## 2. `POST /api/import/workbook/preview/`

**Request**: `multipart/form-data` with `file` (`.xlsx` or `.csv`).  
**Response `200 OK`**:
```json
{
  "sheets_detected": ["All_Transactions", "amazon", "icici credit card"],
  "summary": {
    "total_rows": 42,
    "new_rows": 35,
    "transfer_rows": 6,
    "duplicate_rows": 2,
    "ignored_zero_rows": 3,
    "emi_plans_detected": 1
  },
  "rows": [ ... ],
  "emi_plans": [ ... ]
}
```

## 3. `POST /api/import/workbook/commit/`

**Request**: JSON `{ "rows": [...], "emi_plans": [...] }` (only rows with `skip: false` are persisted).  
**Response `201 Created`**: `{ "imported_transactions": 35, "skipped_duplicates": 7, "imported_emis": 1 }`.
