# Feature Specification: Accounts & Balances System

**Feature Branch**: `006-accounts-and-balances`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Upgrade the Expense Tracker with a dedicated Accounts & Balances system so each bank account, wallet, gift card, credit card, and pay-later account displays its live balance or remaining credit limit separately, while preserving all 183 existing transactions without data loss.

Functional Requirements:
1. Pre-Configured & Custom Accounts: Support separate tracking for "SBI Bank Account", "Kotak Bank Account", "Amazon Pay Wallet", "Amazon Gift Card", "ICICI Credit Card", "Amazon Pay Later", and "Flipkart Pay Later", plus an "+ Add Account / Payment Method" option where the user chooses Account Type ("Bank / Wallet / Gift Card" vs. "Credit Card / Pay Later").
2. Opening Balance & Credit Limit Setup:
   - For Bank, Wallet, and Gift Card accounts, allow setting and editing an Opening Balance (₹) and compute Current Balance = Opening Balance + Total Inflows − Total Outflows for that account.
   - For Credit Cards and Pay Later accounts ("ICICI Credit Card", "Amazon Pay Later", "Flipkart Pay Later"), prompt the user to set a Credit Limit (₹) and display Used Amount (Expenses minus Bill Repayments), Available Credit (Credit Limit − Used Amount), and a visual limit-utilization progress bar.
3. Account Balance Cards Dashboard: Display a dedicated Accounts & Balances section at the top of the dashboard showing individual balance cards for each bank/wallet/gift card and credit-limit cards for each credit card/pay-later account, plus Total Liquid Cash and Total Credit Dues.
4. Transaction & Bill Payment Linking: When adding an expense or income, selecting an account automatically updates that account's balance or available credit. Support recording credit card / pay-later bill repayments (e.g., paying off Amazon Pay Later or ICICI Credit Card) so available credit restores accurately.
5. Backward Compatibility with Existing Data: Keep all existing historical transactions intact and automatically map matching historical payment_way entries (such as "Amazon Pay Later", "Amazon Pay Wallet", "Amazon Pay Gift Card") to their corresponding accounts without deleting or altering existing rows."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Accounts & Balances Dashboard with Opening Balances & Credit Limits (Priority: P1)

An authenticated user opening the dashboard sees a dedicated **Accounts & Balances** section at the top displaying individual cards for their 4 liquid accounts (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Gift Card`) and 3 credit/pay-later accounts (`ICICI Credit Card`, `Amazon Pay Later`, `Flipkart Pay Later`), along with summary totals for **Total Liquid Cash** and **Total Credit Dues**. Users can set or edit the Opening Balance (`₹`) on any bank, wallet, or gift card account, and set or edit the Credit Limit (`₹`) on any credit card or pay-later account.

**Why this priority**: Giving the user immediate visibility into each account's live balance, remaining credit limit, total liquid cash, and total credit dues is the core value of this upgrade.

**Independent Test**: Can be fully tested by opening the dashboard, setting an Opening Balance on `SBI Bank Account` and a Credit Limit on `ICICI Credit Card`, and verifying each account card, Total Liquid Cash, Total Credit Dues, and the credit utilization progress bar calculate accurately in `₹`.

**Acceptance Scenarios**:

1. **Given** an authenticated user opens the dashboard, **When** the Accounts & Balances section loads, **Then** individual cards appear for all 4 liquid accounts (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Gift Card`) and all 3 credit/pay-later accounts (`ICICI Credit Card`, `Amazon Pay Later`, `Flipkart Pay Later`), plus `Total Liquid Cash` and `Total Credit Dues` summary metrics.
2. **Given** a liquid account (e.g., `SBI Bank Account`), **When** the user sets or edits its Opening Balance to `₹25,000.00`, **Then** its `Current Balance` immediately reflects `Opening Balance + Total Inflows − Total Outflows` for that account, and `Total Liquid Cash` updates accordingly.
3. **Given** a credit or pay-later account (e.g., `ICICI Credit Card`), **When** its Credit Limit is not yet configured, **Then** the card prompts the user to set a Credit Limit (`₹`); once set (e.g., `₹50,000.00`), the card displays `Used Amount`, `Available Credit` (`Credit Limit − Used Amount`), and a visual limit-utilization progress bar.

