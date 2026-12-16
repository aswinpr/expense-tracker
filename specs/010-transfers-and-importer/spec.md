# Feature Specification: Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer

**Feature Branch**: `010-transfers-and-importer`

**Created**: 2026-12-16

**Status**: Draft

**Input**: User description: "Add Inter-Account Transfers, Split-Account Payments, and a Multi-Sheet Statement Importer (for SBI Bank, Amazon Pay/Pay Later/Gift Card, and ICICI Credit Card Excel workbooks) to the Expense Tracker so all bank accounts, wallets, gift cards, credit cards, pay-later limits, and active EMIs stay reconciled without double-counting internal transfers or existing records.

Functional Requirements:
1. Inter-Account Transfers & Bill Repayments (Zero Double-Counting):
   - Add entry_type="transfer" with source_account and destination_account fields on Transaction.
   - Moving money between asset accounts (e.g., SBI Bank Account <-> Kotak Bank Account, or SBI -> Amazon Pay Wallet) deducts from source_account and adds to destination_account without counting as Expense or Income in Analytics.
   - Paying a Credit Card or Pay-Later bill (e.g., SBI -> ICICI Credit Card ₹10,390.08 / ₹16,694.07, or SBI -> Amazon Pay Later ₹1,380.44 / ₹745.00 / ₹2,173.00) deducts from SBI and reduces the liability / restores available credit on the target card or pay-later account.
2. Split-Account Payments:
   - Support splitting a single expense across two payment accounts (such as ₹1,150.00 paid via Amazon Gift Card ₹144.71 + Amazon Pay Wallet ₹1,005.29) so both balances update accurately from one transaction entry.
3. Multi-Sheet Excel Workbook Importer & Deduplicator:
   - Add an "Import Statement (.xlsx / .csv)" workflow that parses sheets ("All_Transactions", "amazon", "icici credit card") into a preview table before saving.
   - Automatically classify known transfer patterns (Kotak transfers, amazonpayc BBPS payments, amazonpayl repayments, amazonpayb wallet loads) as "transfer", ignore ₹0.00 adjustment rows, flag duplicate cross-sheet items (such as the ₹563 Pay-on-Delivery order present in both Amazon and ICICI sheets), separate EMI conversion reversals/principal/interest/IGST charges, and import active EMI plans with remaining installments.
4. Backward Compatibility: Preserve all 183 existing database transactions untouched and tag imported rows with external reference IDs (UTR / Ser No.) to prevent duplicate re-imports."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Inter-Account Transfers & Credit/Pay-Later Bill Repayments (Priority: P1)

An authenticated user can record an **Inter-Account Transfer** by selecting a `Source Account` and a `Destination Account` (such as moving funds between `SBI Bank Account` and `Kotak Bank Account`, loading `Amazon Pay Wallet` from `SBI Bank Account`, or paying an `ICICI Credit Card` or `Amazon Pay Later` bill from `SBI Bank Account`). Transfers deduct the exact `₹` amount from the source account and credit the destination account (or reduce credit liability / restore available credit on credit/pay-later destinations) without inflating `Total Inflows`, `Total Outflows`, or Analytics spending charts.

**Why this priority**: Internal transfers and bill repayments are essential to keep every bank, wallet, gift card, and credit limit reconciled without distorting real income and expense analytics.

**Independent Test**: Can be fully tested by recording a `₹5,000.00` transfer from `SBI Bank Account` to `Kotak Bank Account` and a `₹10,390.08` transfer from `SBI Bank Account` to `ICICI Credit Card`, confirming `SBI` drops by `₹15,390.08`, `Kotak` increases by `₹5,000.00`, `ICICI Credit Card` available credit restores by `₹10,390.08`, and `Total Inflows` / `Total Outflows` remain unchanged.

**Acceptance Scenarios**:

1. **Given** `SBI Bank Account` has `₹20,000.00` and `Kotak Bank Account` has `₹5,000.00`, **When** the user records a `₹3,000.00` transfer from `SBI Bank Account` to `Kotak Bank Account`, **Then** `SBI Bank Account` becomes `₹17,000.00`, `Kotak Bank Account` becomes `₹8,000.00`, and `Total Inflows` / `Total Outflows` do not change.
2. **Given** `ICICI Credit Card` has `₹10,390.08` in used credit and `SBI Bank Account` has `₹25,000.00`, **When** the user records a `₹10,390.08` transfer from `SBI Bank Account` to `ICICI Credit Card`, **Then** `SBI Bank Account` decreases by `₹10,390.08`, `ICICI Credit Card` available credit restores by `₹10,390.08`, and Analytics expense totals remain unchanged.
3. **Given** a user attempts to create a transfer where `Source Account` and `Destination Account` are the same account (or either is missing), **When** submitting, **Then** the system rejects the request with a clear validation error.

