# Feature Specification: Convert to EMI & Installment Tracker

**Feature Branch**: `007-emi-conversion-tracker`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Add a "Convert to EMI" feature for Credit Card and Pay-Later accounts (such as ICICI Credit Card, Amazon Pay Later, and Flipkart Pay Later) so large purchases can be converted into monthly installments, tracked across months, and paid off while accurately blocking and restoring credit limits without double-counting expenses.

Functional Requirements:
1. Convert Existing Transaction or Create New EMI Purchase:
   - On any Credit Card or Pay-Later expense transaction (e.g., ₹20,000 on ICICI Credit Card), provide a "Convert to EMI" button.
   - Users enter: Tenure in months (e.g., 3, 6, 9, 12, 18, 24), Interest Rate % p.a. (or Flat Monthly EMI amount, defaulting to 0% for No-Cost EMI), Processing Fee (₹, optional), and Start Month/Date.
   - Also allow creating an EMI plan directly when logging a new Credit Card / Pay-Later purchase.
2. Credit Limit Blocking & Restoration Math:
   - Converting a ₹20,000 transaction to EMI prevents double-counting it as a second expense.
   - The unbilled/remaining EMI principal remains blocked against the account's Credit Limit (Available Credit = Credit Limit − Unbilled Regular Spend − Remaining EMI Principal).
   - As each monthly EMI installment is marked Paid (from a selected bank account such as SBI Bank Account or Kotak Bank Account), the principal portion restores Available Credit on the card, deducts the EMI amount from the paying bank account, and logs any interest/fee separately.
3. EMI Tracker Dashboard & Schedule:
   - Display an "Active EMIs" section showing each EMI plan's item/note, original amount, monthly EMI (₹), paid vs. total installments (e.g., 2 / 6 paid), remaining principal, next due date, and a "Pay Installment" action button.
   - Expandable installment schedule showing each month's due date, principal, interest, total EMI, and status (Paid / Upcoming).
4. Backward Compatibility: Preserve all existing transactions, account balances, and credit limits without altering unrelated historical records."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Convert Credit Purchase to EMI or Create New EMI Purchase (Priority: P1)

An authenticated user can convert an existing Credit Card or Pay-Later expense transaction (e.g., `₹20,000.00` on `ICICI Credit Card`) into a monthly EMI plan using a **Convert to EMI** action, or create an EMI plan directly when logging a new Credit Card / Pay-Later purchase. The user specifies Tenure (months, e.g., 3, 6, 9, 12, 18, 24), Interest Rate `% p.a.` (defaulting to `0%` for No-Cost EMI) or a Flat Monthly EMI amount, optional Processing Fee (`₹`), and Start Date, and the system generates a monthly installment schedule without double-counting the original purchase as a second expense.

**Why this priority**: Converting large credit/pay-later purchases into structured monthly schedules without distorting expense totals is the foundation of the EMI workflow.

**Independent Test**: Can be fully tested by logging a `₹20,000.00` expense on `ICICI Credit Card`, clicking `Convert to EMI` with 4 months at `0%` interest, confirming total outflows remain `₹20,000.00` (not `₹40,000.00`), and verifying 4 monthly installments of `₹5,000.00` are generated.

**Acceptance Scenarios**:

1. **Given** an existing expense transaction of `₹20,000.00` on `ICICI Credit Card`, **When** the user clicks `Convert to EMI` and submits a 6-month tenure at `0%` interest starting on `2026-12-15`, **Then** an EMI plan is created with 6 monthly installments whose principal sums to exactly `₹20,000.00`, and total outflows are not double-counted.
2. **Given** a user is logging a new expense on `Amazon Pay Later` or `Flipkart Pay Later`, **When** they enable the `Convert to EMI` option in the entry form and specify tenure, interest/flat EMI, optional processing fee, and start date, **Then** the purchase and its EMI schedule are created together in one step.
3. **Given** an expense on a liquid account (such as `SBI Bank Account`) or an income transaction, **When** viewed in the ledger, **Then** `Convert to EMI` is not offered for non-credit transactions.
4. **Given** a transaction has already been converted to an EMI plan, **When** viewed in the ledger, **Then** it displays an `EMI` indicator and cannot be converted a second time.

---

### User Story 2 - Credit Limit Blocking & Installment Repayment Math (Priority: P1)

While an EMI plan is active, its **Remaining EMI Principal** remains blocked against the credit card or pay-later account's Credit Limit (`Available Credit = Credit Limit − Unbilled Regular Spend − Remaining EMI Principal`). When the user marks a monthly EMI installment as **Paid** from a selected bank/wallet account (such as `SBI Bank Account` or `Kotak Bank Account`), the principal portion restores `Available Credit` on the credit account, the installment payment amount deducts from the selected bank account's `Current Balance`, and any interest or processing fee is recorded separately.