---

### User Story 2 - Transaction & Bill Repayment Linking (Priority: P1)

When an authenticated user logs an expense, income, or credit/pay-later bill repayment, the affected account's balance or available credit updates automatically. Recording a bill repayment for a credit card or pay-later account (such as paying off `Amazon Pay Later` or `ICICI Credit Card`, optionally funded from a bank/wallet account like `SBI Bank Account`) reduces the credit account's `Used Amount`, restores its `Available Credit`, and—when a funding liquid account is chosen—deducts the repayment amount from that liquid account's `Current Balance`.

**Why this priority**: Live account balances and credit limits are only accurate if everyday expenses, inflows, and bill repayments update them automatically.

**Independent Test**: Can be fully tested by logging an expense on `ICICI Credit Card`, confirming `Used Amount` increases and `Available Credit` decreases, then recording a bill repayment for `ICICI Credit Card` funded from `SBI Bank Account`, and verifying `ICICI Credit Card` available credit restores and `SBI Bank Account` balance decreases by the exact `₹` amount.

**Acceptance Scenarios**:

1. **Given** a user logs an expense of `₹1,200.00` using `SBI Bank Account`, **When** the transaction is saved, **Then** `SBI Bank Account` `Current Balance` decreases by `₹1,200.00`.
2. **Given** a user logs an income of `₹5,000.00` into `Kotak Bank Account`, **When** the transaction is saved, **Then** `Kotak Bank Account` `Current Balance` increases by `₹5,000.00`.
3. **Given** `Amazon Pay Later` has a Credit Limit of `₹20,000.00` and `₹3,500.00` in expenses (`Used Amount = ₹3,500.00`, `Available Credit = ₹16,500.00`), **When** the user records a bill repayment of `₹3,500.00` for `Amazon Pay Later` paid from `SBI Bank Account`, **Then** `Amazon Pay Later` `Used Amount` becomes `₹0.00`, `Available Credit` restores to `₹20,000.00`, `Total Credit Dues` decreases by `₹3,500.00`, and `SBI Bank Account` `Current Balance` decreases by `₹3,500.00`.

---

### User Story 3 - Custom Account Creation (+ Add Account / Payment Method) (Priority: P2)

An authenticated user can add new custom accounts or payment methods via `+ Add Account / Payment Method`, choosing the Account Type (`Bank / Wallet / Gift Card` or `Credit Card / Pay Later`) and an initial Opening Balance or Credit Limit (`₹`). New custom accounts appear as their own cards in the Accounts & Balances section and are immediately selectable in transaction and bill-repayment forms.

**Why this priority**: Users often add new bank accounts, wallets, or credit cards over time and need the same live balance or credit-limit tracking for them.

**Independent Test**: Can be fully tested by clicking `+ Add Account / Payment Method`, creating a new `Credit Card / Pay Later` account (e.g., `HDFC Credit Card`) with a `₹1,00,000.00` limit, confirming its card appears on the dashboard, and logging a transaction with it.

**Acceptance Scenarios**:

1. **Given** an authenticated user clicks `+ Add Account / Payment Method`, **When** they enter a unique name (up to 50 characters), choose `Bank / Wallet / Gift Card` or `Credit Card / Pay Later`, and optionally enter an Opening Balance or Credit Limit (`₹`), **Then** the account is saved privately to their profile and immediately displayed in the Accounts & Balances section.
2. **Given** a user attempts to create an account with a duplicate name (case-insensitive against their existing accounts), an empty name, a name exceeding 50 characters, or a negative Opening Balance / Credit Limit, **When** they submit, **Then** the system rejects the submission with a clear validation error.

---

### User Story 4 - Non-Destructive Historical Data Mapping (Priority: P1)

All existing historical transactions (including all 183+ existing records) remain 100% intact in storage without deleting or modifying historical rows. Existing transactions whose payment method matches a pre-configured account—including exact matches (`Amazon Pay Later`, `Amazon Pay Wallet`, `ICICI Credit Card`, `Flipkart Pay Later`, `SBI Bank Account`, `Kotak Bank Account`, `Amazon Gift Card`) and legacy alias `Amazon Pay Gift Card` mapped to `Amazon Gift Card`—are automatically included in that account's balance or credit usage calculation.

