# API Contracts: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Feature**: `013-in-hand-cash-account`  
**Date**: 2026-12-18

- **`GET /api/accounts/`**: Returns 8 default accounts (including `"In-Hand Cash"` with `account_category: "cash"`, `is_credit: false`) and includes `"In-Hand Cash"` in `summary.total_liquid_cash`.
- **`GET /api/payment-ways/`**: Includes `"In-Hand Cash"` in `selectable_options` and `filter_options`.
- **`POST /api/import/workbook/preview/`**: Classifies `"ATM WDL"` / `"ATM CASH"` debit rows in `All_Transactions` / CSV as `entry_type: "transfer"`, `source_account: "SBI Bank Account"`, `destination_account: "In-Hand Cash"`.
