---

description: "Task list for Modern Fintech Dashboard UI Redesign"
---

# Tasks: Modern Fintech Dashboard UI Redesign

**Input**: Design documents from `/specs/012-fintech-dashboard-ui/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/spec.md), [research.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/012-fintech-dashboard-ui/contracts/api-contracts.md)

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Theme, Typography & Tokens)

- [X] T001 Configure Tailwind theme tokens (`darkMode: "class"`, `sidebar` `#0B0D0E`/`#111315`, `emeraldAccent` `#16A34A`/`#22C55E`, `Inter` sans font) in `frontend/tailwind.config.js`
- [X] T002 [P] Add `Inter` font link and off-white `#F8FAFC` base styling in `frontend/index.html` and `tabular-nums` utility in `frontend/src/index.css`

---

## Phase 2: User Story 1 - Dark Sidebar & Top Header Navigation Shell (Priority: P1) 🎯 MVP

- [X] T003 [P] [US1] Build `DarkSidebar.jsx` in `frontend/src/components/layout/DarkSidebar.jsx` with collapsible desktop state, mobile slide-over drawer, grouped sections (`OVERVIEW`, `ACTIVITY`, `INSIGHTS`, `SYSTEM`), transaction count badge, `#16A34A`/`#22C55E` active pill, and User Profile footer
- [X] T004 [P] [US1] Build `TopHeader.jsx` in `frontend/src/components/layout/TopHeader.jsx` with mobile menu toggle, `⌘K`/`Ctrl+K` global search input, primary emerald `"+ Add Transaction"` CTA, `"+ Import"` button, dark-mode toggle, notification bell, and user initials avatar
- [X] T005 [US1] Build `AppShell.jsx` in `frontend/src/components/layout/AppShell.jsx` combining `DarkSidebar`, `TopHeader`, and `#F8FAFC` main canvas

---

## Phase 3: User Story 2 - Sparkline KPIs, Trends Area Chart & Category Donut (Priority: P1)

- [X] T006 [P] [US2] Build `KpiSparklineCard.jsx` in `frontend/src/components/dashboard/KpiSparklineCard.jsx` with tinted icon badge, `tabular-nums` `₹` value, trend/limit pill, and bottom Recharts sparkline
- [X] T007 [P] [US2] Build `SpendingTrendChart.jsx` in `frontend/src/components/dashboard/SpendingTrendChart.jsx` with Recharts `AreaChart` (`Inflows` vs `Outflows`) and `1W`, `1M`, `3M`, `1Y`, `ALL` timeframe pills
- [X] T008 [P] [US2] Build `CategoryDonutChart.jsx` in `frontend/src/components/dashboard/CategoryDonutChart.jsx` with Recharts `PieChart` donut, center total `₹` figure, and aligned percentage legend
- [X] T009 [P] [US2] Build `AccountsQuickStrip.jsx` in `frontend/src/components/dashboard/AccountsQuickStrip.jsx` with compact 7-account cards (`Set Balance`/`Set Limit`/`Pay Bill`) and quick-action strip (`Bulk Tag`, `Auto-Tag Rule`, `Transfer Funds`, `Split Payment`)

---

## Phase 4: User Story 3 - Restyle Existing Views, Wire Shell & Mobile Verification (Priority: P1)

- [X] T010 [US3] Wire `AppShell`, `KpiSparklineCard`, `SpendingTrendChart`, `CategoryDonutChart`, `AccountsQuickStrip`, and all existing views/modals/drawers into `DashboardPage.jsx` (`frontend/src/pages/DashboardPage.jsx`)
- [X] T011 [P] [US3] Restyle `AccountsOverview.jsx`, `QuickEntryBar.jsx`, `MultiFilterBar.jsx`, and `DailyGroupedList.jsx` (`frontend/src/components/`) with crisp white `rounded-2xl` cards, `1px` `#E5E7EB` borders, and `tabular-nums` `₹` amounts
- [X] T012 Run frontend production build (`npm run build`) in `frontend/` and verify zero build errors
- [X] T013 [P] Run backend `pytest` suite via `docker compose exec backend pytest` to confirm zero regressions
