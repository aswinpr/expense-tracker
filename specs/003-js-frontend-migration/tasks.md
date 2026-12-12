# Tasks: Plain JavaScript Frontend Migration

**Input**: Design documents from `specs/003-js-frontend-migration/`
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/spec.md), [research.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/research.md), [quickstart.md](file:///d:/project/expense-tracker/specs/003-js-frontend-migration/quickstart.md)

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`)

---

## Phase 1: Convert `.ts` Utilities & API Services to `.js`

- [X] T001 [P] [US1] Convert `frontend/src/utils/currency.ts` to plain JavaScript `frontend/src/utils/currency.js` (strip type annotations, remove `.ts` file)
- [X] T002 [P] [US1] Convert `frontend/src/api/client.ts` to plain JavaScript `frontend/src/api/client.js` (strip interfaces/generics/casts, remove `.ts` file)
- [X] T003 [P] [US1] Convert `frontend/src/api/auth.ts` to plain JavaScript `frontend/src/api/auth.js` (strip interfaces/generics/annotations, remove `.ts` file)
- [X] T004 [P] [US1] Convert `frontend/src/api/expenses.ts` to plain JavaScript `frontend/src/api/expenses.js` (strip interfaces/type aliases/generics/`as const`, remove `.ts` file)

---

## Phase 2: Convert Core `.tsx` Context, Pages & Ledger Components to `.jsx`

- [X] T005 [P] [US1] Convert `frontend/src/context/AuthContext.tsx` to `frontend/src/context/AuthContext.jsx` (remove `.tsx` file)
- [X] T006 [P] [US1] Convert `frontend/src/pages/LoginPage.tsx`, `frontend/src/pages/RegisterPage.tsx`, and `frontend/src/pages/DashboardPage.tsx` to `.jsx` (remove `.tsx` files)
- [X] T007 [P] [US1] Convert `frontend/src/components/CustomCategoryModal.tsx` and `frontend/src/components/TransactionFormModal.tsx` to `.jsx` (remove `.tsx` files)
- [X] T008 [P] [US1] Convert `frontend/src/components/SummaryCards.tsx`, `frontend/src/components/FilterBar.tsx`, and `frontend/src/components/DailyGroupedList.tsx` to `.jsx` (remove `.tsx` files)
- [X] T009 [P] [US1] Convert `frontend/src/App.tsx` and `frontend/src/main.tsx` to `frontend/src/App.jsx` and `frontend/src/main.jsx` (remove `.tsx` files)

---

## Phase 3: Convert Analytics `.tsx` Components to `.jsx`

- [X] T010 [P] [US1] Convert `frontend/src/components/analytics/KpiInsightCards.tsx` and `frontend/src/components/analytics/AnalyticsView.tsx` to `.jsx` (remove `.tsx` files)
- [X] T011 [P] [US1] Convert `frontend/src/components/analytics/DailySpendingChart.tsx` and `frontend/src/components/analytics/MonthlyCashFlowChart.tsx` to `.jsx` (remove `.tsx` files)
- [X] T012 [P] [US1] Convert `frontend/src/components/analytics/CategoryShareChart.tsx` and `frontend/src/components/analytics/PaymentWayChart.tsx` to `.jsx` (remove `.tsx` files)

---

## Phase 4: Config, Entry Point & Dependency Cleanup

- [X] T013 [US2] Update `frontend/index.html` script entry from `/src/main.tsx` to `/src/main.jsx`
- [X] T014 [P] [US2] Convert `frontend/vite.config.ts` to `frontend/vite.config.js` (remove `.ts` file)
- [X] T015 [US2] Update `frontend/package.json` (`"build": "vite build"`, remove `typescript`, `@types/react`, `@types/react-dom` from `devDependencies`) and run `npm install` to refresh `frontend/package-lock.json`
- [X] T016 [US2] Delete `frontend/tsconfig.json`, `frontend/tsconfig.tsbuildinfo`, and `frontend/src/vite-env.d.ts`

---

## Phase 5: Verification

- [X] T017 [US2] Verify zero `.ts`, `.tsx`, `.d.ts`, or `tsconfig*` files remain in `frontend/` (excluding `node_modules`)
- [X] T018 [US2] Run `npm run build` in `frontend/` and verify zero build errors
- [X] T019 [US1] Sync and restart Docker `frontend` container (`docker compose up --build -V -d frontend`), verify `http://localhost:5173` serves cleanly, and run backend `pytest` sanity check
