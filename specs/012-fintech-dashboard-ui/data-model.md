# Data Model & UI State: Modern Fintech Dashboard UI Redesign

**Feature**: `012-fintech-dashboard-ui`  
**Date**: 2026-12-17

## Backend Schema Impact

**None.** Zero backend models, migrations, or API contracts are modified.

## Frontend Navigation & View State (`DashboardPage.jsx`)

- `activeNav`: `"dashboard"` | `"accounts"` | `"transactions"` | `"transfers"` | `"emis"` | `"analytics"`
- `sidebarCollapsed`: `boolean` (desktop collapse toggle)
- `mobileSidebarOpen`: `boolean` (mobile `< md` slide-over drawer)
- `darkMode`: `boolean` (persisted in `localStorage`, toggles `dark` class on `document.documentElement`)
- `trendTimeframe`: `"1W"` | `"1M"` | `"3M"` | `"1Y"` | `"ALL"`
