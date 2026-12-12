# Implementation Plan: Plain JavaScript Frontend Migration

**Branch**: `003-js-frontend-migration` | **Date**: 2026-12-12 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/spec.md)

## Summary

Migrate the `frontend/` React + Vite + Tailwind CSS codebase from TypeScript (22 `.ts`/`.tsx` files + 3 TypeScript config/declaration files) to plain ES2022+ JavaScript (`.js` and `.jsx`). Strip all TypeScript syntax cleanly, update `index.html`, `vite.config.js`, and `package.json`, delete `tsconfig.json`, `tsconfig.tsbuildinfo`, and `vite-env.d.ts`, and verify both `npm run build` and the Docker `frontend` container succeed with zero errors.

## Technical Context

**Language/Version**: JavaScript ES2022+ (Frontend), Python 3.12 (Backend — unchanged)

**Primary Dependencies**: React 18, Vite 5, Tailwind CSS 3, Axios, React Router DOM, Recharts (removing `typescript`, `@types/react`, `@types/react-dom`)

**Storage**: PostgreSQL 16 (unchanged)

**Testing**: `npm run build` (`vite build`), Docker `frontend` container check, and existing backend `pytest` suite (23 tests)

**Target Platform**: Web browser + Dockerized Vite/Node 20 container

**Project Type**: Frontend language migration within existing full-stack web application

**Constraints**: Zero behavioral changes to UI, API endpoints, INR (`₹`) formatting, dropdown validation, filtering, or analytics charts

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Constraint | Status | Verification |
|------------------------|--------|--------------|
| Technology Stack: Frontend plain JS (`.jsx`/`.js`, no TypeScript) | PASS | All 22 source/config files converted to `.jsx`/`.js`; `tsconfig*`, `.d.ts`, and `typescript`/`@types/*` removed |
| I. Exact Financial Precision & INR Formatting | PASS | `currency.js` and all components preserve string-serialized `Decimal(12, 2)` and `en-IN` `₹` formatting |
| IV. Strict Validation & User Isolation | PASS | `PAYMENT_WAYS` and form validation logic preserved identically |
| V. Automated Endpoint Testing | PASS | Backend `pytest` suite remains untouched and re-verified |

## File Inventory & Migration Map

- **`.ts` → `.js` (5 files)**: `vite.config.ts`, `src/api/client.ts`, `src/api/auth.ts`, `src/api/expenses.ts`, `src/utils/currency.ts`
- **`.tsx` → `.jsx` (17 files)**: `src/main.tsx`, `src/App.tsx`, `src/context/AuthContext.tsx`, `src/pages/LoginPage.tsx`, `src/pages/RegisterPage.tsx`, `src/pages/DashboardPage.tsx`, `src/components/CustomCategoryModal.tsx`, `src/components/TransactionFormModal.tsx`, `src/components/SummaryCards.tsx`, `src/components/FilterBar.tsx`, `src/components/DailyGroupedList.tsx`, `src/components/analytics/AnalyticsView.tsx`, `src/components/analytics/KpiInsightCards.tsx`, `src/components/analytics/DailySpendingChart.tsx`, `src/components/analytics/MonthlyCashFlowChart.tsx`, `src/components/analytics/CategoryShareChart.tsx`, `src/components/analytics/PaymentWayChart.tsx`
- **Delete (3 files)**: `tsconfig.json`, `tsconfig.tsbuildinfo`, `src/vite-env.d.ts`
- **Update**: `index.html` (`/src/main.jsx`), `package.json` (`"build": "vite build"`, remove `typescript`, `@types/react`, `@types/react-dom`)

## Complexity Tracking

No constitution violations; no complexity exceptions required.
