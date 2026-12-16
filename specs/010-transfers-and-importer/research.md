# Research: Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer

**Feature**: `010-transfers-and-importer`  
**Date**: 2026-12-16

## Decisions & Rationale

### 1. Representing Transfers on `Transaction` (`entry_type="transfer"`)
- **Decision**: Add `EntryType.TRANSFER = "transfer"`, nullable `Transaction.destination_account` FK, nullable `Transaction.category` FK (for transfers), and `Transaction.external_ref` (indexed, unique per user when non-null).
- **Rationale**: Storing transfers as `Transaction` rows with `entry_type="transfer"` keeps a unified chronological ledger, supports `external_ref` deduplication on imported transfers, and cleanly excludes transfers from `Expense`/`Income` summaries and Analytics charts.

### 2. `TransactionSplit` Model for Multi-Account Expenses
- **Decision**: Add `TransactionSplit(transaction FK, account FK, amount Decimal(12, 2))`. When a transaction has splits, `Transaction.account` is `None` and each `TransactionSplit` row attributes its exact `amount` to its `account` in `_annotated_accounts_queryset`.
- **Rationale**: Prevents double-counting `Transaction.amount` on `Transaction.account` while allowing arbitrary 2+ account splits (e.g., `Amazon Gift Card ₹144.71 + Amazon Pay Wallet ₹1,005.29 = ₹1,150.00`) to reconcile both accounts accurately.

### 3. `openpyxl` Multi-Sheet Workbook Parsing & Deduplication
- **Decision**: Use `openpyxl` (lightweight, pure Python, no heavy `pandas` wheel bloat) in `backend/expenses/importer.py` to parse `.xlsx` sheets (`All_Transactions`, `amazon`, `icici credit card`) and `.csv` statements into a structured preview payload before committing.
- **Rationale**: `openpyxl` installs fast in `python:3.12-slim`, handles multi-sheet Excel workbooks natively, and lets us implement deterministic transfer pattern matching (`kotak`, `amazonpayc`, `amazonpayl`, `amazonpayb`), `₹0.00` filtering, cross-sheet Pay-on-Delivery duplicate detection, EMI separation, and `external_ref` idempotency cleanly.
