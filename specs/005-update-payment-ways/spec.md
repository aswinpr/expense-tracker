# Feature Specification: Update Default Payment Way Options

**Feature Branch**: `005-update-payment-ways`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Update the Expense Tracker Payment Way options to match my core accounts ("SBI Bank Account", "Kotak Bank Account", "Amazon Pay Wallet", "Amazon Pay Later", "Amazon Gift Card", "ICICI Credit Card", "Flipkart Pay Later") while keeping "+ Add Custom" support and preserving 100% of existing database records without breaking historical entries.

Functional Requirements:
1. Updated Default Payment Way Dropdown: Replace the old default list in the Add/Edit Transaction form with these exact 7 default options: "SBI Bank Account", "Kotak Bank Account", "Amazon Pay Wallet", "Amazon Pay Later", "Amazon Gift Card", "ICICI Credit Card", and "Flipkart Pay Later", followed by the user's saved custom payment ways and "+ Add Custom".
2. Zero-Loss Backward Compatibility: Do not delete, alter, or reject any existing transactions in the database that use legacy payment ways (such as "GPay UPI", "Send by Brother", "Salary", "ATM", "Amazon Pay UPI", "Amazon Pay Gift Card", or existing UserPaymentWay entries). When editing an old transaction whose payment_way is not in the new 7 defaults, keep its current value pre-selected in the dropdown.
3. Smart Filter & Analytics Inclusion: Populate the Payment Way filter dropdown and Analytics & Graphs breakdown using the merged list of the 7 new defaults, the user's UserPaymentWay entries, and any distinct historical payment_way values present in that user's saved transactions so historical records remain fully filterable and visible in charts.
4. Credit & Pay-Later Tracking: Update the summary cards and Analytics credit/liability metric to track "ICICI Credit Card", "Amazon Pay Later", and "Flipkart Pay Later"."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Updated Core Payment Way Dropdown with Custom Support (Priority: P1)

An authenticated user opening the Add or Edit Transaction form sees the updated list of 7 core default Payment Way options (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Pay Later`, `Amazon Gift Card`, `ICICI Credit Card`, and `Flipkart Pay Later`), followed by their own saved custom payment ways, and `+ Add Custom` at the bottom. Selecting `+ Add Custom` continues to let the user create and auto-select a new custom payment way.

**Why this priority**: Aligning the entry form with the user's actual core accounts is the primary goal of this update and is used on every new transaction.

**Independent Test**: Can be fully tested by opening the Add Transaction form, inspecting the Payment Way dropdown order, creating a transaction with one of the 7 core defaults, and creating a transaction using `+ Add Custom`.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the Add Transaction form, **When** they open the Payment Way dropdown, **Then** the exact 7 default options (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Pay Later`, `Amazon Gift Card`, `ICICI Credit Card`, `Flipkart Pay Later`) appear in order, followed by the user's saved custom payment ways, followed by `+ Add Custom` at the bottom.
2. **Given** the user selects `+ Add Custom` in the Payment Way dropdown, **When** they enter a valid custom payment way name and save it, **Then** the custom payment way is saved to their account, auto-selected in the dropdown, and usable for logging the transaction.
3. **Given** an authenticated user attempts to log a new transaction with an unrecognized payment way that is neither one of the 7 defaults nor one of their saved custom payment ways, **When** they submit the transaction, **Then** the system rejects it with a clear validation error.

---

### User Story 2 - Zero-Loss Backward Compatibility for Historical Transactions (Priority: P1)

An authenticated user with existing transactions recorded under legacy default payment ways (such as `GPay UPI`, `Send by Brother`, `Salary`, `ATM`, `Amazon Pay UPI`, `Amazon Pay Gift Card`, or previously saved custom payment ways) retains 100% of their historical records intact. When editing any historical transaction whose payment way is not in the new 7 defaults, the Edit Transaction form keeps that transaction's current payment way pre-selected in the dropdown and allows saving changes without forcing the user to change the payment way.

**Why this priority**: Preserving multi-year financial history without data loss or broken edits is non-negotiable for ledger integrity.

**Independent Test**: Can be fully tested by loading an account with historical transactions using legacy payment ways, verifying all records remain visible and unaltered, opening one for editing, confirming its legacy payment way is pre-selected, and saving an edit to its amount or description.

**Acceptance Scenarios**:

