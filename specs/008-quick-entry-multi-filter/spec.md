# Feature Specification: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Feature Branch**: `008-quick-entry-multi-filter`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Redesign the Expense Tracker transaction entry and filtering UI in React (.jsx) and Tailwind CSS so adding daily records takes only a few seconds and multiple filters can be combined simultaneously with instant visual feedback.

Functional Requirements:
1. Quick-Entry UI (Sticky Quick-Add Bar + Slide-Over Drawer):
   - Provide an always-accessible Quick-Add Transaction bar at the top of the main view (and a floating "+ Add Entry" button on mobile) featuring: Expense/Income segmented toggle, large Amount (₹) input with quick-increment chips (+50, +100, +500), Date picker defaulting to today with "Today" and "Yesterday" quick pills, searchable/grouped "For What" category dropdown (with inline "+ New Category"), grouped Payment Account dropdown (Bank/Wallet/Gift Card vs. Credit Card/Pay Later showing live available balance or remaining limit), optional Note input, and a "Save & Add Another" option for rapid batch entry.
   - Support keyboard shortcuts (pressing Enter submits the form; pressing "N" outside inputs focuses the Amount field).
2. Simultaneous Multi-Filter Bar & Active Filter Chips:
   - Allow combining multiple filters at the exact same time:
     * Multi-select Payment Accounts (e.g., check both "SBI Bank Account" and "ICICI Credit Card" together)
     * Multi-select "For What" Categories (searchable multi-select dropdown)
     * Entry Type toggle (All / Expense / Income / EMI)
     * Date Presets ("Today", "Yesterday", "Last 7 Days", "This Month", "Last Month", "This Year") plus custom From Date & To Date pickers
     * Amount Range filter (Min ₹ and Max ₹)
     * Debounced keyword search across Notes, Category, and Account names
   - Display active filters as removable pill chips (e.g., "Account: SBI Bank Account ×", "Category: Food, Fuel ×", "Min: ₹500 ×") with a one-click "Clear All Filters" button and live filtered totals (Filtered Count, Filtered Outflows, Filtered Inflows, Filtered Net).
3. URL Query Sync & Mobile Responsiveness:
   - Sync active multi-filter selections to URL query parameters so refreshing the page or switching tabs preserves the applied filters, and collapse the filter bar cleanly into a collapsible drawer on mobile screens."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Rapid Quick-Add Transaction Bar & Batch Entry (Priority: P1)