**Why this priority**: Preserving multi-year ledger integrity while making historical balances accurate out of the box is essential for existing users.

**Independent Test**: Can be fully tested with an account containing pre-existing historical transactions using `Amazon Pay Later`, `Amazon Pay Wallet`, and `Amazon Pay Gift Card`, verifying 100% of historical rows remain unaltered while `Amazon Pay Later` used amount, `Amazon Pay Wallet` balance, and `Amazon Gift Card` balance reflect those historical entries.

**Acceptance Scenarios**:

1. **Given** a user has existing historical transactions with payment methods `Amazon Pay Wallet`, `Amazon Pay Later`, and `Amazon Pay Gift Card`, **When** the Accounts & Balances dashboard loads, **Then** all historical rows remain intact and unaltered, while `Amazon Pay Wallet` includes the `Amazon Pay Wallet` entries, `Amazon Pay Later` includes the `Amazon Pay Later` entries, and `Amazon Gift Card` includes both `Amazon Gift Card` and legacy `Amazon Pay Gift Card` entries.
2. **Given** a user has legacy transactions with unmapped payment methods (such as `GPay UPI` or `ATM`), **When** the Accounts & Balances dashboard loads, **Then** those transactions remain intact in the ledger, filters, and analytics without causing errors or distorting the 7 pre-configured account balances.

---

### Edge Cases

- What happens if a credit card's `Used Amount` exceeds its configured `Credit Limit` (e.g., due to historical expenses before a limit was set)? `Available Credit` displays the exact negative or zero-clamped difference clearly (with exact `₹` amount) and the utilization progress bar caps visually at 100% with an over-limit warning state.
- What happens if a user records a bill repayment for a credit card that exceeds its current `Used Amount` (overpayment)? `Used Amount` can go negative (credit surplus) or clamp/display accurately as `Expenses − Repayments`, and `Total Credit Dues` sums only positive outstanding dues (`max(0, Used Amount)`) across credit accounts so a surplus on one card does not mask dues on another.
- What happens if a liquid account's `Total Outflows` exceed `Opening Balance + Total Inflows` (e.g., before the user enters their Opening Balance)? `Current Balance` accurately computes and displays the negative `₹` balance (`Opening Balance + Inflows − Outflows`) without blocking transactions, prompting the user to set/update their Opening Balance.
- What happens if a user enters a negative Opening Balance or negative Credit Limit? The system rejects negative Opening Balances and negative Credit Limits with a clear validation error.
- What happens if User A creates a custom account `HDFC Credit Card` or sets an Opening Balance on `SBI Bank Account`? All account balances, credit limits, and custom accounts are strictly isolated per user and never visible to User B.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide 7 pre-configured accounts per user: 4 liquid accounts (`SBI Bank Account`, `Kotak Bank Account`, `Amazon Pay Wallet`, `Amazon Gift Card`) of type `Bank / Wallet / Gift Card`, and 3 credit/pay-later accounts (`ICICI Credit Card`, `Amazon Pay Later`, `Flipkart Pay Later`) of type `Credit Card / Pay Later`.
- **FR-002**: System MUST allow authenticated users to create custom accounts via `+ Add Account / Payment Method` by specifying a unique per-user name (trimmed, non-empty, up to 50 characters), choosing Account Type (`Bank / Wallet / Gift Card` or `Credit Card / Pay Later`), and optionally setting an initial Opening Balance or Credit Limit (`₹`, non-negative).
- **FR-003**: System MUST allow users to set and edit the Opening Balance (`₹`, non-negative, two-decimal precision) for any `Bank / Wallet / Gift Card` account, and compute `Current Balance = Opening Balance + Total Inflows − Total Outflows` for that account.
- **FR-004**: System MUST allow users to set and edit the Credit Limit (`₹`, non-negative, two-decimal precision) for any `Credit Card / Pay Later` account, prompt the user when no Credit Limit is set, and compute `Used Amount = Total Expenses − Total Bill Repayments` and `Available Credit = Credit Limit − Used Amount`.
- **FR-005**: System MUST display a dedicated **Accounts & Balances** section at the top of the dashboard containing:
  - Summary totals for **Total Liquid Cash** (sum of `Current Balance` across all `Bank / Wallet / Gift Card` accounts) and **Total Credit Dues** (sum of outstanding `Used Amount` across all `Credit Card / Pay Later` accounts), formatted in `INR` (`₹`).
  - Individual cards for each `Bank / Wallet / Gift Card` account showing Opening Balance and live Current Balance.
  - Individual cards for each `Credit Card / Pay Later` account showing Credit Limit, Used Amount, Available Credit, and a visual limit-utilization progress bar.
