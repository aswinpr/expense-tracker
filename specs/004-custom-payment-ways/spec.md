# Feature Specification: Custom Payment Way Options

**Feature Branch**: `004-custom-payment-ways`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Add support for custom Payment Way options alongside the 11 built-in options (\"GPay UPI\", \"GPay Rewards\", \"Amazon Pay UPI\", \"Amazon Pay Later\", \"Amazon Pay Wallet\", \"Amazon Pay Gift Card\", \"Debit Card\", \"ATM\", \"ICICI Credit Card\", \"Send by Brother\", \"Salary\") so users can create, select, filter, and analyze their own payment methods.

Functional Requirements:
1. Dropdown \"+ Add Custom\" Option: In the Add/Edit Expense form's Payment Way dropdown, display all 11 default options followed by the user's saved custom payment ways and a \"+ Add Custom\" trigger option at the bottom.
2. Inline Custom Payment Way Creation: Selecting \"+ Add Custom\" reveals an inline input field (with optional entry type default: Expense or Income) where typing a new payment way name and saving immediately persists it to the user's account and auto-selects it in the dropdown.
3. Validation & Uniqueness: Prevent duplicate payment way names (case-insensitive) for the same user, trim extra whitespace, and enforce non-empty names up to 50 characters.
4. Filter & Analytics Integration: Custom payment ways automatically appear in the main expense list's Payment Way filter dropdown, CSV exports, and the Analytics & Graphs Payment Way breakdown chart."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Inline Custom Payment Way Creation in Expense Form (Priority: P1)

An authenticated user opening the Add or Edit Expense form sees the 11 built-in Payment Way options followed by their own saved custom payment ways and a `+ Add Custom` option at the bottom. Selecting `+ Add Custom` reveals an inline input (with an optional Expense/Income default toggle) where entering a new payment way name saves it to their account and auto-selects it for the transaction.

**Why this priority**: Enabling users to define and immediately use their own payment methods (e.g., `HDFC Credit Card`, `Cash`, `Freelance Client`) directly in the entry form is the core capability of this feature.

**Independent Test**: Can be fully tested by logging in, opening the Add Expense form, selecting `+ Add Custom` in the Payment Way dropdown, entering a custom name with Expense or Income type, saving it, confirming it is auto-selected and persisted across reloads, and logging an entry with it.

**Acceptance Scenarios**:

1. **Given** an authenticated user on the Add/Edit Expense form, **When** they open the Payment Way dropdown, **Then** all 11 built-in options appear first, followed by their saved custom payment ways, followed by `+ Add Custom` at the bottom.
2. **Given** the user selects `+ Add Custom`, **When** they enter a valid name (e.g., `HDFC Credit Card`) and optionally choose `Expense` (default) or `Income`, and save, **Then** the custom payment way is persisted to their account, auto-selected in the dropdown, and usable for logging transactions.
3. **Given** a user logs a transaction using a custom payment way marked as `Income` (or `Expense`), **When** the transaction is saved, **Then** its flow classification (`Inflow` vs. `Outflow`) reflects that custom payment way's configured entry type.

---

### User Story 2 - Strict Validation & Per-User Isolation (Priority: P1)

A user attempting to create an empty, whitespace-only, over-50-character, or duplicate (case-insensitive against built-in or their own custom options) payment way receives a clear validation error, while custom payment ways remain private to the user who created them.

**Why this priority**: Strict validation and per-user isolation preserve multi-year ledger cleanliness and privacy.

**Independent Test**: Can be fully tested by attempting to create `"  gpay upi  "`, a duplicate custom name in different casing, an empty string, and a 51-character string, verifying all are rejected, and verifying User B cannot see or use User A's custom payment way.

**Acceptance Scenarios**:

1. **Given** an authenticated user creating a custom payment way, **When** they submit a name matching any of the 11 built-in options or any of their own custom payment ways (ignoring leading/trailing whitespace and case), **Then** the submission is rejected with a clear duplicate error.
2. **Given** an authenticated user submitting an empty name or a name longer than 50 characters, **When** they attempt to save, **Then** the submission is rejected.
3. **Given** User A creates a custom payment way `Cash`, **When** User B opens their Payment Way dropdown or attempts to log a transaction with `Cash`, **Then** User B does not see `Cash` and cannot submit an unrecognized payment way.

---

### User Story 3 - Filter, CSV Export & Analytics Integration (Priority: P2)

An authenticated user's custom payment ways automatically appear in the main ledger's Payment Way filter dropdown, are included accurately in CSV exports, and are displayed in the Analytics & Graphs Payment Way breakdown chart and Most Used Payment Way KPI.

**Why this priority**: Custom payment ways must work seamlessly across filtering, reporting, and visual analytics so users get full multi-year value from them.

**Independent Test**: Can be fully tested by logging transactions with a custom payment way, filtering the ledger by that payment way, exporting CSV, and opening the Analytics & Graphs tab to verify the custom payment way appears in the Payment Way chart and KPIs.

**Acceptance Scenarios**:

1. **Given** a user has saved custom payment ways, **When** they open the Payment Way filter dropdown in the Ledger or Analytics view, **Then** all 11 built-in options and their custom payment ways are listed and filterable.
2. **Given** transactions logged with a custom payment way, **When** the user exports CSV or views the Analytics & Graphs Payment Way chart, **Then** the custom payment way's exact `₹` totals, flow type (`Inflow`/`Outflow`), and transaction count appear accurately.

---

### Edge Cases

- What happens when a user enters `"  Cash  "` with extra spaces? Leading and trailing whitespace MUST be trimmed before uniqueness checks and persistence (`"Cash"`).
- What happens if a user selects `+ Add Custom` and then cancels? The inline input MUST close cleanly and revert the dropdown to a valid existing payment way selection.
- What happens if a user tries to log a transaction with an arbitrary payment way string that is neither one of the 11 built-in options nor one of their saved custom payment ways? The system MUST reject the transaction.
- What happens when a user creates a custom payment way with `Income` entry type? Transactions using it MUST count toward `total_inflows` / `Inflow` in summaries, CSV export, and Monthly Cash Flow analytics.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST preserve all 11 built-in Payment Way options (`GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`, `Send by Brother`, `Salary`) for every user.
- **FR-002**: System MUST allow authenticated users to create private custom Payment Way options with a trimmed, non-empty name up to 50 characters and an optional entry type (`Expense` by default, or `Income`).
- **FR-003**: System MUST reject duplicate Payment Way names (case-insensitive comparison against all 11 built-in options and the user's own custom options), empty names, and names exceeding 50 characters.
- **FR-004**: System MUST display all 11 built-in options, followed by the user's saved custom payment ways, followed by a `+ Add Custom` option at the bottom of the Add/Edit Expense form's Payment Way dropdown.
- **FR-005**: Selecting `+ Add Custom` MUST reveal an inline creation input (with optional `Expense` / `Income` selector) that saves the new payment way and auto-selects it in the dropdown without losing other form fields.
- **FR-006**: System MUST validate transaction `payment_way` strictly against the 11 built-in options plus the authenticated user's saved custom payment ways, rejecting any other value.
- **FR-007**: Custom payment ways MUST automatically appear in the Payment Way filter dropdown (Ledger and Analytics), CSV exports (with accurate `Inflow`/`Outflow` Flow Type), daily/monthly/yearly summaries, and Analytics & Graphs Payment Way breakdown & KPIs.

### Key Entities

- **Custom Payment Way**: A user-scoped payment method option with a unique (per-user, case-insensitive) name up to 50 characters, an `entry_type` (`expense` or `income`), and creation timestamp.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a custom Payment Way inline inside the Add/Edit Expense form and log a transaction with it in under 15 seconds.
- **SC-002**: 100% of duplicate, empty, over-50-character, or cross-user custom payment way attempts are rejected with clear validation errors.
- **SC-003**: 100% of transactions using custom payment ways filter, export to CSV, and aggregate in summaries and Analytics charts with exact two-decimal `₹` precision.

## Assumptions

- **Deleting Custom Payment Ways**: Users can list and create custom payment ways in v1 (and optionally delete unused ones if not referenced by transactions, matching custom category behavior).
- **Credit Exposure**: Combined Credit Exposure continues to track `ICICI Credit Card` and `Amazon Pay Later` as defined in the existing specification.
