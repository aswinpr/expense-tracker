# Feature Specification: Modern Fintech Dashboard UI Redesign

**Feature Branch**: `012-fintech-dashboard-ui`

**Created**: 2026-12-17

**Status**: Draft

**Input**: User description: "Redesign the Expense Tracker UI in React (.jsx) and Tailwind CSS using a modern fintech dashboard layout featuring a collapsible dark charcoal/black left sidebar, a crisp light-gray/white main canvas, clean KPI sparkline cards, an interactive area performance chart, a donut allocation chart, and a compact account/metrics panel.

Design & Layout Requirements:
1. Theme & Color System:
   - Sidebar: Deep dark surface (#0B0D0E / #111315), muted gray icons/labels, active item highlighted with a subtle green-tinted pill and emerald green text/accent (#16A34A / #22C55E).
   - Main Canvas: Off-white background (#F8FAFC / #F9FAFB) with pure white cards (#FFFFFF), subtle 1px borders (#E5E7EB), rounded-2xl corners, and soft shadows.
   - Typography: Clean sans-serif (Inter) with tabular numbers (tabular-nums) for all currency (₹) figures.
2. Navigation Shell (Dark Sidebar + Top Bar):
   - Collapsible left sidebar with grouped sections:
     * OVERVIEW: Dashboard, Accounts & Cards, Transactions (with badge count)
     * ACTIVITY: Transfers & Splits, Active EMIs, Auto-Tag Rules
     * INSIGHTS: Analytics, Charts & Reports
     * SYSTEM: Import Statement, Settings, User Profile footer
   - Sticky top header bar with global search input (with ⌘K / Ctrl+K shortcut hint), primary emerald green "+ Add Transaction" CTA button, "+ Import" button, dark-mode toggle icon, notification bell, and user initials avatar.
3. Dashboard Content Grid:
   - Row 1 (4-Column KPI Cards): Total Liquid Balance (SBI + Kotak + Wallet + Gift Card), Total Credit Card / Pay-Later Dues (with available limit pill), Total Monthly Spend (with % trend badge), and Active EMIs (monthly commitment + remaining principal). Each card includes a soft tinted icon badge and a minimal inline sparkline chart along the bottom edge.
   - Row 2 (8/4 Split Grid):
     * Left (8 cols): Interactive Area/Line Chart ("Spending & Cashflow Trends") with timeframe pills (1W, 1M, 3M, 1Y, ALL) comparing inflows vs. outflows/budget.
     * Right (4 cols): Donut Chart ("Category Allocation") with center total figure and aligned percentage legend (Food, Fuel, Travel, Bills, EMI/Fees, Shopping, Other).
   - Row 3 (Accounts & Recent Activity): Compact horizontal/grid account cards (SBI Bank Account, Kotak Bank Account, ICICI Credit Card, Amazon Pay Later, Amazon Pay Wallet, Amazon Gift Card, Flipkart Pay Later) plus a quick-action strip (Bulk Tag, Auto-Tag Rule, Transfer Funds, Split Payment).
4. Functional Preservation & Responsiveness:
   - Keep all existing features intact (Quick-Entry, Multi-Filter bar with removable chips, Bulk Selection & Merchant Tagging, Convert to EMI, Transfer & Split Payments, Statement Import).
   - On mobile viewports, collapse the dark sidebar into a slide-over drawer and stack KPI and chart cards cleanly."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Dark Sidebar & Top Header Navigation Shell (Priority: P1)

An authenticated user opens the Expense Tracker and sees a modern fintech layout with a collapsible deep-charcoal left sidebar (`OVERVIEW`: Dashboard, Accounts & Cards, Transactions with live badge count; `ACTIVITY`: Transfers & Splits, Active EMIs, Auto-Tag Rules; `INSIGHTS`: Analytics, Charts & Reports; `SYSTEM`: Import Statement, Settings, User Profile footer) paired with a crisp off-white main canvas and a sticky top header bar containing global search (`⌘K` / `Ctrl+K` shortcut), a primary emerald `+ Add Transaction` button, `+ Import` button, theme toggle, notification bell, and user initials avatar.

**Why this priority**: The navigation shell establishes the visual hierarchy and single-click access to every workspace section (Dashboard, Accounts, Transactions, EMIs, Rules, Analytics, Import).

**Independent Test**: Can be fully tested by logging in, collapsing/expanding the left sidebar, clicking navigation items across `OVERVIEW`, `ACTIVITY`, `INSIGHTS`, and `SYSTEM`, pressing `Ctrl+K` / `⌘K` to focus global search, and verifying the active emerald pill indicator updates cleanly.

**Acceptance Scenarios**:

1. **Given** an authenticated user on desktop, **When** the dashboard loads, **Then** the dark charcoal left sidebar displays all 4 grouped sections with the active section highlighted by a green-tinted pill and emerald accent, and a collapse toggle shrinks/expands the sidebar smoothly.
2. **Given** the user presses `Ctrl+K` (or `⌘K`), **When** outside an input or anywhere on the page, **Then** the sticky top header's global search input receives focus and filters transactions/views immediately.
3. **Given** the user clicks `Import Statement` or `Auto-Tag Rules` in the sidebar, **When** triggered, **Then** the corresponding modal or drawer opens without losing dashboard state.

---

### User Story 2 - 4-Column Sparkline KPIs, Trends Area Chart & Category Donut (Priority: P1)

On the **Dashboard** overview, the user sees:
- **Row 1 (4-Column KPI Cards)**: `Total Liquid Balance` (`SBI + Kotak + Wallet + Gift Card`), `Total Credit Card / Pay-Later Dues` (with available limit pill), `Total Monthly Spend` (with `%` trend badge), and `Active EMIs` (monthly commitment + remaining principal), each with a tinted icon badge, tabular `₹` figures, and a minimal inline sparkline chart along the bottom edge.
- **Row 2 (8/4 Split Grid)**: Left (8 cols) `Spending & Cashflow Trends` interactive area/line chart with timeframe pills (`1W`, `1M`, `3M`, `1Y`, `ALL`) comparing inflows vs. outflows; Right (4 cols) `Category Allocation` donut chart with center total figure and aligned percentage legend.
- **Row 3 (Accounts & Quick-Action Strip)**: Compact account cards for all 7 core accounts (`SBI Bank Account`, `Kotak Bank Account`, `ICICI Credit Card`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Gift Card`, `Flipkart Pay Later`) plus a quick-action strip (`Bulk Tag`, `Auto-Tag Rule`, `Transfer Funds`, `Split Payment`) and recent activity.

**Why this priority**: Surfacing live liquid cash, credit dues, monthly spend trends, category allocation, and quick actions in one scannable grid delivers immediate financial clarity.

**Independent Test**: Can be fully tested by viewing the Dashboard with sample transactions, switching timeframe pills (`1W`, `1M`, `3M`, `1Y`, `ALL`) on the Trends chart, inspecting the Category Allocation donut center total and legend, and verifying all 4 KPI sparkline cards and 7 account cards display exact tabular `₹` figures.

**Acceptance Scenarios**:

1. **Given** an authenticated user with accounts, transactions, and active EMIs, **When** they view the Dashboard, **Then** Row 1 shows all 4 KPI cards with tabular `₹` figures and inline sparklines, Row 2 shows the 8/4 Trends Area Chart + Category Donut, and Row 3 shows the compact account cards and quick-action strip.
2. **Given** the user clicks timeframe pills (`1W`, `1M`, `3M`, `1Y`, `ALL`) on `Spending & Cashflow Trends`, **When** selected, **Then** the area/line chart updates its plotted window immediately.

---

### User Story 3 - Full Feature Preservation & Responsive Mobile Drawer (Priority: P1)

Every existing Expense Tracker capability—Quick-Entry (`Expense`, `Income`, `Transfer`, `Split Payment`, `N`/`Enter` shortcuts), Simultaneous Multi-Filter bar with removable chips and `URLSearchParams` sync, Bulk Selection & Merchant Tagging, `Convert to EMI` & `Active EMIs` schedule/payments, Statement Import, and Analytics—works seamlessly inside the redesigned shell. On mobile viewports (`< 768px`), the dark sidebar collapses into a slide-over drawer and KPI/chart grids stack cleanly with zero horizontal overflow.

**Why this priority**: A UI redesign must elevate clarity and speed without regressing any existing financial workflow or mobile usability.

**Independent Test**: Can be fully tested by resizing to mobile (`375px`), opening the sidebar drawer via the header hamburger button, switching to `Transactions`, `Accounts & Cards`, `Active EMIs`, and `Analytics`, and executing a Quick-Entry, Bulk Tag, and Transfer.

**Acceptance Scenarios**:

1. **Given** a mobile viewport (`< 768px`), **When** the user taps the menu button in the top header, **Then** the dark sidebar opens as a slide-over drawer and closes cleanly on navigation or backdrop tap.
2. **Given** the user navigates across `Dashboard`, `Accounts & Cards`, `Transactions`, `Transfers & Splits`, `Active EMIs`, and `Analytics`, **When** performing actions (adding entries, paying EMIs, bulk tagging, importing), **Then** all existing features operate without regressions.

---

### Edge Cases

- What happens if the user has zero transactions or zero EMIs in a selected timeframe? KPI sparklines, the Trends chart, and the Category Allocation donut render clean empty-state placeholders with `₹0.00` tabular figures rather than crashing.
- What happens if `Ctrl+K` / `⌘K` is pressed while a modal is open? Global search shortcut yields cleanly or focuses the search bar without breaking modal keyboard handling.
- What happens when toggling the dark-mode icon in the top header? The user's preference is persisted locally and toggles surface contrast cleanly without breaking chart legibility or tabular `₹` formatting.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a collapsible dark charcoal left navigation sidebar (`OVERVIEW`, `ACTIVITY`, `INSIGHTS`, `SYSTEM` sections with live transaction count badge, emerald active pill highlight, and User Profile footer) and a sticky top header bar (global search with `⌘K`/`Ctrl+K` shortcut, `+ Add Transaction` CTA, `+ Import` button, theme toggle, notification indicator, and user initials avatar).
- **FR-002**: System MUST render a 4-column Row 1 KPI grid (`Total Liquid Balance`, `Total Credit Card / Pay-Later Dues` with available limit pill, `Total Monthly Spend` with `%` trend badge, and `Active EMIs` with monthly commitment & remaining principal) featuring tinted icon badges, `tabular-nums` `₹` formatting, and inline sparklines.
- **FR-003**: System MUST render an 8/4 Row 2 chart split featuring an interactive `Spending & Cashflow Trends` area/line chart with timeframe pills (`1W`, `1M`, `3M`, `1Y`, `ALL`) and a `Category Allocation` donut chart with center total and aligned percentage legend.
- **FR-004**: System MUST render Row 3 compact account cards for all user accounts (`SBI Bank Account`, `Kotak Bank Account`, `ICICI Credit Card`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Gift Card`, `Flipkart Pay Later`, plus custom accounts) alongside a quick-action strip (`Bulk Tag`, `Auto-Tag Rule`, `Transfer Funds`, `Split Payment`) and recent activity.
- **FR-005**: System MUST preserve 100% of existing capabilities (Quick-Entry, Multi-Filter bar + URL sync, Bulk Selection & Merchant Tagging, Convert to EMI & Pay EMI, Transfers & Splits, Statement Import, and Analytics) and collapse the sidebar into a mobile slide-over drawer on small screens.

### Key Entities

- **Workspace Navigation Section**: Logical view grouping (`Dashboard`, `Accounts & Cards`, `Transactions`, `Transfers & Splits`, `Active EMIs`, `Analytics`, `Charts & Reports`, plus modal/drawer triggers for `Import Statement`, `Auto-Tag Rules`, and `Settings`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 4 KPI sparkline cards, 8/4 Trends & Category Allocation charts, and 7 account cards render on the Dashboard with exact `tabular-nums` `₹` precision and zero layout overflow on desktop (`1280px+`) and mobile (`375px`).
- **SC-002**: Users can reach every core workflow (`Dashboard`, `Transactions`, `Accounts`, `EMIs`, `Rules`, `Import`, `Analytics`) in 1 click from the dark sidebar or top header.
- **SC-003**: 100% of existing backend tests and frontend production build checks pass with zero regressions.

## Assumptions

- **Font Loading**: `Inter` font is loaded cleanly via Google Fonts or system sans fallback with `tabular-nums` utility applied to all `₹` currency figures.
- **Client-Side Aggregation for Timeframe Pills**: The `1W / 1M / 3M / 1Y / ALL` Trends chart and sparklines can reuse existing `/api/transactions/analytics/` and `/api/transactions/summary/` data (or lightweight scoped queries) without requiring breaking backend API changes.
