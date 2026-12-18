# Feature Specification: Cash Spending, Split Payments & Cash Reconciliation

**Feature Branch**: `014-cash-spending-reconciliation`

**Created**: 2026-12-18

**Status**: Draft

**Input**: User description: "Enhance the Expense Tracker so spending from \"In-Hand Cash\" deducts accurately from the user's physical cash balance, appears properly in Analytics as a real expense, supports Cash + Digital split purchases, and provides a quick Cash Reconciliation (\"Adjust Actual Cash\") option."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Fast Cash Expense Entry with Live Balance & Overdraft Hint (Priority: P1)

As a user paying with physical cash, I want to select "In-Hand Cash" directly in the quick-entry expense form—seeing its live remaining balance right in the dropdown—and get a gentle inline warning if an expense exceeds my recorded cash balance without blocking me from saving.

**Why this priority**: Daily cash expenses are the primary reason for tracking "In-Hand Cash". Seeing the current cash balance inline and getting an immediate overdraft hint prevents accidental errors while preserving flexibility when an ATM withdrawal or opening balance hasn't been logged yet.

**Independent Test**: Can be tested independently by setting an "In-Hand Cash" opening balance of ₹1,500.00, recording a ₹250.00 cash expense in the quick-entry form, verifying the balance drops to ₹1,250.00 and Analytics Outflows/Category/Trends include ₹250.00, and then entering a ₹2,000.00 cash expense to confirm the inline warning appears while still allowing save.

**Acceptance Scenarios**:

1. **Given** the user has an "In-Hand Cash" balance of ₹1,500.00, **When** they open the quick-entry Expense form or drawer, **Then** "In-Hand Cash (₹1,500.00)" appears in the Payment Account selector with its live formatted balance.
2. **Given** the user logs a ₹250.00 Expense paid via "In-Hand Cash", **When** the transaction is saved, **Then** the "In-Hand Cash" balance updates to ₹1,250.00, and Total Outflows, Category Allocation, and Spending Trends include the ₹250.00 expense (while any prior bank-to-cash ATM transfers remain excluded from Expense totals).
3. **Given** the user enters a ₹2,000.00 Expense on "In-Hand Cash" when the current balance is ₹1,250.00, **When** the amount exceeds the live balance, **Then** a subtle inline warning is displayed (alerting that the expense exceeds current In-Hand Cash), and the user can still submit and save the transaction without being blocked.

---

### User Story 2 - Cash + Digital Split Purchases (Priority: P2)

As a user who occasionally pays part of a bill in cash and the remainder via UPI or card, I want "In-Hand Cash" available in the Split Payment selector so both account balances update accurately from one transaction.

**Why this priority**: Real-world shop and restaurant bills often combine leftover physical cash with UPI/bank or card payments. Supporting "In-Hand Cash" in splits prevents users from having to create two separate manual entries.

**Independent Test**: Can be tested independently by toggling Split Payment on a ₹500.00 expense, assigning ₹200.00 to "In-Hand Cash" and ₹300.00 to "SBI Bank Account", saving, and verifying "In-Hand Cash" decreases by ₹200.00, "SBI Bank Account" decreases by ₹300.00, and total recorded expense is ₹500.00.

**Acceptance Scenarios**:

1. **Given** the user enables the Split Payment toggle on an Expense entry of ₹500.00, **When** they select "In-Hand Cash" (₹200.00) and "SBI Bank Account" (₹300.00), **Then** both accounts appear with their live balances in the split selectors and the split total validates to ₹500.00.
2. **Given** the split expense is saved, **When** account balances and analytics refresh, **Then** "In-Hand Cash" decreases by ₹200.00, "SBI Bank Account" decreases by ₹300.00, and Analytics records a single ₹500.00 expense under the selected category.
3. **Given** the "In-Hand Cash" portion in a split exceeds the current "In-Hand Cash" balance, **When** the user enters that amount, **Then** the subtle inline low-cash warning appears without blocking save.

---

### User Story 3 - Quick Cash Reconciliation ("Count & Adjust Cash") (Priority: P3)

As a user who sometimes forgets to log small cash purchases (like tea, tips, or auto fares), I want a "Reconcile" action on the "In-Hand Cash" card where I enter the actual physical cash in my wallet, see the exact difference, and log a single adjustment transaction to bring the app balance back in sync.

**Why this priority**: Physical cash inevitably drifts over time due to small unlogged expenses. A one-step reconciliation flow keeps the cash ledger trustworthy without forcing the user to hunt for missing receipts.

**Independent Test**: Can be tested independently by having an "In-Hand Cash" app balance of ₹1,250.00, clicking "Reconcile" on the "In-Hand Cash" card, entering ₹1,100.00 as Actual Cash, confirming the calculated difference of -₹150.00, submitting, and verifying a ₹150.00 Expense categorized as "Cash Adjustment / Misc" is created and the "In-Hand Cash" balance becomes ₹1,100.00.

**Acceptance Scenarios**:

