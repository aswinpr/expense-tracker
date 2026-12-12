# Research & Technical Decisions: Interactive Analytics & Graphs Dashboard

**Feature**: `002-analytics-dashboard` | **Date**: 2026-12-12

## 1. Single-Response Backend Analytics Aggregation Endpoint

- **Decision**: Implement `GET /api/transactions/analytics/` as a `@action(detail=False)` on `TransactionViewSet` reusing `TransactionFilter`, returning `kpi_summary`, `daily_series`, `monthly_series`, `category_breakdown`, and `payment_way_breakdown` in a single JSON payload.
- **Rationale**: Computing all aggregations in PostgreSQL in one request avoids multiple round-trips, guarantees consistent `Decimal(12, 2)` precision across all charts and KPIs, and keeps filter validation centralized in `TransactionFilter`.
- **Alternatives Considered**:
  - Computing analytics in React from paginated `/api/transactions/` results: Fails when a user has more than `PAGE_SIZE` (100) multi-year transactions and duplicates financial math in JavaScript floats.

## 2. 12-Month Cash Flow Padding vs. Multi-Year Mode

- **Decision**: When `year` is provided (without `month`), pad `monthly_series` to include all 12 calendar months (`1..12`) of that year with `"0.00"` defaults for inactive months; when `year` is omitted (multi-year comparison), return chronological `(year, month)` buckets for all months with data.
- **Rationale**: A full-year grouped bar chart is much easier to read when all 12 months (`Jan`–`Dec`) appear in order rather than skipping zero-activity months.

## 3. Charting Library & Responsive Rendering

- **Decision**: Install `recharts` on the React + Vite frontend and wrap every chart in Recharts `<ResponsiveContainer width="100%" height={...}>` with custom INR (`₹`) tooltip and axis formatters.
- **Rationale**: Recharts is declarative, TypeScript-friendly, React 18 compatible, and provides built-in `ResponsiveContainer`, `BarChart`, `PieChart` (donut via `innerRadius`/`outerRadius`), and horizontal bar (`layout="vertical"`) primitives.
- **Alternatives Considered**:
  - Raw SVG/Canvas or Chart.js: More boilerplate for responsive tooltips and React state synchronization.
