# Research & Technical Decisions: Plain JavaScript Frontend Migration

**Feature**: `003-js-frontend-migration` | **Date**: 2026-12-12

## 1. AST-Safe TypeScript Stripping

- **Decision**: Use TypeScript's own compiler API (`typescript.transpileModule` with `jsx: JsxEmit.Preserve`, `target: ScriptTarget.ESNext`) or clean AST-safe conversion to strip all interfaces, type aliases, generics, `as` casts, and non-null assertions while preserving JSX, ES module imports/exports, formatting, and comments, before removing `typescript` from `package.json`.
- **Rationale**: `transpileModule` with `JsxEmit.Preserve` guarantees zero syntax errors or missed type annotations across all 22 `.ts`/`.tsx` files while keeping readable `.js`/`.jsx` output.
- **Alternatives Considered**:
  - Manual regex search-and-replace: Error-prone for multi-line generics (`useState<...>`), `axios.post<...>`, and nested `as` assertions.

## 2. Vite Build & Docker Container Sync

- **Decision**: Update `frontend/package.json` `"build"` script from `"tsc -b && vite build"` to `"vite build"`, remove `typescript`, `@types/react`, and `@types/react-dom`, run `npm install` + `npm run build` locally, and sync the `expense_tracker_frontend` container (`docker compose up --build -V -d frontend` or `npm install` + `restart`) so the anonymous `/app/node_modules` volume stays clean.
- **Rationale**: Ensures both local production builds and the live Docker Vite dev server run purely on ES2022+ JavaScript with zero TypeScript dependencies.