---

### User Story 2 - Split-Account Expense Payments (Priority: P1)

An authenticated user logging an expense can split a single transaction across two payment accounts (for example, a `₹1,150.00` order paid using `₹144.71` from `Amazon Gift Card` and `₹1,005.29` from `Amazon Pay Wallet`). Both accounts update by their respective split amounts from one transaction entry while the ledger records the single `₹1,150.00` expense without double-counting.

**Why this priority**: Online marketplaces frequently combine gift card balances with wallet or card payments on a single order; without split support, users must manually create fragmented entries or accept wrong account balances.

**Independent Test**: Can be fully tested by creating a `₹1,150.00` expense split between `Amazon Gift Card` (`₹144.71`) and `Amazon Pay Wallet` (`₹1,005.29`), verifying total outflows increase by `₹1,150.00`, `Amazon Gift Card` decreases by `₹144.71`, and `Amazon Pay Wallet` decreases by `₹1,005.29`.

**Acceptance Scenarios**:

1. **Given** an expense of `₹1,150.00`, **When** the user enables split payment with `Amazon Gift Card` (`₹144.71`) and `Amazon Pay Wallet` (`₹1,005.29`), **Then** the single transaction saves, `Amazon Gift Card` balance decreases by `₹144.71`, `Amazon Pay Wallet` balance decreases by `₹1,005.29`, and total outflows reflect `₹1,150.00`.
2. **Given** a user enters split amounts that do not sum to the transaction amount (e.g., `₹500.00 + ₹400.00 != ₹1,150.00`), **When** submitting, **Then** the system rejects the entry with a clear validation error.

---

### User Story 3 - Multi-Sheet Workbook Importer, Deduplicator & EMI Extractor (Priority: P2)

An authenticated user can upload an Excel workbook (`.xlsx` containing sheets such as `All_Transactions`, `amazon`, and `icici credit card`) or a `.csv` statement into an **Import Statement** workflow. The system parses rows into an interactive preview table before saving, automatically classifying known transfer patterns (`Kotak` transfers, `amazonpayc` BBPS payments, `amazonpayl` repayments, `amazonpayb` wallet loads) as `Transfer`, ignoring `₹0.00` adjustment rows, flagging duplicate cross-sheet orders (such as a `₹563.00` Pay-on-Delivery order appearing in both Amazon and ICICI sheets), separating EMI conversion reversals, principal, interest, and IGST charges, and importing active EMI plans with remaining installments. Users can review/toggle rows in the preview and commit the import idempotently.

**Why this priority**: Reconciling multi-month bank, Amazon, and credit card statements manually across dozens of rows is error-prone; automated classification and cross-sheet deduplication saves hours while keeping balances accurate.

**Independent Test**: Can be fully tested by uploading a multi-sheet `.xlsx` test workbook containing bank transfers, `₹0.00` rows, a duplicate `₹563.00` cross-sheet entry, and EMI lines, verifying the preview flags duplicates and classifies transfers, and confirming committing imports only non-duplicate rows and skips re-imports on a second upload.

**Acceptance Scenarios**:

1. **Given** a multi-sheet `.xlsx` workbook with `All_Transactions`, `amazon`, and `icici credit card` sheets, **When** uploaded for preview, **Then** the preview table displays parsed rows with auto-detected `Transfer` classifications (`Kotak`, `amazonpayc`, `amazonpayl`, `amazonpayb`), excludes `₹0.00` rows, and highlights cross-sheet duplicates (e.g., `₹563.00` Pay-on-Delivery) and previously imported external reference IDs (UTR / Ser No.) as skipped by default.
2. **Given** an ICICI Credit Card sheet contains EMI conversion reversals, principal, interest, and IGST rows, **When** parsed and confirmed, **Then** reversals do not create phantom income, interest/IGST charges are separated cleanly, and active EMI plans with remaining installments are imported without double-counting.
3. **Given** a statement has already been imported with external reference IDs (UTR / Ser No.), **When** the same statement is uploaded again, **Then** matching reference IDs are flagged as already imported and skipped so zero duplicate transactions are created.

---

### User Story 4 - Backward Compatibility with Existing Records (Priority: P1)