1. **Given** an account has existing transactions using legacy payment ways (e.g., `GPay UPI`, `Salary`, `Send by Brother`, `Amazon Pay Gift Card`) or existing custom payment ways, **When** the update is applied, **Then** 100% of those existing transactions and custom payment ways remain intact, unaltered, and visible in the ledger.
2. **Given** an existing transaction has a legacy payment way (e.g., `GPay UPI`) that is not in the new 7 defaults, **When** the user opens that transaction in the Edit Transaction form, **Then** `GPay UPI` is included in the dropdown and pre-selected as the current value.
3. **Given** the user is editing an existing transaction with a legacy payment way, **When** they update another field (such as amount, date, category, or note) and save without changing the payment way, **Then** the transaction saves successfully while preserving its legacy payment way.
4. **Given** a historical transaction uses a legacy inflow payment way (such as `Salary` or `Send by Brother`), **When** summaries, charts, and exports are calculated, **Then** its inflow classification and exact two-decimal `₹` totals remain accurate.

---

### User Story 3 - Merged Filter & Analytics Coverage for Default, Custom, and Historical Ways (Priority: P2)

An authenticated user viewing the Transaction Ledger filter or Analytics & Graphs dashboard sees a merged list of Payment Ways combining the 7 new defaults, their saved custom payment ways, and any distinct historical payment ways present in their own saved transactions. Every historical, custom, and new default transaction remains filterable, exportable, and visible in charts.

**Why this priority**: Users rely on filters and analytics across multi-year data; hiding legacy payment ways from filters or charts would make historical spending unreachable.

**Independent Test**: Can be fully tested by viewing the Payment Way filter dropdown and Analytics & Graphs Payment Way breakdown for a user who has transactions in both the 7 new defaults and legacy payment ways, and verifying filtering and chart totals include all of them.

**Acceptance Scenarios**:

1. **Given** a user has transactions under legacy payment ways (e.g., `GPay UPI`, `ATM`), custom payment ways, and the 7 new defaults, **When** they open the Payment Way filter dropdown in the Ledger or Analytics view, **Then** the dropdown lists the merged deduplicated set of the 7 defaults, their saved custom payment ways, and all distinct historical payment ways from their transactions.
2. **Given** a user selects a legacy payment way (e.g., `GPay UPI`) in the Payment Way filter, **When** the filter is applied, **Then** all matching historical transactions are displayed accurately.
3. **Given** a user opens Analytics & Graphs or exports transactions to CSV, **When** data includes both new default and legacy payment ways, **Then** all payment ways present in the user's filtered transactions appear in the Payment Way breakdown chart, Most Used Payment Way KPI, and CSV export with exact two-decimal `₹` totals.

---

### User Story 4 - Updated Credit & Pay-Later Liability Tracking (Priority: P2)

An authenticated user viewing the dashboard summary cards and Analytics credit/liability metrics sees combined credit and pay-later exposure calculated across `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later`.

**Why this priority**: With `Flipkart Pay Later` added as a core default account, credit/liability tracking must include all three credit and pay-later accounts to give an accurate picture of short-term obligations.

**Independent Test**: Can be fully tested by logging transactions under `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later` and verifying the summary card and Analytics credit/liability metric sum all three accurately in `₹`.

**Acceptance Scenarios**:

1. **Given** a user has transactions recorded under `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later` within the selected period, **When** they view the summary cards or Analytics credit/liability metric, **Then** the displayed credit/pay-later total equals the exact sum of all three payment ways in `₹` (two decimal places).
2. **Given** a user has transactions only under `Flipkart Pay Later` (and zero under `ICICI Credit Card` or `Amazon Pay Later`), **When** they view the summary cards and Analytics credit/liability metric, **Then** the `Flipkart Pay Later` total is reflected accurately rather than showing zero.

---

### Edge Cases

