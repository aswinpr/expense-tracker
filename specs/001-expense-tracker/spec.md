# Feature Specification: Multi-Year Personal Expense Tracker

**Feature Branch**: `001-expense-tracker`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Build an Expense Tracker web application where authenticated users can manually log daily expenses and view them across multiple years with flexible filters.

Functional Requirements:
1. User Accounts & Multi-Year Storage: Users register and log in so each user's records are private, isolated, and permanently stored in the database for use across current and future years.
2. Manual Expense Entry: Users add an entry by selecting:
   - Amount (in ₹)
   - Date (calendar date picker, defaulting to today)
   - For What (dropdown menu of expense categories such as Food, Fuel, Groceries, Bills & Recharge, Shopping, Travel, Medical, Subscriptions, Family, Other, plus ability to add custom options)
   - Payment Way (dropdown menu containing exact options: \"GPay UPI\", \"GPay Rewards\", \"Amazon Pay UPI\", \"Amazon Pay Later\", \"Amazon Pay Wallet\", \"Amazon Pay Gift Card\", \"Debit Card\", \"ATM\", \"ICICI Credit Card\", \"Send by Brother\", \"Salary\")
   - Optional Note
3. Daily View & Aggregations: Display entries grouped day-by-day with each day's total, alongside monthly and yearly summary totals broken down by outflows vs. inflows (such as Salary and Send by Brother) and credit usage (ICICI Credit Card, Amazon Pay Later).
4. Multi-Filter View: Filter the expense list simultaneously by specific date, date range (start date to end date), month/year, Payment Way dropdown, \"For What\" dropdown, and text search in notes.
5. Edit, Delete & Export: Users can edit or delete existing entries and export filtered or full yearly records as CSV."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Private Account Registration & Multi-Year Login (Priority: P1)

A user creates a personal account and logs in so their financial entries remain private, isolated from other users, and available across current and future years.

**Why this priority**: Without user authentication and private data isolation, personal financial records cannot be securely stored or separated across users.

**Independent Test**: Can be fully tested by registering two separate user accounts, logging in as each user, creating an entry under User A, and verifying User B cannot see or modify User A's entry, and that User A's entry remains visible after logging out and back in.

**Acceptance Scenarios**:

1. **Given** a new visitor on the registration page, **When** they submit valid registration details, **Then** a new account is created and they can access their private expense workspace.
2. **Given** a registered user on the login page, **When** they enter valid credentials, **Then** they are authenticated and shown only their own historical and current-year records.
3. **Given** an unauthenticated visitor or a user attempting to access another user's record, **When** they request expense data, **Then** access is denied.

---

### User Story 2 - Manual Daily Expense & Inflow Entry (Priority: P1)

An authenticated user logs a daily financial transaction by entering an amount in Indian Rupees (`₹`), picking a date (defaulting to today), choosing a "For What" category (or adding a custom category), selecting a "Payment Way" from the fixed list, and optionally adding a note.

**Why this priority**: Recording transactions is the core value of the application; without entry creation and strict field validation, no ledger or reporting can exist.

**Independent Test**: Can be fully tested by logging in, opening the entry form, verifying today's date is pre-selected, submitting a valid entry with an amount in `₹`, a category, a payment way, and a note, and confirming the saved entry appears immediately with exact two-decimal `₹` formatting.

**Acceptance Scenarios**:

1. **Given** an authenticated user on the expense entry form, **When** the form opens, **Then** the date picker defaults to today's date, the "For What" dropdown lists the 10 standard categories (`Food`, `Fuel`, `Groceries`, `Bills & Recharge`, `Shopping`, `Travel`, `Medical`, `Subscriptions`, `Family`, `Other`) plus any user-created custom categories, and the "Payment Way" dropdown lists the exact 11 allowed options (`GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`, `Send by Brother`, `Salary`).
2. **Given** an authenticated user enters a valid positive amount (with up to two decimal places), selects a category and payment way, and submits, **When** the entry is saved, **Then** it is stored permanently with exact two-decimal precision and displayed formatted in `₹`.
3. **Given** an authenticated user needs a category not in the default list, **When** they add a custom "For What" category (e.g., `Gifts`), **Then** the custom category is saved to their personal category list, appears in their "For What" dropdown for this and future entries, and does not appear for other users.
4. **Given** a user submits an invalid amount (zero, negative, non-numeric, or exceeding precision), an empty category, or an unrecognized payment way, **When** they attempt to save, **Then** the system rejects the submission and displays a clear validation error.

---

### User Story 3 - Daily Grouped Ledger & Monthly/Yearly Summaries (Priority: P2)

An authenticated user views their transactions grouped day-by-day with daily totals, alongside monthly and yearly summary totals showing outflows, inflows, and credit usage.

**Why this priority**: Grouping entries by day and summarizing monthly/yearly outflows, inflows, and credit usage turns raw logs into actionable financial insight across years.

**Independent Test**: Can be fully tested by adding multiple entries across different dates, months, and years—including outflows (e.g., `GPay UPI`, `Debit Card`), inflows (`Salary`, `Send by Brother`), and credit usage (`ICICI Credit Card`, `Amazon Pay Later`)—and verifying daily, monthly, and yearly totals match exact arithmetic sums.

**Acceptance Scenarios**:

1. **Given** an authenticated user with entries across multiple dates, **When** they view the ledger, **Then** entries are grouped by calendar date (most recent first) with each day's exact total displayed in `₹`.
2. **Given** entries in a selected month and year containing both outflows and inflows (`Salary`, `Send by Brother`), **When** the user views the monthly and yearly summaries, **Then** total inflows, total outflows, and net balance are accurately computed to exact two-decimal precision in `₹`.
3. **Given** entries paid via `ICICI Credit Card` or `Amazon Pay Later`, **When** the user views the monthly and yearly summaries, **Then** credit usage is reported separately alongside outflows and inflows so the user can track credit spending.

---

### User Story 4 - Multi-Filter Search Across Years (Priority: P2)

An authenticated user narrows down their multi-year expense list by combining filters simultaneously: specific date, date range (start date to end date), month/year, Payment Way, "For What" category, and text search within notes.

**Why this priority**: Over multiple years, hundreds or thousands of entries accumulate; simultaneous multi-criteria filtering is essential to find specific transactions or analyze spending subsets.

**Independent Test**: Can be fully tested by seeding entries across multiple years, categories, payment ways, and notes, applying multiple filters at once (e.g., year + payment way + note keyword), and verifying only matching entries and updated totals are shown.

**Acceptance Scenarios**:

1. **Given** an authenticated user with multi-year entries, **When** they select a specific date or a start-to-end date range, **Then** only entries within that date or inclusive range are displayed.
2. **Given** an authenticated user selects a month/year, a Payment Way option, a "For What" category, and enters a keyword in the note search, **When** the filters are applied simultaneously, **Then** only entries matching all active criteria are displayed and summary/daily totals reflect the filtered results.
3. **Given** active filters produce no matching entries, **When** the list updates, **Then** a clear empty-state message is shown with an option to clear filters.

---

### User Story 5 - Edit, Delete & CSV Export (Priority: P3)

An authenticated user updates or removes existing entries when corrections are needed, and exports either the currently filtered view or a full year's records as a CSV file.

**Why this priority**: Mistakes happen during manual entry, and CSV export provides portable backup and spreadsheet analysis for multi-year personal records.

**Independent Test**: Can be fully tested by editing an entry's amount/note, deleting another entry (with confirmation), and downloading CSV exports for both a filtered view and a full year, then verifying the CSV contents match the expected records.

**Acceptance Scenarios**:

1. **Given** an existing entry owned by the user, **When** the user edits its amount, date, category, payment way, or note and saves, **Then** the updated entry persists and daily, monthly, and yearly totals recalculate immediately.
2. **Given** an existing entry owned by the user, **When** the user chooses to delete it and confirms, **Then** the entry is permanently removed and totals recalculate immediately.
3. **Given** an authenticated user viewing either filtered results or a full year's records, **When** they trigger CSV export, **Then** a valid CSV file downloads containing Date, Amount (in `₹`/decimal), For What, Payment Way, Flow Type (Outflow/Inflow), and Note for the selected scope.

---

### Edge Cases

- What happens when a user enters an amount with more than 2 decimal places (e.g., `12.345`) or a negative/zero amount? The system MUST reject the entry with a clear validation message rather than silently rounding or accepting invalid values.
- What happens when a user enters a very large amount (up to 10 integer digits + 2 decimal places, i.e., `9999999999.99`)? The system MUST store and display it accurately without overflow or rounding loss.
- What happens when a user attempts to add a custom "For What" category that matches an existing default or custom category (case-insensitive or with leading/trailing whitespace)? The system MUST normalize whitespace and prevent duplicate categories for that user.
- What happens when a user specifies a date range where the start date is after the end date? The system MUST show a validation error and prevent an invalid query.
- What happens when a user enters a date in a past year or future year? The system MUST accept valid calendar dates across years and include them in the corresponding year's summaries and filters.
- What happens when an authenticated session expires while the user is filling out a form? The system MUST prompt the user to re-authenticate without losing clarity on why the action failed.
- What happens when exporting CSV with no matching entries or notes containing commas, quotes, or newlines? The system MUST properly escape CSV fields and handle empty datasets gracefully (headers only or clear feedback).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow new users to register with unique credentials and existing users to log in and log out securely.
- **FR-002**: System MUST isolate all expense records and custom categories per user so no user can view, create, edit, delete, or export another user's data.
- **FR-003**: System MUST persist all user accounts, custom categories, and transaction records across sessions, restarts, and multiple years.
- **FR-004**: System MUST allow authenticated users to create a transaction entry with:
  - Amount in INR (`₹`) stored with exact `Decimal(12, 2)` precision (strictly positive, greater than `0.00`)
  - Transaction Date via a calendar date picker defaulting to today's date
  - "For What" category selected from a strict dropdown containing the 10 default categories (`Food`, `Fuel`, `Groceries`, `Bills & Recharge`, `Shopping`, `Travel`, `Medical`, `Subscriptions`, `Family`, `Other`) plus any custom categories added by that user
  - "Payment Way" selected from a strict dropdown containing only the exact 11 allowed options: `GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`, `Send by Brother`, `Salary`
  - Optional text Note
- **FR-005**: System MUST allow users to add custom "For What" category options for their own account while rejecting empty or duplicate category names.
- **FR-006**: System MUST validate all categorical fields ("For What" and "Payment Way") strictly against allowed options on both the user interface and server validation layer, rejecting arbitrary unvalidated values.
- **FR-007**: System MUST display all monetary values formatted in Indian Rupees (`₹`) using exact two-decimal precision without floating-point rounding discrepancies.
- **FR-008**: System MUST display transactions grouped day-by-day with each day's computed total.
- **FR-009**: System MUST calculate and display monthly and yearly summary totals broken down into:
  - Total Inflows (entries with Payment Way `Salary` or `Send by Brother`)
  - Total Outflows (entries with any of the remaining 9 Payment Ways: `GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`)
  - Net Balance (Inflows minus Outflows)
  - Credit Usage (subtotal of entries with Payment Way `ICICI Credit Card` or `Amazon Pay Later`)
- **FR-010**: System MUST support simultaneous multi-criteria filtering by specific date, date range (inclusive start date to end date), month/year, Payment Way dropdown, "For What" dropdown, and case-insensitive text search within notes.
- **FR-011**: System MUST allow authenticated users to edit and delete their own existing transaction entries, immediately updating daily, monthly, and yearly summaries.
- **FR-012**: System MUST allow authenticated users to export either the currently filtered transaction list or all records for a selected year as a properly formatted CSV file.

### Key Entities

- **User**: Represents an individual account holder with unique identity credentials; owns private expense entries and custom categories.
- **Category ("For What")**: Represents a classification label for an entry; includes the 10 system-wide defaults plus user-scoped custom categories.
- **Expense Entry**: Represents a single dated financial transaction owned by a User, containing an exact `Decimal(12, 2)` amount in `₹`, transaction date, "For What" category reference, strict "Payment Way" choice, optional note, and timestamps.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can register, log in, and log their first daily expense entry in under 90 seconds.
- **SC-002**: 100% of stored and summarized monetary totals (daily, monthly, yearly, inflow, outflow, and credit usage) match exact two-decimal arithmetic with zero floating-point rounding errors.
- **SC-003**: Combined multi-filter queries across at least 5 years of personal transaction history (5,000+ entries per user) return filtered results and updated summaries in under 1 second.
- **SC-004**: 100% of unauthorized cross-user data access attempts and invalid dropdown/amount submissions are rejected with clear error feedback.
- **SC-005**: Exported CSV files contain 100% of the records matching the active filter or selected year with accurate `₹` amounts, categories, payment ways, and properly escaped notes.

## Assumptions

- **Authentication**: Standard username/email and password registration and login is sufficient for v1; social OAuth or multi-factor authentication is out of scope unless requested later.
- **Inflow vs. Outflow Classification**: `Salary` and `Send by Brother` are treated as inflows; all other 9 payment ways (`GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`) are treated as outflows. Credit usage (`ICICI Credit Card`, `Amazon Pay Later`) is both part of outflows and highlighted as a separate credit-usage metric.
- **Custom Categories**: Users can add custom "For What" categories, which are private to their account; the 11 "Payment Way" options are fixed and cannot be arbitrarily extended by users.
- **Currency**: Single currency (`INR` / `₹`) is used across all entries and summaries.
- **Timezone**: Dates are calendar dates (`YYYY-MM-DD`) representing the user's local transaction date without timezone-shift ambiguity.
