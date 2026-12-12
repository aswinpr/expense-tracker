# Tasks: Interactive Analytics & Graphs Dashboard

**Input**: Design documents from `specs/002-analytics-dashboard/`
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/spec.md), [research.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/data-model.md), [analytics-api.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/contracts/analytics-api.md)

**Tests**: Automated `pytest` unit/API tests for `GET /api/transactions/analytics/` are included and required.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`..`[US4]`)

---

## Phase 1: Setup

- [X] T001 Install `recharts` dependency in `frontend/package.json`

---

## Phase 2: Foundational (Backend Serializer/Helpers & Frontend API Contract)

**Purpose**: Define the analytics response serializer/aggregation structures and frontend TypeScript client contract before building individual KPI and chart components.

- [X] T002 Create analytics response serializer/aggregation helper module (`build_analytics_payload` using `TransactionFilter`, `Decimal(12, 2)`, `Sum`, `Count`, `TruncDate`, `TruncMonth`) per [data-model.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/data-model.md) and [analytics-api.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/contracts/analytics-api.md) in `backend/expenses/analytics.py`
- [X] T003 [P] Add `AnalyticsResponse`, `KpiSummary`, `DailySeriesPoint`, `MonthlySeriesPoint`, `CategoryBreakdownItem`, `PaymentWayBreakdownItem`, and `fetchAnalytics()` in `frontend/src/api/expenses.ts`

---

## Phase 3: User Story 1 - Analytics View, Shared Filters & KPI Insights (Priority: P1) 🎯 MVP

**Goal**: Provide a dedicated Analytics & Graphs tab/view defaulting to the current month and year with one-click Full Year / Multi-Year scope toggles, synchronized `FilterBar` controls, and 5 KPI insight cards formatted in `₹`.

**Independent Test**: Open Analytics & Graphs, verify default current month/year scope, verify all 5 KPI cards match exact two-decimal `₹` math, and toggle Current Month / Full Year / Multi-Year modes.

### Tests for User Story 1

- [X] T004 [P] [US1] Write pytest unit/API tests for `GET /api/transactions/analytics/` covering `kpi_summary` (`total_inflows`, `total_outflows`, `net_savings`, `credit_usage`, `average_daily_spend`, `highest_spending_day`, `top_category`, `most_used_payment_way`), `TransactionFilter` parameters, and per-user isolation in `backend/expenses/tests/test_analytics.py`

### Implementation for User Story 1

- [X] T005 [US1] Register `analytics` action (`GET /api/transactions/analytics/`) on `TransactionViewSet` delegating to `build_analytics_payload` in `backend/expenses/views.py`
- [X] T006 [P] [US1] Build `KpiInsightCards.tsx` displaying Average Daily Spend, Highest Spending Day, Top Category, Most Used Payment Way, and Net Savings formatted in `₹` in `frontend/src/components/analytics/KpiInsightCards.tsx`
- [X] T007 [US1] Build `AnalyticsView.tsx` with Current Month / Full Year / Multi-Year scope toggles, synchronized `FilterBar`, and `KpiInsightCards` in `frontend/src/components/analytics/AnalyticsView.tsx`
- [X] T008 [US1] Add `Ledger` | `Analytics & Graphs` tab navigation in `frontend/src/pages/DashboardPage.tsx`

---

## Phase 4: User Story 2 - Daily Spending Trend & Monthly Cash Flow Comparison Charts (Priority: P1)

**Goal**: Visualize day-by-day spending spikes and monthly Expenses vs. Inflows (`Salary`, `Send by Brother`) across all 12 months of a selected year or across multiple years.

**Independent Test**: Seed multi-day and multi-year transactions, verify `daily_series` and `monthly_series` (12-month padding when `year` is filtered), and confirm both Recharts bar charts render with `₹` tooltips.

### Tests for User Story 2

- [X] T009 [P] [US2] Add pytest assertions for `daily_series` chronological ordering and `monthly_series` (12-month Jan–Dec padding for single-year filter + chronological multi-year series) in `backend/expenses/tests/test_analytics.py`

### Implementation for User Story 2

- [X] T010 [P] [US2] Build `DailySpendingChart.tsx` using Recharts `ResponsiveContainer` + `BarChart` with `₹` Y-axis/tooltip formatting in `frontend/src/components/analytics/DailySpendingChart.tsx`
- [X] T011 [P] [US2] Build `MonthlyCashFlowChart.tsx` using Recharts `ResponsiveContainer` + grouped `BarChart` comparing Expenses vs. Inflows in `frontend/src/components/analytics/MonthlyCashFlowChart.tsx`

---

## Phase 5: User Story 3 - Category Share & Payment Way Breakdown with Credit Exposure (Priority: P2)

**Goal**: Display spending distribution by "For What" category (Donut chart + ranked breakdown with `₹` and `%`) and Payment Way horizontal bar chart highlighting `ICICI Credit Card` + `Amazon Pay Later` credit exposure.

**Independent Test**: Seed transactions across multiple categories and payment ways including `ICICI Credit Card` and `Amazon Pay Later`; verify category percentages sum to `100.00%` and credit exposure total matches.

### Tests for User Story 3

- [X] T012 [P] [US3] Add pytest assertions for `category_breakdown` (`percentage` sum = `100.00` for outflows, descending order) and `payment_way_breakdown` (`is_credit` / `is_inflow` flags) in `backend/expenses/tests/test_analytics.py`

### Implementation for User Story 3

- [X] T013 [P] [US3] Build `CategoryShareChart.tsx` using Recharts Donut `PieChart` + ranked breakdown list showing `₹` amount and `%` share in `frontend/src/components/analytics/CategoryShareChart.tsx`
- [X] T014 [P] [US3] Build `PaymentWayChart.tsx` using Recharts horizontal `BarChart` (`layout="vertical"`) with credit/pay-later exposure (`ICICI Credit Card` + `Amazon Pay Later`) highlight in `frontend/src/components/analytics/PaymentWayChart.tsx`

---

## Phase 6: User Story 4 - Empty & Responsive States (Priority: P3)

**Goal**: Ensure zero-transaction ranges, inflow-only ranges, and mobile/desktop viewports render cleanly without chart crashes or layout overflow.

**Independent Test**: Filter to an empty future year (`2099`) and an inflow-only month; verify zero-error empty states and responsive mobile (`375px`) + desktop (`>= 1024px`) rendering.

### Tests for User Story 4

- [X] T015 [P] [US4] Add pytest assertions for zero-transaction and inflow-only filter ranges returning safe zeroed `kpi_summary` and empty/padded series in `backend/expenses/tests/test_analytics.py`

### Implementation for User Story 4

- [X] T016 [US4] Wire all 4 chart components into `AnalyticsView.tsx` with clean empty-state fallbacks, quick filter reset, and responsive grid breakpoints in `frontend/src/components/analytics/AnalyticsView.tsx`

---

## Phase 7: Polish & Verification

- [X] T017 Run full backend `pytest` suite (`python -m pytest -v` in `backend/`) and verify 100% pass rate
- [X] T018 [P] Run frontend TypeScript & Vite production build (`npm run build` in `frontend/`) and verify zero errors

---

## Dependencies & Execution Order

- **Phase 1 (`T001`)** → **Phase 2 (`T002`, `T003`)** → **Phase 3 (`T004`–`T008`)** → **Phase 4 (`T009`–`T011`)** & **Phase 5 (`T012`–`T014`)** → **Phase 6 (`T015`–`T016`)** → **Phase 7 (`T017`–`T018`)**.
- All 4 Recharts components (`T010`, `T011`, `T013`, `T014`) are independent files and can be implemented in parallel once `T003` is complete.