**Why this priority**: Accurate credit limit blocking and restoration is the core financial promise of an EMI tracker; otherwise available credit appears artificially inflated or double-deducted.

**Independent Test**: Can be fully tested on `ICICI Credit Card` (`Limit = ₹50,000.00`) with a `₹12,000.00` 3-month No-Cost EMI (`Available Credit = ₹38,000.00`), then paying Installment 1 (`₹4,000.00`) from `SBI Bank Account` (`Opening Balance = ₹20,000.00`), and verifying `Available Credit` restores to `₹42,000.00` and `SBI Bank Account` drops to `₹16,000.00`.

**Acceptance Scenarios**:

1. **Given** `ICICI Credit Card` has a Credit Limit of `₹50,000.00`, `₹2,000.00` in regular unbilled spend, and a `₹12,000.00` purchase converted to EMI (0 paid), **When** account balances are viewed, **Then** `Remaining EMI Principal` is `₹12,000.00`, total blocked/used credit is `₹14,000.00`, and `Available Credit` is `₹36,000.00`.
2. **Given** an upcoming EMI installment with `Principal = ₹4,000.00` and `Interest = ₹150.00` (total `₹4,150.00`), **When** the user marks it `Paid` from `SBI Bank Account`, **Then** `Remaining EMI Principal` decreases by `₹4,000.00`, `ICICI Credit Card` `Available Credit` increases by `₹4,000.00`, `SBI Bank Account` `Current Balance` decreases by `₹4,150.00`, and `₹150.00` is tracked separately as interest cost.
3. **Given** an EMI plan has a Processing Fee of `₹199.00`, **When** the first installment is paid from `SBI Bank Account` (or when the fee is applied), **Then** the `₹199.00` processing fee is tracked separately without reducing the `Remaining EMI Principal`.

---

### User Story 3 - Active EMIs Dashboard & Expandable Installment Schedule (Priority: P2)

An authenticated user sees an **Active EMIs** section on the dashboard displaying each active (and completed) EMI plan's item/note, credit account name, original amount (`₹`), monthly EMI (`₹`), progress (`paid / total` installments, e.g., `2 / 6 paid`), remaining principal (`₹`), next due date, and a **Pay Installment** button. Expanding any EMI card reveals the full month-by-month schedule showing installment number, due date, principal (`₹`), interest (`₹`), total EMI (`₹`), and status (`Paid` or `Upcoming`).

**Why this priority**: Clear visibility into upcoming due dates, remaining principal, and one-click installment payment makes multi-month EMI management effortless.

**Independent Test**: Can be fully tested by creating a 6-month EMI plan, viewing it in the `Active EMIs` section, expanding its schedule to inspect all 6 rows (`Paid` / `Upcoming`), and clicking `Pay Installment` to pay the next due installment.

**Acceptance Scenarios**:

1. **Given** a user has active EMI plans, **When** they view the dashboard, **Then** the `Active EMIs` section lists each plan with item/note, account, original amount, monthly EMI (`₹`), `paid / total` count, remaining principal (`₹`), next due date, and a `Pay Installment` button.
2. **Given** the user expands an EMI plan's schedule, **When** the schedule opens, **Then** every monthly installment displays its installment number, due date, principal (`₹`), interest (`₹`), total EMI (`₹`), and status (`Paid` with payment date/source account, or `Upcoming`).
3. **Given** the final installment of an EMI plan is marked `Paid`, **When** the dashboard updates, **Then** `Remaining Principal` becomes `₹0.00`, progress shows `N / N paid` (Completed), and `Pay Installment` is no longer active for that plan.

---

### User Story 4 - Backward Compatibility with Existing Records (Priority: P1)

All existing transactions (including all historical entries), account balances, and credit limits remain 100% intact without altering unrelated historical records. Unconverted regular credit card and pay-later transactions continue to count toward unbilled regular spend as before.

**Why this priority**: Existing multi-year ledger data and account balances must remain completely undisturbed when EMI tracking is introduced.

**Independent Test**: Can be fully tested by verifying all pre-existing transactions, liquid balances, and credit limits remain identical before and after enabling EMI tracking until a transaction is explicitly converted.

**Acceptance Scenarios**:

1. **Given** an account has existing regular transactions and configured balances/limits, **When** the EMI feature is enabled, **Then** 100% of existing transactions, balances, and credit limits remain unaltered.

---

### Edge Cases

