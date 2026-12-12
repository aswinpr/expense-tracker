# Feature Specification: Interactive Analytics & Graphs Dashboard

**Feature Branch**: `002-analytics-dashboard`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Add an interactive Analytics & Graphs dashboard view to the Expense Tracker so users can visually analyze spending, inflows, and payment method usage across days, months, and multiple years.

Functional Requirements:
1. Shared Filter Controls: Analytics charts dynamically respond to the same filter parameters (year selector, month selector, custom start/end date range, Payment Way dropdown, and \"For What\" category dropdown), defaulting to the current month and year with a one-click toggle for full-year or multi-year comparison.
2. Core Charts & Visualizations:
   - Daily Spending Trend (Bar or Area Chart): Shows day-by-day expense totals across the selected period so high-spend days stand out immediately.
   - Monthly Cash Flow Comparison (Grouped Bar Chart): Compares monthly Expenses vs. Inflows (\"Salary\", \"Send by Brother\") across all 12 months of a selected year or across multiple years.
   - Spending by \"For What\" Category (Donut / Pie Chart + Ranked Breakdown): Shows amount and percentage share per category.
   - Spending by Payment Way (Horizontal Bar Chart): Breaks down totals across \"GPay UPI\", \"GPay Rewards\", \"Amazon Pay UPI\", \"Amazon Pay Later\", \"Amazon Pay Wallet\", \"Amazon Pay Gift Card\", \"Debit Card\", \"ATM\", \"ICICI Credit Card\", \"Send by Brother\", and \"Salary\", highlighting credit/pay-later exposure (\"ICICI Credit Card\" + \"Amazon Pay Later\").
3. KPI Insight Cards: Display Average Daily Spend, Highest Spending Day, Top Category, Most Used Payment Way, and Net Savings (Inflows minus Outflows) for the active filter range.
4. Empty & Responsive States: Handle date ranges with zero transactions cleanly without chart crashes, and ensure charts resize smoothly on desktop and mobile screens."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Interactive Analytics View with Shared Filters & KPI Insights (Priority: P1)

An authenticated user opens the Analytics & Graphs dashboard to inspect their financial performance—defaulting to the current month and year—and sees key performance insight cards (Average Daily Spend, Highest Spending Day, Top Category, Most Used Payment Way, and Net Savings) that update dynamically as they change filters or toggle between current month, full-year, and multi-year comparison views.

**Why this priority**: Delivering the Analytics navigation entry, default current-month/year scope, shared filter controls, and top-level KPI insight cards provides immediate, actionable financial clarity before drilling into individual charts.

**Independent Test**: Can be fully tested by logging in with seeded transactions across multiple months and years, opening the Analytics view, verifying it defaults to the current month/year, checking all 5 KPI cards match exact two-decimal `₹` calculations, and toggling to full-year and multi-year comparison modes.

**Acceptance Scenarios**:

1. **Given** an authenticated user with logged transactions, **When** they navigate to the Analytics view, **Then** the view defaults to the current month and year and displays all 5 KPI insight cards formatted in `₹` (Average Daily Spend, Highest Spending Day, Top Category, Most Used Payment Way, and Net Savings).
2. **Given** an authenticated user on the Analytics view, **When** they change the year, month, custom start/end date range, Payment Way, or "For What" category filter, **Then** all KPI cards and charts recalculate to reflect only matching transactions.
3. **Given** an authenticated user wants broader context, **When** they click the one-click scope toggle for Full Year or Multi-Year Comparison, **Then** the date/month scope switches immediately and updates all analytics accordingly.

---

### User Story 2 - Daily Spending Trend & Monthly Cash Flow Comparison Charts (Priority: P1)

An authenticated user inspects a Daily Spending Trend chart to spot high-spend days in the selected period, and a Monthly Cash Flow Comparison grouped bar chart comparing Expenses vs. Inflows (`Salary`, `Send by Brother`) across all 12 months of a selected year or across multiple years.

**Why this priority**: Visualizing daily spikes and monthly inflow-vs-outflow cash flow is the primary analytical reason users open a multi-year expense tracker.

**Independent Test**: Can be fully tested by seeding expenses and inflows across multiple days, months, and years, opening the Analytics view, and verifying the Daily Spending Trend highlights high-spend days with exact `₹` tooltips and the Monthly Cash Flow Comparison displays all 12 months (or multi-year series) with separate Expense and Inflow bars.

**Acceptance Scenarios**:

1. **Given** transactions in the active filter range, **When** the Daily Spending Trend chart renders, **Then** each day with spending displays its exact `₹` outflow total so high-spend days stand out visually and show exact details on hover/tap.
2. **Given** a selected year (or multi-year comparison mode), **When** the Monthly Cash Flow Comparison grouped bar chart renders, **Then** all 12 months of the selected year (or each year/month in multi-year mode) show side-by-side Expenses vs. Inflows (`Salary`, `Send by Brother`) formatted in `₹`.

---

### User Story 3 - Category Share & Payment Way Breakdown with Credit Exposure (Priority: P2)

An authenticated user examines a Donut/Pie chart with a ranked breakdown of spending by "For What" category (amount in `₹` and percentage share), alongside a Horizontal Bar chart of Payment Way totals that highlights credit/pay-later exposure (`ICICI Credit Card` + `Amazon Pay Later`).

**Why this priority**: Understanding *what* money is spent on and *which* payment methods (especially credit/pay-later) drive spending helps users adjust habits and manage credit bills.

**Independent Test**: Can be fully tested by seeding transactions across multiple categories and payment ways (including `ICICI Credit Card` and `Amazon Pay Later`), and verifying category percentages sum to 100%, ranked breakdown matches exact `₹` totals, and the Payment Way chart highlights credit/pay-later exposure.

**Acceptance Scenarios**:

1. **Given** expense transactions in the active filter range, **When** the Category chart and ranked breakdown render, **Then** each category shows its exact `₹` total and percentage share of total outflows, ordered from highest to lowest spend.
2. **Given** transactions across multiple payment ways, **When** the Payment Way horizontal bar chart renders, **Then** each of the 11 allowed payment ways with activity displays its total in `₹`, and credit/pay-later exposure (`ICICI Credit Card` + `Amazon Pay Later`) is visually highlighted with its combined total.

---

### User Story 4 - Empty States & Responsive Multi-Device Layout (Priority: P3)

An authenticated user viewing a date range or filter combination with zero transactions sees clean, informative empty states without chart errors, and experiences smooth chart resizing across desktop and mobile viewports.

**Why this priority**: Real-world usage frequently hits empty months/filters and mobile screens; graceful empty states and responsive sizing ensure reliability and usability everywhere.

**Independent Test**: Can be fully tested by selecting a future year or filter combination with zero transactions and resizing the viewport from desktop to mobile width, verifying zero console/render errors, readable labels, and clean empty-state messaging.

**Acceptance Scenarios**:

1. **Given** an active filter range with zero matching transactions, **When** the Analytics view renders, **Then** KPI cards show safe zero/empty indicators (e.g., `₹0.00` or `—`), each chart area displays a clear empty-state message with no crashes, and a quick option to reset filters is available.
2. **Given** a user opens the Analytics view on a mobile or narrow viewport, **When** charts and KPI cards render or the window resizes, **Then** all charts scale cleanly within the viewport without overlapping labels or horizontal page overflow.

---

### Edge Cases

- What happens when a filter range contains only Inflows (`Salary`, `Send by Brother`) and zero Outflows? Daily Spending Trend, Top Category, and Category Share MUST show safe empty/zero states (`₹0.00` / `—`) while Net Savings and Monthly Cash Flow still reflect the inflows accurately.
- What happens when `start_date` is set after `end_date`? The system MUST show a validation message and avoid rendering misleading or failed chart states.
- What happens when a single category accounts for 100% of spending, or 10+ custom categories exist? The Donut/Pie chart and ranked breakdown MUST display 100% cleanly without label overlap or division-by-zero errors.
- What happens when computing Average Daily Spend? Define clearly: total outflows divided by the number of days in the active period (or active days with transactions when unfiltered multi-year, documented consistently so totals remain predictable).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a dedicated Analytics & Graphs view accessible to authenticated users, strictly isolated to each user's own private transactions.
- **FR-002**: Analytics view MUST share the same filter dimensions as the main ledger—year selector, month selector, custom start/end date range, Payment Way dropdown, and "For What" category dropdown—and MUST default to the current month and year on initial load.
- **FR-003**: System MUST provide a one-click scope toggle allowing users to switch between Current Month, Full Year, and Multi-Year Comparison views.
- **FR-004**: System MUST display 5 KPI insight cards for the active filter range, all monetary amounts formatted in `₹` with exact two-decimal precision:
  - **Average Daily Spend**: Total outflows in the active range divided by the number of days in the range (or days elapsed/spanned when using an open-ended multi-year range)
  - **Highest Spending Day**: The calendar date with the highest total outflows and its `₹` amount
  - **Top Category**: The "For What" category with the highest outflow total and its `₹` amount
  - **Most Used Payment Way**: The Payment Way with the highest transaction count (tie-broken by highest total amount) and its count/amount
  - **Net Savings**: Total Inflows (`Salary` + `Send by Brother`) minus Total Outflows
- **FR-005**: System MUST render a **Daily Spending Trend** chart (bar or area) displaying day-by-day outflow totals across the selected period with exact `₹` values on hover/focus.
- **FR-006**: System MUST render a **Monthly Cash Flow Comparison** grouped bar chart comparing monthly Outflows vs. Inflows (`Salary`, `Send by Brother`) across all 12 months of a selected year, or across years in multi-year comparison mode.
- **FR-007**: System MUST render a **Spending by "For What" Category** Donut/Pie chart paired with a ranked breakdown showing exact `₹` amount and percentage share per category.
- **FR-008**: System MUST render a **Spending by Payment Way** horizontal bar chart breaking down totals across the 11 strict payment ways (`GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`, `Send by Brother`, `Salary`), and visually highlighting combined credit/pay-later exposure (`ICICI Credit Card` + `Amazon Pay Later`).
- **FR-009**: System MUST handle zero-transaction filter ranges and inflow-only ranges gracefully with clear empty-state messages and zero runtime or rendering errors.
- **FR-010**: All charts, KPI cards, and filter controls MUST resize responsively across desktop and mobile screen widths without clipping or horizontal overflow.

### Key Entities

- **Analytics Summary**: Aggregated view of a user's transactions for a selected filter scope, comprising KPI metrics, daily outflow series, monthly/yearly cash flow series, category totals with percentage shares, and payment way totals with credit exposure.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can switch from the ledger to the Analytics view and inspect current-month KPIs and all 4 charts in under 2 seconds.
- **SC-002**: 100% of chart totals, category percentages, credit exposure, and KPI insight values match exact two-decimal arithmetic (`₹`) consistent with the underlying transaction ledger.
- **SC-003**: 100% of filter combinations—including zero-transaction ranges and inflow-only ranges—render cleanly without runtime errors or broken layouts across desktop (`>= 1024px`) and mobile (`375px`) viewports.

## Assumptions

- **Existing Data & Auth**: Analytics reads from the existing authenticated user's transaction and category records; no new transaction entry fields are introduced.
- **Average Daily Spend Denominator**: When a specific month, year, or start/end date range is active, Average Daily Spend divides total outflows by the number of calendar days in that range; when viewing an unfiltered multi-year range, it divides by the inclusive span of days from the user's earliest to latest matching transaction (minimum 1 day).
- **Category Share Scope**: Category Donut/Pie chart and ranked breakdown measure **outflows** (expenses), since categories represent "For What" spending; inflows (`Salary`, `Send by Brother`) are compared in Monthly Cash Flow and Net Savings.
