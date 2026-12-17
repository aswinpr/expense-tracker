# Component Contracts: Modern Fintech Dashboard UI Redesign

**Feature**: `012-fintech-dashboard-ui`  
**Date**: 2026-12-17

## Layout Components (`frontend/src/components/layout/`)

- **`AppShell.jsx`**: Wraps `DarkSidebar`, `TopHeader`, and main content canvas (`bg-[#F8FAFC]`), managing desktop collapse and mobile drawer state.
- **`DarkSidebar.jsx`**: Renders `#0B0D0E`/`#111315` navigation sections (`OVERVIEW`, `ACTIVITY`, `INSIGHTS`, `SYSTEM`) with `#16A34A`/`#22C55E` active pill and User Profile footer.
- **`TopHeader.jsx`**: Sticky top bar with global search (`Ctrl+K`/`⌘K`), `+ Add Transaction` emerald CTA, `+ Import` button, dark-mode toggle, notification bell, and user initials avatar.

## Dashboard Components (`frontend/src/components/dashboard/`)

- **`KpiSparklineCard.jsx`**: Pure white `rounded-2xl` KPI card with tinted icon badge, `tabular-nums` `₹` value, trend/limit badge, and inline Recharts sparkline.
- **`SpendingTrendChart.jsx`**: 8-col Recharts `AreaChart` (`Spending & Cashflow Trends`) with `1W`, `1M`, `3M`, `1Y`, `ALL` timeframe pills.
- **`CategoryDonutChart.jsx`**: 4-col Recharts `PieChart` donut (`Category Allocation`) with center total `₹` and aligned percentage legend.
- **`AccountsQuickStrip.jsx`**: Compact 7-account cards strip + quick-action strip (`Bulk Tag`, `Auto-Tag Rule`, `Transfer Funds`, `Split Payment`).