- What happens if a user's historical transactions contain `GPay UPI` and the user also has `SBI Bank Account` in the new defaults? Both appear in the Filter dropdown and Analytics breakdown without duplicates; `GPay UPI` is only shown in the Add/Edit form dropdown when editing a transaction that already uses `GPay UPI` (unless the user explicitly adds it as a custom payment way).
- What happens if User A has historical transactions with `ATM` and User B does not? `ATM` appears in User A's merged filter/analytics list, and does not appear in User B's list, preserving strict per-user isolation.
- What happens if a user creates a custom payment way that matches one of the 7 new defaults (case-insensitive, e.g., `"sbi bank account"`)? The system rejects it as a duplicate of a built-in default.
- What happens if a user creates a custom payment way matching a removed legacy default (e.g., `"GPay UPI"`) that is not in the 7 new defaults? Because it is no longer a built-in default, the user is allowed to add it as a custom payment way if they wish to use it for new transactions, without duplicating any historical records in filters/analytics (deduplicated case-insensitively or by exact name).
- What happens when a user edits an old transaction with a legacy payment way, switches the dropdown to one of the 7 new defaults, and saves? The transaction updates to the newly selected payment way; if no other transactions for that user use that legacy payment way anymore, it naturally drops out of the user's historical-only filter list.
- What happens if a user cancels `+ Add Custom` while editing an old transaction that had a legacy payment way pre-selected? The dropdown reverts to the previously selected legacy payment way cleanly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST replace the built-in default Payment Way list in the Add/Edit Transaction form with these exact 7 options in order: `SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Pay Later`, `Amazon Gift Card`, `ICICI Credit Card`, and `Flipkart Pay Later`.
- **FR-002**: System MUST display the 7 default Payment Way options, followed by the authenticated user's saved custom payment ways, followed by `+ Add Custom` at the bottom of the Add/Edit Transaction form's Payment Way dropdown.
- **FR-003**: System MUST preserve 100% of existing transaction records and existing custom payment way entries without deleting, altering, or rejecting historical entries that use legacy payment ways (including `GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `Send by Brother`, `Salary`, or any other previously recorded value).
- **FR-004**: When a user opens an existing transaction for editing whose current payment way is not among the 7 new defaults or their saved custom payment ways, the Edit Transaction form MUST include that current payment way in the dropdown with it pre-selected, and MUST allow saving edits to that transaction while keeping that payment way.
- **FR-005**: System MUST validate newly created transactions (and payment way changes to new values) against the 7 new default options plus the authenticated user's saved custom payment ways, while allowing an existing transaction to retain its own current saved payment way on update.
- **FR-006**: System MUST populate the Payment Way filter dropdown (in both the Transaction Ledger and Analytics & Graphs) and the Analytics Payment Way breakdown using a deduplicated merged list of: (a) the 7 new defaults, (b) the authenticated user's saved custom payment ways, and (c) any distinct historical payment way values present in that user's saved transactions.
- **FR-007**: System MUST preserve accurate flow classification (`Inflow` vs. `Outflow`) for historical transactions using legacy inflow payment ways (such as `Salary` and `Send by Brother`) across summaries, charts, and CSV exports.
- **FR-008**: System MUST calculate the summary cards and Analytics credit/liability metric across `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later`, formatted in `INR` (`₹`) with exact two-decimal precision.
- **FR-009**: System MUST enforce strict per-user isolation so historical payment ways and custom payment ways belonging to one user are never visible to or selectable by another user.

### Key Entities

- **Default Payment Way**: One of the 7 built-in core account options (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Pay Later`, `Amazon Gift Card`, `ICICI Credit Card`, `Flipkart Pay Later`).
- **Custom Payment Way**: A user-scoped saved payment method created via `+ Add Custom`, with a unique per-user name (up to 50 characters) and an entry type (`Expense` or `Income`).
- **Historical Payment Way**: Any distinct payment way value already stored on a user's existing transactions that is not in the current 7 built-in defaults (e.g., `GPay UPI`, `Salary`, `Send by Brother`, `ATM`, `Amazon Pay Gift Card`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of existing transaction records and saved custom payment ways remain intact and readable after the update with zero data loss or migration errors.
- **SC-002**: Users can open any historical transaction with a legacy payment way, see its original payment way pre-selected, and save edits to the transaction in a single step without changing its payment way.
- **SC-003**: 100% of distinct payment ways used in a user's historical transactions appear in their Payment Way filter dropdown and Analytics & Graphs breakdown, returning exact two-decimal `₹` totals.
- **SC-004**: Summary cards and Analytics credit/liability metrics reflect 100% of spending across `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later` with exact two-decimal `₹` accuracy.

## Assumptions

- **Legacy Naming**: `Amazon Gift Card` in the new 7 defaults is distinct from the legacy `Amazon Pay Gift Card` string; existing `Amazon Pay Gift Card` records remain untouched as historical entries rather than being renamed or merged automatically, preserving 100% of existing database records without altering them.
- **New Transaction Validation**: New transactions must use one of the 7 new defaults or one of the user's saved custom payment ways; legacy defaults are only retained for viewing, filtering, analyzing, and editing existing historical transactions (unless the user explicitly adds one via `+ Add Custom`).
- **Credit & Pay-Later Entry Type**: `ICICI Credit Card`, `Amazon Pay Later`, and `Flipkart Pay Later` are all treated as `Expense` (outflow/liability) payment ways.
