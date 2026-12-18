# Feature Specification: Importer Account / Payment Way Column Support

**Feature Branch**: `015-importer-account-column`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Update the Excel/CSV statement importer (_parse_all_transactions in importer.py) to support an optional Account / Payment Way column so rows for \"In-Hand Cash\" (and other accounts) can be imported directly without defaulting everything to SBI Bank Account."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Direct Account / Payment Way Mapping in Excel & CSV Imports (Priority: P1)

As a user importing a spreadsheet or CSV containing transactions across multiple accounts (such as `"In-Hand Cash"`, `"Kotak Bank Account"`, `"SBI Bank Account"`, `"Amazon Pay Wallet"`, `"ICICI Credit Card"`, etc.), I want the statement importer to read an optional `Account` / `Payment Way` / `Payment Mode` / `Payment Account` column and route each row to the matching account automatically.

**Why this priority**: Users frequently maintain a unified spreadsheet with a column indicating which account or wallet paid for each transaction. Without reading that column, every non-transfer row defaults to `SBI Bank Account`, forcing tedious manual re-assignment after import.

**Independent Test**: Can be tested independently by uploading a CSV or single-sheet Excel file with an `Account` (or `Payment Way`) column containing `"Cash"`, `"In-Hand Cash"`, `"Kotak"`, `"SBI Bank"`, `"Amazon Wallet"`, `"Gift Card"`, `"Amazon Pay Later"`, `"ICICI"`, and `"Flipkart Pay Later"`, and verifying the preview and committed transactions link to the exact corresponding accounts.

**Acceptance Scenarios**:

1. **Given** an Excel (`All_Transactions` or single-sheet) or CSV file has a column named `Account`, `Payment Way`, `Payment Mode`, or `Payment Account` (case-insensitive), **When** the file is parsed for preview, **Then** each row with a recognized alias (e.g., `"cash"` / `"in-hand cash"` / `"in hand cash"` → `"In-Hand Cash"`, `"kotak"` / `"kotak bank"` → `"Kotak Bank Account"`, `"icici"` → `"ICICI Credit Card"`) maps to the corresponding core account.
2. **Given** a row specifies a user-created custom account or custom payment way by exact case-insensitive name, **When** the file is parsed and committed, **Then** the row preserves and links to that custom account/payment way.
3. **Given** an `"In-Hand Cash"` expense row is imported via the `Account` column and committed, **When** account balances refresh, **Then** `"In-Hand Cash"` deducts by the exact imported amount without affecting `"SBI Bank Account"`.

---

### User Story 2 - Backward Compatibility & Priority Rules (Priority: P2)

As an existing user importing standard SBI bank statements (without an `Account` column) or workbooks with ATM withdrawals and Merchant Auto-Tag rules, I want blank/missing `Account` cells, ATM withdrawal transfer detection, and Merchant Auto-Tag rules to continue working seamlessly without breaking historical behavior.

**Why this priority**: Existing bank statement exports do not include an `Account` column, and ATM withdrawals (`"atm wdl"` / `"atm cash"`) must continue to be classified as `SBI Bank Account -> In-Hand Cash` transfers regardless of column presence.

**Independent Test**: Can be tested independently by importing a file with (a) no `Account` column, (b) blank `Account` cells where a Merchant Auto-Tag rule matches vs. doesn't match, and (c) an `"ATM WDL"` debit row, verifying fallback to `SBI Bank Account` (unless overridden by a matching Merchant Auto-Tag rule) and ATM transfer classification.

**Acceptance Scenarios**:

1. **Given** an Excel or CSV file has no `Account` / `Payment Way` column, or the cell is blank for a row, **When** the row is parsed, **Then** it falls back to `"SBI Bank Account"` unless a matching Merchant Auto-Tag Rule specifies a `default_account`.
2. **Given** a row has an explicit `Account` / `Payment Way` value (e.g., `"In-Hand Cash"`), **When** a Merchant Auto-Tag Rule also matches the description, **Then** the explicit `Account` value is respected (not overwritten by the rule's `default_account`), while the rule still applies `merchant_tag` and `category_name` as appropriate.
3. **Given** a debit row has `"ATM WDL"` or `"ATM CASH"` in its description, **When** the file is parsed, **Then** it continues to be classified as a `Transfer` from `"SBI Bank Account"` to `"In-Hand Cash"`.

---

### Edge Cases

- What happens when the `Account` column contains extra leading/trailing whitespace or mixed casing (e.g., `"  in hand cash  "`, `"KOTAK BANK"`)? Whitespace is trimmed and case is ignored before alias matching.
- What happens if an `Account` cell contains an unrecognized string that does not match any alias, user `PaymentAccount`, or `UserPaymentWay`? It safely falls back to `"SBI Bank Account"` (or preserves a valid custom payment way string if matched) rather than crashing the import preview.
- What happens on multi-sheet workbooks (`All_Transactions`, `amazon`, `icici credit card`)? `All_Transactions` and single-sheet/CSV fallbacks use the new column mapping; `amazon` and `icici credit card` retain their specialized sheet rules.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The statement importer (`All_Transactions`, single-sheet Excel fallback, and CSV) MUST detect an optional column header case-insensitively matching `"Account"`, `"Payment Way"`, `"Payment Mode"`, or `"Payment Account"`.
- **FR-002**: When present and non-empty, the importer MUST map recognized case-insensitive aliases to the 8 core accounts:
  - `"in-hand cash"`, `"in hand cash"`, `"cash"` → `"In-Hand Cash"`
  - `"sbi"`, `"sbi bank"`, `"sbi bank account"` → `"SBI Bank Account"`
  - `"kotak"`, `"kotak bank"`, `"kotak bank account"` → `"Kotak Bank Account"`
  - `"amazon wallet"`, `"amazon pay wallet"` → `"Amazon Pay Wallet"`
  - `"amazon gift card"`, `"gift card"`, `"gift cards"` → `"Amazon Gift Card"`
  - `"amazon pay later"` → `"Amazon Pay Later"`
  - `"icici"`, `"icici credit card"` → `"ICICI Credit Card"`
  - `"flipkart pay later"` → `"Flipkart Pay Later"`
- **FR-003**: If the cell value does not match a built-in alias, the importer MUST check the user's custom `PaymentAccount` and `UserPaymentWay` records by exact case-insensitive name and use the canonical stored name if found.
- **FR-004**: If the column is missing or blank on a row, the importer MUST retain the existing fallback (`"SBI Bank Account"`, unless overridden by a matching Merchant Auto-Tag Rule's `default_account`).
- **FR-005**: If the row explicitly specifies a valid account/payment way in the column, a matching Merchant Auto-Tag Rule MUST NOT overwrite that explicit account with the rule's `default_account`.
- **FR-006**: ATM withdrawal auto-detection (`"atm wdl"` / `"atm cash"` debit) MUST continue routing as `Transfer`: `"SBI Bank Account"` → `"In-Hand Cash"`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Importing a mixed-account Excel or CSV file with an `Account` / `Payment Way` column routes 100% of recognized core and custom account rows to their exact target accounts in preview and commit without post-import manual editing.
- **SC-002**: Existing SBI bank statements without an `Account` column and ATM withdrawal rows continue importing with 100% backward compatibility.

## Assumptions

- Built-in alias matching applies after trimming whitespace and lowercasing the cell value.
- All 8 core accounts are already seeded for the user via `ensure_default_accounts_for_user(user)` during import preview and commit.
