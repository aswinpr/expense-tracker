# Research: Modern Fintech Dashboard UI Redesign

**Feature**: `012-fintech-dashboard-ui`  
**Date**: 2026-12-17

## Decisions & Rationale

### 1. Zero Backend API Changes — Reuse Existing Endpoints
- **Decision**: Build all KPI sparklines, `Spending & Cashflow Trends` (`1W/1M/3M/1Y/ALL`), and `Category Allocation` donut using existing `/api/accounts/`, `/api/emis/`, `/api/transactions/`, `/api/transactions/summary/`, and `/api/transactions/analytics/` payloads.
- **Rationale**: Keeps all 44 backend tests and API contracts 100% untouched while delivering rich real-time visualizations via Recharts.

### 2. Recharts for Sparklines, Area Trends & Donut Allocation
- **Decision**: Use the already-installed `recharts` library (`AreaChart`, `PieChart`, `ResponsiveContainer`) inside `KpiSparklineCard.jsx`, `SpendingTrendChart.jsx`, and `CategoryDonutChart.jsx`.
- **Rationale**: Avoids adding new bundle dependencies and matches the existing `AnalyticsView` charting stack.

### 3. Tailwind Theme Tokens & `Inter` Tabular Numerals
- **Decision**: Extend `frontend/tailwind.config.js` with `darkMode: "class"`, `sidebar` surface tokens (`#0B0D0E`, `#111315`), `emeraldAccent` (`#16A34A`, `#22C55E`), and `Inter` font family, and load `Inter` in `index.html` with `tabular-nums` for `₹` amounts.
- **Rationale**: Guarantees crisp column alignment across KPI cards, account balances, and transaction rows.