All 183+ existing database transactions, custom payment ways, accounts, credit limits, and active EMIs remain 100% intact and unaltered when transfers, split payments, and statement imports are added.

**Why this priority**: Preserving multi-year historical ledger integrity is non-negotiable.

**Independent Test**: Can be fully tested by verifying pre-existing expense and income records retain identical totals, balances, and edit behavior after migrations.

**Acceptance Scenarios**:

1. **Given** an account with 183+ existing transactions, **When** the new features are enabled, **Then** all existing transactions remain intact, summaries and analytics continue matching historical totals, and only explicitly created transfers/splits/imports affect balances.

---

### Edge Cases

- What happens if an imported row has a missing or blank external reference ID? The system generates a deterministic fallback fingerprint (from date, amount, account, and normalized description) or allows user confirmation in the preview without crashing.
- What happens if a split payment selects the same account for both legs? The system rejects duplicate accounts in a single split or merges them cleanly (preferring explicit validation error so the user doesn't split into the same account accidentally).
- What happens if a user edits or deletes a split transaction or transfer? Updating or deleting the transaction atomically updates or removes both affected account balances/allocations.
- What happens if User A imports a statement or creates a transfer? All transfers, splits, and external reference deduplication checks are strictly scoped per user.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support `Transfer` entries (`entry_type = "transfer"`) with `source_account` and `destination_account`, deducting from `source_account` and adding to `destination_account` (or reducing credit liability / restoring available credit when `destination_account` is a Credit Card / Pay Later account) while excluding transfers from `Total Inflows`, `Total Outflows`, and Analytics expense/income aggregations.
- **FR-002**: System MUST support splitting a single expense transaction across two payment accounts, validating that each split amount is positive and the split amounts sum to the exact two-decimal `₹` transaction amount, and updating both accounts' live balances/credit limits atomically.
- **FR-003**: System MUST provide a multi-sheet statement import workflow (`.xlsx` and `.csv`) with a preview step prior to persistence that:
  - Parses sheets (`All_Transactions`, `amazon`, `icici credit card`, or standard CSV)
  - Classifies known transfer patterns (`Kotak`, `amazonpayc`, `amazonpayl`, `amazonpayb`) as `Transfer`
  - Filters out `₹0.00` adjustment rows
  - Flags cross-sheet duplicates (e.g., matching date/amount Pay-on-Delivery orders across Amazon and ICICI sheets) and previously imported external reference IDs (UTR / Ser No.)
  - Separates EMI conversion reversals, principal, interest, and IGST charges, and imports active EMI plans with remaining installments
- **FR-004**: System MUST store external reference IDs on imported transactions per user so re-uploading an overlapping statement prevents duplicate imports.
- **FR-005**: System MUST preserve 100% of existing historical transactions and enforce strict per-user isolation across all transfers, split payments, and statement imports.

### Key Entities

- **Transfer Transaction**: A transaction with `entry_type = "transfer"`, `source_account`, `destination_account`, exact `₹` amount, date, and optional note.
- **Transaction Split**: A per-transaction allocation linking a payment account and exact `₹` split amount so one expense can draw from multiple accounts.
- **Imported Statement Preview Row**: A transient parsed row containing date, description, amount, detected entry type (`expense`, `income`, `transfer`), mapped account(s), external reference ID, duplicate/skip status, and EMI metadata.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of internal transfers and credit/pay-later bill repayments reconcile both source and destination accounts to exact two-decimal `₹` precision with zero impact on `Total Inflows` or `Total Outflows`.
- **SC-002**: 100% of split-account expenses deduct the exact two-decimal `₹` allocation from both participating accounts without double-counting the expense.
- **SC-003**: Multi-sheet `.xlsx` preview accurately classifies transfers, skips `₹0.00` rows, flags cross-sheet duplicates, and prevents duplicate re-imports via external reference IDs.
- **SC-004**: 100% of pre-existing transactions remain intact and unaltered after deployment.

## Assumptions

- **Transfer Categories**: Transfers do not require a spending category (or default to a system/optional transfer label) because they represent internal balance movements rather than consumption.
- **Workbook Sheet Detection**: The `.xlsx` parser matches sheet names case-insensitively (`all_transactions`, `amazon`, `icici credit card`) and gracefully skips sheets that are absent from a given workbook.
- **Split Limit**: Supporting 2 split legs (primary + secondary account) covers real-world marketplace split orders (`Gift Card` + `Wallet` / `Card`); the underlying split model supports arbitrary `N >= 2` legs cleanly.