- **FR-006**: System MUST automatically link expenses and income transactions to their corresponding account so saving, editing, or deleting a transaction updates the account's `Current Balance` or `Used Amount` / `Available Credit` immediately.
- **FR-007**: System MUST support recording bill repayments for any `Credit Card / Pay Later` account (with optional selection of a source `Bank / Wallet / Gift Card` account), reducing the credit account's `Used Amount` (restoring `Available Credit`) and deducting the repayment from the source liquid account's `Current Balance` when specified.
- **FR-008**: System MUST preserve 100% of existing historical transactions without deleting or altering existing rows, and MUST automatically map matching historical payment ways—including `Amazon Pay Wallet`, `Amazon Pay Later`, `ICICI Credit Card`, `Flipkart Pay Later`, `SBI Bank Account`, `Kotak Bank Account`, `Amazon Gift Card`, and legacy `Amazon Pay Gift Card` (mapped to `Amazon Gift Card`)—to their corresponding accounts in balance and credit calculations.
- **FR-009**: System MUST enforce strict per-user isolation across all accounts, opening balances, credit limits, bill repayments, and balance/credit aggregations.

### Key Entities

- **Account**: A user-scoped financial account with a unique per-user name (up to 50 characters), an account type (`Bank / Wallet / Gift Card` or `Credit Card / Pay Later`), an `Opening Balance` (for liquid accounts, `₹` two-decimal precision) or `Credit Limit` (for credit/pay-later accounts, `₹` two-decimal precision), and a flag indicating whether it is a pre-configured default account.
- **Bill Repayment**: A recorded payment toward a `Credit Card / Pay Later` account with an exact positive `₹` amount, repayment date, target credit account, optional source `Bank / Wallet / Gift Card` account, and optional note.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of existing historical transactions (including all 183+ records) remain intact and unaltered while matching historical entries (`Amazon Pay Wallet`, `Amazon Pay Later`, `Amazon Pay Gift Card`) are reflected accurately in their corresponding account cards.
- **SC-002**: Users can set or update an Opening Balance or Credit Limit and see updated `Current Balance`, `Available Credit`, `Total Liquid Cash`, and `Total Credit Dues` in `₹` within 1 second.
- **SC-003**: 100% of expenses, inflows, and bill repayments update affected liquid balances and credit limits with exact two-decimal `₹` precision and zero rounding drift.
- **SC-004**: Users can record a credit/pay-later bill repayment (with or without a funding liquid account) and observe `Available Credit` restore by the exact repayment amount.

## Assumptions

- **Legacy Unmapped Payment Ways**: Historical transactions with payment methods that do not correspond to one of the 7 pre-configured accounts (such as `GPay UPI`, `ATM`, `Debit Card`, `Salary`, `Send by Brother`) remain intact in the ledger, filters, exports, and analytics, and are not attributed to the 7 pre-configured accounts unless the user creates a matching custom account.
- **Legacy Gift Card Alias**: Historical transactions recorded under `Amazon Pay Gift Card` are automatically included in `Amazon Gift Card` balance calculations without modifying the stored historical records.
- **Total Credit Dues Calculation**: `Total Credit Dues` sums positive outstanding `Used Amount` (`max(0, Used Amount)`) across all `Credit Card / Pay Later` accounts so a credit surplus on one card does not understate dues on another.