- What happens if total principal across `N` months does not divide evenly into paisa (e.g., `₹20,000.00 / 3 = ₹6,666.67`)? Any rounding remainder is absorbed into the final installment so the sum of all installment principals equals the exact original purchase amount to two decimal places (`₹20,000.00`).
- What happens if a user tries to pay an installment that is already marked `Paid`? The system rejects duplicate payment of an already-paid installment.
- What happens if a user tries to convert a transaction with an invalid tenure (e.g., `0` or negative), negative interest rate, negative processing fee, or negative flat EMI? The system rejects the request with a clear validation error.
- What happens if User A creates an EMI plan or pays an installment? All EMI plans, schedules, and repayments are strictly isolated per user and never accessible to User B.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow authenticated users to convert any of their existing `Credit Card / Pay Later` expense transactions into an EMI plan (preventing duplicate conversion of the same transaction), and MUST also allow creating an EMI plan directly when logging a new `Credit Card / Pay Later` expense.
- **FR-002**: System MUST accept EMI configuration inputs: `Tenure` (positive integer months, e.g., 3, 6, 9, 12, 18, 24), `Interest Rate % p.a.` (non-negative, defaulting to `0.00` for No-Cost EMI) or `Flat Monthly EMI` amount (`₹`), optional `Processing Fee` (`₹`, non-negative, defaulting to `0.00`), and `Start Date`.
- **FR-003**: System MUST generate a complete month-by-month installment schedule where the sum of installment principals equals the exact original purchase amount in `₹` (two-decimal precision).
- **FR-004**: System MUST NOT double-count an EMI-converted transaction as a second expense in ledger totals, outflows, or credit usage; instead, the account's credit calculation MUST block `Unbilled Regular Spend + Remaining EMI Principal` against `Credit Limit` (`Available Credit = Credit Limit − Unbilled Regular Spend − Remaining EMI Principal`).
- **FR-005**: System MUST allow marking an upcoming EMI installment as `Paid` from a selected user-owned `Bank / Wallet / Gift Card` account (or external source), restoring `Available Credit` on the credit account by the installment's principal portion, deducting the installment payment (plus any due processing fee) from the selected bank/wallet account's `Current Balance`, and recording interest/fee separately.
- **FR-006**: System MUST display an **Active EMIs** section on the dashboard showing each plan's item/note, account name, original amount (`₹`), monthly EMI (`₹`), `paid / total` installments, remaining principal (`₹`), next due date, a `Pay Installment` button, and an expandable installment schedule (due date, principal, interest, total EMI, status).
- **FR-007**: System MUST preserve 100% of existing transactions, account balances, and credit limits without altering unrelated historical records, and MUST enforce strict per-user isolation across all EMI plans and installments.

### Key Entities

- **EMI Plan**: A user-scoped installment plan linked to a credit/pay-later account and its source purchase transaction, storing item/note, original principal (`₹`), tenure (months), annual interest rate (`%`), optional flat monthly EMI (`₹`), optional processing fee (`₹`), start date, and active/completed status.
- **EMI Installment**: A single monthly installment belonging to an EMI Plan, storing installment number (`1..N`), due date, principal amount (`₹`), interest amount (`₹`), fee amount (`₹`), total payable (`₹`), status (`Upcoming` or `Paid`), paid date, and optional paying liquid account.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can convert an existing credit/pay-later transaction or log a new EMI purchase in under 15 seconds with exact two-decimal `₹` principal summation across all installments.
- **SC-002**: 100% of EMI-converted purchases avoid double-counting in expense outflows and accurately block `Remaining EMI Principal` against `Credit Limit`.
- **SC-003**: Paying an EMI installment restores `Available Credit` by the exact principal amount and deducts the exact total payable from the chosen bank/wallet account with zero rounding drift.
- **SC-004**: 100% of pre-existing transactions, balances, and credit limits remain intact and unaltered.

## Assumptions

- **Amortization & Rounding**: When `Interest Rate % p.a. > 0` and no flat monthly EMI is provided, standard reducing-balance monthly EMI amortization is used; when `Flat Monthly EMI` is provided, monthly interest is `(Flat Monthly EMI * Tenure - Principal) / Tenure` (minimum `0`); when `Interest Rate = 0%`, No-Cost EMI divides principal evenly across `N` months. In all cases, the final installment adjusts by any 1–2 paisa rounding difference so total principal equals the exact original amount.
- **Processing Fee**: When a non-zero `Processing Fee` is entered, it is attached to the first installment's total payable (and tracked separately as a fee/interest cost) so it is deducted from the paying bank account on first payment without reducing principal.
- **Interest & Fee Tracking**: Interest and processing fee amounts on paid installments are recorded separately on the installment/plan and reflected in bank account outflows without reducing the credit card's principal balance.
