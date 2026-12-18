# Feature Specification: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Feature Branch**: `013-in-hand-cash-account`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Add "In-Hand Cash" as a pre-configured liquid account (joining SBI Bank Account, Kotak Bank Account, Amazon Pay Wallet, and Amazon Gift Card) for 8 total core accounts, with full support for Opening Balance, ATM withdrawal transfers, cash expenses/income, split payments, filtering, bulk tagging, and dashboard totals—without altering any existing transactions or balances.

Functional Requirements:
1. New Core Liquid Account:
   - Seed "In-Hand Cash" (account_category: "cash") as a default liquid account for all existing and new users with editable Opening Balance (₹) and Current Balance = Opening Balance + Inflows − Outflows + Incoming Transfers − Outgoing Transfers.
   - Include "In-Hand Cash" inside the "Total Liquid Balance" KPI sparkline card, the Accounts & Cards overview strip, Quick-Entry grouped account selectors, Transfer source/destination dropdowns, Split-Account payment selectors, and Multi-Filter account dropdowns.
2. ATM Withdrawal as Bank-to-Cash Transfer:
   - Support transferring cash out of bank accounts (e.g., SBI Bank Account → In-Hand Cash) via the Transfer tab so ATM withdrawals increase In-Hand Cash and decrease SBI without double-counting as an expense in Analytics.
   - Update the Excel/CSV Statement Importer's smart classifier to auto-detect "ATM WDL" / "ATM CASH" rows in SBI statements as Transfer (source: "SBI Bank Account", destination: "In-Hand Cash").
3. Non-Destructive Compatibility:
   - Do not modify or delete any existing transactions, legacy payment ways, custom accounts, credit limits, or EMI plans. Existing rows stay untouched; users simply set their current physical cash on hand as the Opening Balance."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - In-Hand Cash Pre-Configured Liquid Account (Priority: P1)

An authenticated user sees **In-Hand Cash** as an 8th pre-configured core account (the 5th liquid account alongside `SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, and `Amazon Gift Card`) across the dashboard's `Total Liquid Balance` KPI card, `Accounts & Cards` overview, `Quick-Entry` grouped account selector, `Transfer` source/destination dropdowns, `Split Payment` selectors, and `Multi-Filter` dropdown. The user can set their physical cash on hand via `Opening Balance (₹)` and log cash expenses or cash inflows against `In-Hand Cash`.

**Why this priority**: Tracking physical cash alongside digital bank/wallet accounts completes the user's liquid cash picture.

**Independent Test**: Can be fully tested by opening the dashboard, setting `In-Hand Cash` Opening Balance to `₹2,000.00`, logging a `₹350.00` cash expense, and verifying `In-Hand Cash` `Current Balance` becomes `₹1,650.00` and `Total Liquid Balance` includes it.

**Acceptance Scenarios**:

1. **Given** an existing or newly registered user, **When** accounts load, **Then** all 8 core accounts (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Gift Card`, `In-Hand Cash`, `ICICI Credit Card`, `Amazon Pay Later`, `Flipkart Pay Later`) are present, with `In-Hand Cash` classified as a liquid `Cash` account.
2. **Given** `In-Hand Cash` has an Opening Balance of `₹2,000.00`, **When** the user logs a `₹350.00` expense and a `₹500.00` cash inflow on `In-Hand Cash`, **Then** `In-Hand Cash` `Current Balance` equals `₹2,150.00` and `Total Liquid Balance` reflects `₹2,150.00`.

---

### User Story 2 - ATM Withdrawals as Bank-to-Cash Transfers & Statement Auto-Detection (Priority: P1)

An authenticated user withdrawing physical cash from an ATM can record an inter-account transfer (e.g., `SBI Bank Account` → `In-Hand Cash` for `₹5,000.00`) via the `Transfer` tab, deducting `₹5,000.00` from `SBI Bank Account` and adding `₹5,000.00` to `In-Hand Cash` without counting as an expense in `Total Monthly Spend` or Analytics. When importing an SBI statement (`.xlsx` / `.csv`), rows containing `ATM WDL` or `ATM CASH` are automatically classified in the preview as `Transfer` (`SBI Bank Account` → `In-Hand Cash`).

