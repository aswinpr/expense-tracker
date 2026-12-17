# Implementation Plan: Modern Fintech Dashboard UI Redesign

**Branch**: `012-fintech-dashboard-ui` | **Date**: 2026-12-17 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/spec.md)

## Summary

Redesign the Expense Tracker frontend in React (`.jsx`) and Tailwind CSS with a dark `#0B0D0E`/`#111315` collapsible sidebar (`AppShell`, `DarkSidebar`, `TopHeader`), crisp `#F8FAFC` main canvas with `Inter` + `tabular-nums` currency styling, 4-column `KpiSparklineCard` row, 8/4 `SpendingTrendChart` (`1W/1M/3M/1Y/ALL`) + `CategoryDonutChart`, and `AccountsQuickStrip` + quick-action strip, while preserving 100% of existing workflows and backend API contracts.

## Technical Context

**Language/Version**: JavaScript ES2022+ (`.js`/`.jsx` React 18, Vite 5, Tailwind CSS 3, Recharts)

**Storage / Backend**: Unchanged (zero backend API or schema changes)

**Testing**: `npm run build` (Vite production build), `docker compose exec backend pytest`

## Constitution Check

- **I. Exact Financial Precision & INR Formatting**: PASS — All `₹` amounts use `formatINR` + `tabular-nums`.
- **Technology Stack & Architecture Constraints**: PASS — Plain `.jsx` / `.js` React + Tailwind CSS (no TypeScript).
- **Zero Regression**: PASS — All existing modals, drawers, multi-filters, bulk actions, EMIs, transfers, splits, and importer remain wired and functional.

## Project Structure

```text
frontend/
├── index.html                                          # Inter Google Font + base canvas classes
├── tailwind.config.js                                  # darkMode: "class", sidebar & emeraldAccent tokens, Inter fontFamily
└── src/
    ├── index.css                                       # tabular-nums & scrollbar utilities
    ├── pages/DashboardPage.jsx                         # AppShell + view routing + Dashboard grid + preserved modals/drawers
    └── components/
        ├── layout/
        │   ├── AppShell.jsx                            # Responsive sidebar + sticky header + main canvas wrapper
        │   ├── DarkSidebar.jsx                         # Collapsible dark sidebar with OVERVIEW/ACTIVITY/INSIGHTS/SYSTEM
        │   └── TopHeader.jsx                           # Global search (⌘K/Ctrl+K), + Add Transaction, + Import, theme, bell, avatar
        └── dashboard/
            ├── KpiSparklineCard.jsx                    # 4-col KPI card with tinted icon, tabular ₹, and Recharts sparkline
            ├── SpendingTrendChart.jsx                  # 8-col AreaChart with 1W/1M/3M/1Y/ALL timeframe pills
            ├── CategoryDonutChart.jsx                  # 4-col Donut PieChart with center total and percentage legend
            └── AccountsQuickStrip.jsx                  # Compact 7-account cards + quick-action strip
```
