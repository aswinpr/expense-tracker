# Quickstart & Validation Guide: Plain JavaScript Frontend Migration

**Feature**: `003-js-frontend-migration` | **Date**: 2026-12-12

## 1. Verify Zero TypeScript Artifacts Remain

```powershell
Get-ChildItem -Path frontend -Recurse -File | Where-Object { $_.FullName -notmatch '\\node_modules\\' -and ($_.Name -match '\.(tsx|ts|d\.ts)$' -or $_.Name -like 'tsconfig*') }
```

**Expected**: Empty output (0 files).

## 2. Verify Clean Build & Dependencies

```bash
cd frontend
npm install
npm run build
```

**Expected**: `vite build` completes with zero errors.

## 3. Verify Docker Frontend & Backend Tests

```bash
docker compose up --build -d frontend
cd backend
python -m pytest -v
```

**Expected**: Frontend serves on `http://localhost:5173` with login, expense creation, daily grouping, filters, and Analytics & Graphs working identically; all 23 backend `pytest` tests pass.
