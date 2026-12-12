# Implementation Plan: Interactive Analytics & Graphs Dashboard

**Branch**: `002-analytics-dashboard` | **Date**: 2026-12-12 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/002-analytics-dashboard/spec.md)

## Summary

Add a dedicated `GET /api/transactions/analytics/` DRF endpoint using PostgreSQL conditional aggregations (`Sum`, `Count`, `Case`/`When`, `TruncDate`, `TruncMonth`) filtered via `TransactionFilter` to return `kpi_summary`, `daily_series`, `monthly_series`, `category_breakdown`, and `payment_way_breakdown` in a single fast response. On the React + Vite + Tailwind frontend, install `recharts` and build a modular Analytics & Graphs tab/view with `ResponsiveContainer` charts, INR (`₹`) tooltip formatters, one-click Current Month / Full Year / Multi-Year scope toggles, synchronized `FilterBar` state, and clean empty/responsive states.

## Technical Context

**Language/Version**: Python 3.12 (Backend), TypeScript / React 18 (Frontend)

**Primary Dependencies**:
- Backend: Django 5.1, Django REST Framework, `django-filter`, PostgreSQL 16 (existing stack)
- Frontend: `recharts` (newly added), Tailwind CSS, Axios

**Storage**: Existing PostgreSQL 16 schema (`Transaction`, `UserCategory`) with composite index `tx_user_date_pay_cat_idx`

**Testing**: `pytest` + `pytest-django` (`APITestCase`) for `/api/transactions/analytics/` and `npm run build` (`tsc -b && vite build`) for frontend

**Target Platform**: Dockerized web application (`backend` + `frontend` + `postgres`)

**Project Type**: Full-stack web application extension

**Performance Goals**: Single-request analytics response under 500ms across multi-year user data

**Constraints**: Exact `Decimal(12, 2)` arithmetic and `₹` formatting; strict per-user isolation; zero runtime errors on empty/inflow-only ranges; responsive desktop & mobile rendering

**Scale/Scope**: 1 new DRF action + 1 test module; 1 frontend API helper + 6 modular UI components

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Constraint | Status | Verification |
|------------------------|--------|--------------|
| I. Exact Financial Precision & INR Formatting | PASS | PostgreSQL `Decimal(12, 2)` aggregations serialized as strings; `en-IN` `₹` tooltips and KPI cards |
| II. Multi-Year Data Durability & Persistence | PASS | Reads persisted `pgdata` PostgreSQL records; no destructive migrations |
| III. Query Performance & Composite Indexing | PASS | Reuses `TransactionFilter` aligned with `tx_user_date_pay_cat_idx` |
| IV. Strict Validation & User Isolation | PASS | Scoped to `request.user` with `IsAuthenticated`; validates `start_date <= end_date` |
| V. Automated Endpoint Testing | PASS | Comprehensive `test_analytics.py` covering KPIs, series, breakdowns, filters, empty states, and isolation |

## Project Structure

### Documentation (this feature)

```text
specs/002-analytics-dashboard/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── analytics-api.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/expenses/
├── views.py                     # Add analytics action (GET /api/transactions/analytics/)
└── tests/
    └── test_analytics.py        # Automated tests for analytics endpoint

frontend/
├── package.json                 # Add recharts dependency
└── src/
    ├── api/expenses.ts          # Add fetchAnalytics() and TypeScript interfaces
    ├── pages/DashboardPage.tsx  # Add Ledger | Analytics & Graphs tab navigation
    └── components/analytics/
        ├── AnalyticsView.tsx        # Scope toggles, FilterBar sync, KPIs, and chart grid
        ├── KpiInsightCards.tsx      # 5 KPI insight cards in ₹
        ├── DailySpendingChart.tsx   # Daily Spending Trend (BarChart)
        ├── MonthlyCashFlowChart.tsx # Monthly Cash Flow Comparison (Grouped BarChart)
        ├── CategoryShareChart.tsx   # Donut PieChart + ranked breakdown
        └── PaymentWayChart.tsx      # Horizontal BarChart + Credit Exposure highlight
```

**Structure Decision**: Extends the existing `backend/expenses/` app and `frontend/src/` structure with a dedicated `components/analytics/` module.

## Complexity Tracking

No constitution violations; no complexity exceptions required.
