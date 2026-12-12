# Feature Specification: Plain JavaScript Frontend Migration

**Feature Branch**: `003-js-frontend-migration`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Migrate the existing React + Vite frontend from TypeScript (.tsx and .ts) to plain JavaScript (.jsx and .js) without changing any UI behavior, API endpoints, dropdown options, or filtering logic.

Requirements:
1. Convert every .tsx component/page file to .jsx and every .ts utility/service/hook file to .js, stripping all TypeScript interfaces, type aliases, generics, and type annotations.
2. Update all relative and alias imports across the frontend and update index.html to point to /src/main.jsx.
3. Remove TypeScript packages (typescript, @types/react, @types/react-dom, etc.) from package.json, delete tsconfig.json / tsconfig.app.json / tsconfig.node.json / vite-env.d.ts, and configure vite.config.js for JavaScript.
4. Verify that npm run build and the Docker frontend container build succeed with zero errors and that login, expense creation, daily grouping, and filters work identically."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Behavioral Parity Across Authentication, Ledger, Filtering & Analytics (Priority: P1)

A user continues using the Expense Tracker web application—registering, logging in, adding/editing/deleting entries with strict INR (`₹`) validation and dropdowns, viewing daily grouped totals, filtering across multiple years, exporting CSVs, and inspecting Analytics & Graphs—with zero visible or functional changes after the frontend is migrated to plain JavaScript.

**Why this priority**: Preserving 100% functional parity ensures existing multi-year workflows, validation rules, and visualizations continue working identically without regressions.

**Independent Test**: Can be fully tested by building and running the migrated frontend against the backend API, logging in, creating an expense entry, verifying daily grouping and summary totals, applying multi-criteria filters, and opening the Analytics & Graphs tab.

**Acceptance Scenarios**:

1. **Given** a registered user on the migrated frontend, **When** they log in, add an expense entry with `₹` amount, date, category, and payment way, **Then** the entry saves, appears in the daily grouped ledger, and updates summaries identically to before.
2. **Given** a user applying multi-year filters or switching to the Analytics & Graphs view, **When** charts and KPI cards render, **Then** all visualizations, tooltips, and filter controls behave identically.

---

### User Story 2 - Clean Plain-JavaScript Frontend Codebase & Build (Priority: P1)

A developer maintains the frontend exclusively in standard ES2022+ JavaScript (`.js` and `.jsx` files) with zero TypeScript source files, zero TypeScript compiler or type-definition dependencies, and a passing production and container build.

**Why this priority**: Aligns the frontend codebase with the updated project constitution (`v1.1.0`) so all future development and builds operate purely in plain JavaScript.

**Independent Test**: Can be fully tested by verifying zero `.ts`/`.tsx`/`.d.ts`/`tsconfig*` files remain in the frontend directory, verifying `typescript` and `@types/*` are absent from frontend dependencies, and confirming both the local production build and containerized frontend build succeed with zero errors.

**Acceptance Scenarios**:

1. **Given** the `frontend/` workspace, **When** inspecting source files and configuration, **Then** all components/pages use `.jsx`, all utilities/services/config use `.js`, and no `.ts`, `.tsx`, `.d.ts`, or `tsconfig*` files remain.
2. **Given** the migrated `frontend/` workspace, **When** running the production build and starting the frontend container, **Then** both complete with zero errors and serve the application cleanly.

---

### Edge Cases

- What happens if any file still imports a removed `.ts` or `.tsx` path or `index.html` still references `/src/main.tsx`? The bundler MUST fail fast during build verification so all references are caught and updated.
- What happens if a JSX component or chart tooltip previously relied on TypeScript non-null assertions or type casts (`as ...`, `!`, generics like `useState<...>` or `axios.post<...>`)? All TypeScript-only syntax MUST be cleanly converted to valid standard JavaScript without altering runtime behavior.
- What happens if the Docker frontend container has cached `node_modules` in an anonymous volume? Dependencies MUST be synced in the container so the live dev server runs cleanly without TypeScript packages or broken imports.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every `.tsx` component and page file in the frontend MUST be converted to `.jsx`, and every `.ts` utility, API client, and configuration file MUST be converted to `.js`.
- **FR-002**: All TypeScript-only syntax—including `interface`, `type`, type annotations, generic type parameters (`<T>`), `as` casts, and non-null assertions—MUST be removed while preserving identical runtime logic.
- **FR-003**: All imports and the HTML entry point (`index.html` → `/src/main.jsx`) MUST reference the migrated `.js`/`.jsx` modules cleanly.
- **FR-004**: TypeScript compiler and type-definition packages (`typescript`, `@types/react`, `@types/react-dom`, etc.) MUST be removed from frontend dependencies, and `tsconfig*` and `vite-env.d.ts` files MUST be deleted.
- **FR-005**: The frontend production build and containerized frontend service MUST succeed with zero errors, and all existing backend endpoints, dropdown options, INR (`₹`) formatting, filtering, and analytics MUST continue operating identically.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 `.ts`, `.tsx`, `.d.ts`, or `tsconfig*` files remain in the frontend workspace.
- **SC-002**: 100% of frontend production build and container startup checks complete with zero errors.
- **SC-003**: 100% of core user flows (login, expense creation, daily grouping, multi-filter search, CSV export, and analytics charts) operate identically to pre-migration behavior.

## Assumptions

- **Backend Unchanged**: All Django REST Framework endpoints, PostgreSQL models, and `pytest` tests remain untouched.
- **Dependency Cleanup**: Removing `typescript` and `@types/*` from `package.json` and updating `package-lock.json` is sufficient; all runtime libraries (`react`, `react-dom`, `react-router-dom`, `axios`, `recharts`, `tailwindcss`, `vite`) remain at their current versions.