An authenticated user on the main dashboard can log daily expenses or income in seconds using an always-accessible **Quick-Add Transaction** bar at the top of the ledger view (or a floating `+ Add Entry` button and slide-over drawer on mobile screens). The entry experience includes an `Expense / Income` segmented toggle, a prominent `Amount (₹)` field with `+50`, `+100`, `+500` quick-increment chips, a Date picker defaulting to today with `Today` and `Yesterday` quick pills, a searchable `For What` category selector with inline `+ New Category`, a grouped Payment Account selector (`Bank / Wallet / Gift Card` vs. `Credit Card / Pay Later` showing each account's live available balance or remaining limit), an optional Note field, a `Save & Add Another` option for rapid batch entry, and keyboard shortcuts (`N` outside inputs focuses Amount; `Enter` submits).

**Why this priority**: Reducing daily transaction logging friction from a multi-click modal workflow to a 3–5 second quick-entry flow is the primary usability upgrade.

**Independent Test**: Can be fully tested by pressing `N` to focus the Amount field, clicking `+100` and `+50`, picking a category and account, pressing `Enter` (or using `Save & Add Another`), and verifying the transaction saves, the ledger and account balances update immediately, and the form resets cleanly for the next entry.

**Acceptance Scenarios**:

1. **Given** an authenticated user is viewing the main ledger, **When** they press `N` outside any text input, **Then** the Quick-Add `Amount (₹)` input receives focus immediately.
2. **Given** the user enters or increments an amount with `+50` / `+100` / `+500` chips, selects `Today` or `Yesterday`, picks a category and account (seeing live balance or remaining limit alongside the account), and clicks `Save & Add Another`, **When** the transaction is saved, **Then** the entry appears in the ledger, account balances update immediately, and the Amount and Note fields clear while keeping the form ready for the next entry.
3. **Given** the user opens the Payment Account selector in Quick-Add or the slide-over drawer, **When** viewing options, **Then** accounts are grouped into `Bank / Wallet / Gift Card` and `Credit Card / Pay Later` with each account's live `Current Balance` or `Available Credit` displayed in `₹`.
4. **Given** the user is on a mobile viewport, **When** they tap the floating `+ Add Entry` button, **Then** a slide-over entry drawer opens with the same quick-entry controls.

---

### User Story 2 - Simultaneous Multi-Filter Bar, Active Chips & Live Totals (Priority: P1)

An authenticated user can combine multiple filters simultaneously—multi-select Payment Accounts, searchable multi-select `For What` Categories, Entry Type (`All`, `Expense`, `Income`, `EMI`), Date Presets (`Today`, `Yesterday`, `Last 7 Days`, `This Month`, `Last Month`, `This Year`) or custom `From Date` & `To Date`, Amount Range (`Min ₹` and `Max ₹`), and debounced keyword search across Notes, Category, and Account names. Every active filter is shown as a removable pill chip alongside a one-click `Clear All Filters` button and live filtered summary totals (`Filtered Count`, `Filtered Outflows`, `Filtered Inflows`, `Filtered Net`).

**Why this priority**: Real-world expense analysis requires slicing data across multiple accounts, categories, amount bands, and date windows at once with immediate feedback.

**Independent Test**: Can be fully tested by selecting two Payment Accounts (`SBI Bank Account` and `ICICI Credit Card`), two Categories (`Food` and `Fuel`), a `Min ₹` amount, and `This Month` preset simultaneously, verifying matching transactions, removable pill chips, live `Filtered Count` / `Outflows` / `Inflows` / `Net` totals, and `Clear All Filters`.

**Acceptance Scenarios**:

1. **Given** a user selects both `SBI Bank Account` and `ICICI Credit Card` in the Payment Accounts multi-select AND `Food` in Categories AND `Min: ₹500`, **When** the filters apply, **Then** only transactions matching `(SBI Bank Account OR ICICI Credit Card) AND Food AND Amount >= ₹500.00` are displayed.
2. **Given** multiple filters are active, **When** the user views the filter summary strip, **Then** each active filter appears as a removable pill chip (e.g., `Account: SBI Bank Account ×`, `Category: Food, Fuel ×`, `Min: ₹500 ×`) and clicking `×` removes only that filter while updating results and live totals (`Filtered Count`, `Filtered Outflows`, `Filtered Inflows`, `Filtered Net`).
3. **Given** the user selects `EMI` in the Entry Type toggle, **When** results load, **Then** only EMI-converted transactions are displayed.
4. **Given** the user types a keyword in the search box, **When** typing pauses briefly, **Then** transactions matching the keyword in Notes, Category name, or Payment Account name are filtered automatically.

---

### User Story 3 - URL Query Synchronization & Mobile Filter Drawer (Priority: P2)

Active multi-filter selections are synchronized to the page URL query parameters so refreshing the browser or switching between Ledger and Analytics tabs preserves the applied filters. On mobile screens, the multi-filter bar collapses cleanly into a toggleable filter drawer showing an active-filter badge count.

**Why this priority**: Preserving filter state across refreshes and keeping mobile screens uncluttered ensures consistent usability across devices.

**Independent Test**: Can be fully tested by applying multi-select account, category, and date preset filters, refreshing the page, confirming the exact same filters and filtered results remain active from the URL, and resizing to a mobile viewport to verify the collapsible filter drawer.

**Acceptance Scenarios**:

1. **Given** a user applies multi-account, category, entry type, and date filters, **When** they refresh the page, **Then** the URL query parameters restore all active filters, pill chips, and matching transactions automatically.
2. **Given** a user is on a mobile screen, **When** they view the ledger, **Then** the multi-filter controls are tucked inside a collapsible `Filters` drawer button showing the active filter count.

---

### Edge Cases

- What happens if a user enters `Min ₹ > Max ₹` or `From Date > To Date`? The system displays a clear inline validation message without crashing or sending invalid range queries.
- What happens if a user presses `N` while typing inside a Note, Search, or modal input field? The keyboard shortcut MUST NOT steal focus while the user is typing inside any input, textarea, or select element.
- What happens when a user has historical transactions with legacy payment ways (e.g., `GPay UPI`, `Salary`)? Those legacy payment ways remain selectable in the Payment Account / Way multi-filter dropdown so historical records remain filterable.
- What happens when `Save & Add Another` is used on an Expense or Income? Account balance cards and summary totals refresh immediately after each saved item while preserving the selected Date, Category, and Account (clearing Amount and Note) for rapid consecutive entry.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide an always-accessible **Quick-Add Transaction** bar at the top of the main view (and a floating `+ Add Entry` button opening a slide-over drawer on mobile) containing: `Expense / Income` segmented toggle, `Amount (₹)` input with `+50`, `+100`, `+500` quick-increment chips, Date picker defaulting to today with `Today` and `Yesterday` quick pills, searchable `For What` category selector with inline `+ New Category`, grouped Payment Account selector (`Bank / Wallet / Gift Card` vs. `Credit Card / Pay Later`) displaying live available balance or remaining limit, optional Note input, and `Save` / `Save & Add Another` actions.
- **FR-002**: System MUST support keyboard shortcuts on the Quick-Add bar: pressing `Enter` inside the form submits the transaction, and pressing `N` outside any input/textarea/select focuses the `Amount (₹)` field.
- **FR-003**: System MUST support simultaneous multi-criteria filtering across:
  - Multi-select Payment Accounts / Ways (matching any selected account)
  - Searchable multi-select `For What` Categories (matching any selected category)
  - Entry Type toggle (`All`, `Expense`, `Income`, `EMI`)
  - Date Presets (`Today`, `Yesterday`, `Last 7 Days`, `This Month`, `Last Month`, `This Year`) plus custom `From Date` and `To Date`
  - Amount Range (`Min ₹` and `Max ₹`)
  - Debounced keyword search across Notes, Category name, and Payment Account / Way name
- **FR-004**: System MUST display active filters as removable pill chips with a `Clear All Filters` action, and display live filtered totals (`Filtered Count`, `Filtered Outflows`, `Filtered Inflows`, `Filtered Net`) formatted in `INR` (`₹`) with exact two-decimal precision.
- **FR-005**: System MUST synchronize active filter state to URL query parameters so page refreshes preserve applied filters, and MUST collapse the filter controls into a toggleable drawer on mobile viewports.
- **FR-006**: System MUST preserve 100% of existing historical transactions, custom payment ways, and per-user data isolation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can log a transaction via the Quick-Add bar (using `N`, quick-increment chips, and `Enter` or `Save & Add Another`) in under 5 seconds.
- **SC-002**: Combining 3 or more simultaneous filters (e.g., multiple accounts + multiple categories + amount range + date preset) updates the ledger, active chips, and live totals accurately in under 1 second.
- **SC-003**: 100% of active filter selections survive a browser page refresh via URL query synchronization.
- **SC-004**: Quick-Add drawer and collapsible Filter drawer operate cleanly on mobile viewports (`< 640px`) with zero horizontal overflow.

## Assumptions

- **Existing Edit Modal**: Editing an existing transaction continues to open the existing Edit modal (or slide-over drawer) with all fields pre-populated, including legacy payment ways.
- **Debounced Search**: Keyword search debounces input by approximately `300ms` so rapid typing does not trigger excessive requests.
- **Amount Range Precision**: `Min ₹` and `Max ₹` filters compare against exact two-decimal `₹` transaction amounts.