1. **Given** the "In-Hand Cash" account card displays an App Balance of ₹1,250.00, **When** the user clicks "Reconcile", **Then** a reconciliation prompt opens showing the current App Balance (₹1,250.00) and an input for Actual Physical Cash (₹).
2. **Given** the user enters ₹1,100.00 as Actual Cash, **When** the difference is calculated, **Then** the UI displays a difference of `-₹150.00` (unlogged outflow) and offers to log a ₹150.00 Expense on "In-Hand Cash" categorized as "Cash Adjustment / Misc".
3. **Given** the user enters ₹1,400.00 as Actual Cash when App Balance is ₹1,250.00, **When** the difference is calculated, **Then** the UI displays `+₹150.00` (unlogged inflow) and offers to log a ₹150.00 Income on "In-Hand Cash" categorized as "Cash Adjustment / Misc".
4. **Given** the user enters ₹1,250.00 matching the App Balance, **When** the difference is ₹0.00, **Then** the UI indicates cash is already balanced and disables creating a zero-amount adjustment transaction.

---

### Edge Cases

- What happens when the user's "In-Hand Cash" balance is already negative (e.g., -₹100.00) and they log another cash expense? The subtle inline warning still appears showing the current balance and that the expense will keep/push cash negative, while still allowing save.
- What happens if the "Cash Adjustment / Misc" category does not yet exist for a user when they reconcile cash? The system ensures "Cash Adjustment / Misc" is available (created automatically for that user or seeded non-destructively) so reconciliation never fails due to a missing category.
- What happens if the user cancels the Reconciliation dialog before confirming? No adjustment transaction is created and the "In-Hand Cash" balance remains unchanged.
- What happens if a user reconciles cash with 2-decimal paise precision (e.g., Actual Cash ₹1,099.50 vs App Balance ₹1,250.00)? Exact `Decimal(12, 2)` subtraction produces `-₹150.50` without floating-point rounding drift.
- What happens to existing historical transactions (including legacy `"ATM"` records) and bank-to-cash ATM transfers? Existing records remain untouched, and bank-to-cash ATM transfers remain excluded from Expense/Income analytics totals.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Quick-Entry Expense selectors (both QuickEntryBar and QuickEntryDrawer) MUST display "In-Hand Cash" with its live formatted balance (e.g., `In-Hand Cash (₹1,500.00)`).
- **FR-002**: Saving an Expense paid via "In-Hand Cash" MUST deduct the exact `Decimal(12, 2)` amount from the "In-Hand Cash" account balance and include the expense in Total Outflows, Category Allocation, and Spending Trends, while continuing to exclude bank-to-cash transfers from Expense totals.
- **FR-003**: Quick-Entry and Split Payment forms MUST display a subtle, non-blocking inline warning whenever the entered "In-Hand Cash" expense or split portion exceeds the current "In-Hand Cash" balance.
- **FR-004**: Split Payment selectors MUST include "In-Hand Cash" alongside bank, wallet, gift card, credit card, and pay-later accounts, deducting each split portion from its respective account in a single transaction.
- **FR-005**: The "In-Hand Cash" account card in AccountsOverview MUST expose a "Reconcile" action opening a Count & Adjust Cash workflow.
- **FR-006**: The Cash Reconciliation workflow MUST accept the user's Actual Physical Cash (`>= 0`, 2 decimal places), compute `Difference = Actual Cash − App Balance` using exact decimal arithmetic, and allow logging a single adjustment transaction on "In-Hand Cash" categorized as `"Cash Adjustment / Misc"` (Expense when `Difference < 0`, Income when `Difference > 0`, and no transaction when `Difference == 0`).
- **FR-007**: The system MUST ensure the `"Cash Adjustment / Misc"` category is available to the user during reconciliation without altering or deleting any existing user categories or historical transactions.

### Key Entities *(include if feature involves data)*

- **PaymentAccount ("In-Hand Cash")**: Liquid account (`account_category = "cash"`) whose `current_balance` equals `opening_balance + inflows − outflows + incoming_transfers − outgoing_transfers`.
- **Transaction / TransactionSplit**: Expense, Income, or Split entries referencing "In-Hand Cash" (including reconciliation adjustment transactions categorized under `"Cash Adjustment / Misc"`).
- **Category ("Cash Adjustment / Misc")**: Default or auto-provisioned category used for physical cash reconciliation adjustments.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can log a cash expense or a Cash + Digital split purchase from Quick-Entry in under 10 seconds, with live "In-Hand Cash" balance updating immediately upon save.
- **SC-002**: 100% of "In-Hand Cash" expenses (including reconciliation Expense adjustments) appear in Analytics Total Outflows, Category Allocation, and Spending Trends, while 0% of bank-to-cash ATM transfers are counted as Expenses.
- **SC-003**: Reconciling "In-Hand Cash" brings the App Balance to match the user's entered Actual Physical Cash to the exact paisa (`0.00` discrepancy after adjustment) in a single confirmation step.
- **SC-004**: Users with an insufficient recorded cash balance still have 100% ability to save cash expenses after seeing the non-blocking inline warning.

## Assumptions

- "In-Hand Cash" account seeding (`013-in-hand-cash-account`) is already present and active for all users.
- Reconciliation adjustments use today's date by default and a clear default note (e.g., `"Cash reconciliation adjustment"`), editable or confirmable by the user before saving.
- `"Cash Adjustment / Misc"` is treated as a standard user-visible category so reconciliation entries appear cleanly in Category Allocation and transaction filters.