**Why this priority**: Treating ATM withdrawals as transfers prevents double-counting when the withdrawn cash is later spent on cash expenses.

**Independent Test**: Can be fully tested by transferring `₹5,000.00` from `SBI Bank Account` to `In-Hand Cash` (and importing a statement row `"ATM WDL/1234"`), verifying `SBI` decreases by `₹5,000.00`, `In-Hand Cash` increases by `₹5,000.00`, and `Total Outflows` remains unchanged.

**Acceptance Scenarios**:

1. **Given** `SBI Bank Account` has `₹20,000.00` and `In-Hand Cash` has `₹1,000.00`, **When** the user records a `₹5,000.00` transfer from `SBI Bank Account` to `In-Hand Cash`, **Then** `SBI Bank Account` becomes `₹15,000.00`, `In-Hand Cash` becomes `₹6,000.00`, `Total Liquid Balance` remains `₹21,000.00`, and `Total Outflows` is unchanged.
2. **Given** an uploaded SBI statement contains `"ATM WDL/5544"` or `"ATM CASH WITHDRAWAL"`, **When** previewed in `Import Statement`, **Then** it is auto-classified as `Transfer` with `source: SBI Bank Account` and `destination: In-Hand Cash`.

---

### User Story 3 - Non-Destructive Backward Compatibility (Priority: P1)

All existing database transactions (including historical `"ATM"` legacy entries), custom accounts, credit limits, and active EMI plans remain 100% untouched and unaltered.

**Why this priority**: Existing multi-year ledger records and balances must stay completely intact.

**Independent Test**: Can be fully tested by verifying existing legacy `"ATM"` transactions remain unaltered in storage and filterable in the ledger while `"In-Hand Cash"` starts cleanly at `₹0.00` until the user sets an Opening Balance or records transfers/entries.

**Acceptance Scenarios**:

1. **Given** an account with existing historical transactions (including legacy `"ATM"` entries), **When** the update is applied, **Then** 100% of existing transactions, balances, credit limits, and EMI plans remain unaltered.

---

### Edge Cases

- What happens if a user already created a custom account named `"In-Hand Cash"` (case-insensitive) prior to this update? The seeding process skips creating a duplicate and preserves the user's existing `"In-Hand Cash"` account and balance.
- What happens if an imported SBI statement row has `"ATM WDL"` with `₹0.00` amount? It is ignored by the `₹0.00` filter just like any other zero-amount adjustment row.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST add `"In-Hand Cash"` (`cash` liquid category) as the 8th pre-configured default account for all existing and newly registered users, computing `Current Balance = Opening Balance + Inflows − Outflows + Incoming Transfers − Outgoing Transfers` in exact two-decimal `₹` precision.
- **FR-002**: System MUST include `"In-Hand Cash"` in `Total Liquid Balance`, the `Accounts & Cards` overview, `Quick-Entry` grouped account selectors, `Transfer` source/destination dropdowns, `Split Payment` selectors, and `Multi-Filter` account dropdowns.
- **FR-003**: System MUST auto-classify `"ATM WDL"` and `"ATM CASH"` rows (case-insensitive) in SBI statement imports as `Transfer` (`SBI Bank Account` → `In-Hand Cash`).
- **FR-004**: System MUST preserve 100% of existing transactions, legacy payment ways (including `"ATM"`), custom accounts, credit limits, and EMI plans without deleting or altering existing rows.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of existing and new users see `"In-Hand Cash"` among their 8 default accounts with zero duplicate accounts or migration errors.
- **SC-002**: ATM withdrawal transfers (`SBI Bank Account` → `In-Hand Cash`) preserve `Total Liquid Balance` to the exact paisa (`₹0.01`) with zero impact on `Total Outflows`.
- **SC-003**: 100% of pre-existing transactions remain intact and unaltered.
