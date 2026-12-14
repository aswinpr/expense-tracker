# Quickstart Validation Guide: Convert to EMI & Installment Tracker

**Feature**: `007-emi-conversion-tracker`  
**Date**: 2026-12-14

## 1. Apply Migration

```powershell
docker compose exec backend python manage.py migrate
```

Expected: Migration `0005_emi_plans` applies cleanly with zero data loss to existing transactions or accounts.

## 2. Run Backend Test Suite

```powershell
docker compose exec backend pytest
```

Expected: All existing and new tests in `expenses/tests/test_emi.py` pass with zero failures.

## 3. Verify Frontend Build

```powershell
cd frontend; npm run build
```

Expected: Clean Vite production build with zero errors.

## 4. End-to-End EMI Flow

1. Log a `₹20,000.00` expense on `ICICI Credit Card` (Limit `₹50,000.00`) → Available Credit = `₹30,000.00`.
2. Click **Convert to EMI** on that row, select 4 months at `0%` interest → `Active EMIs` shows `0 / 4 paid`, `Remaining Principal = ₹20,000.00`, `Available Credit` remains `₹30,000.00` (no double-counting).
3. Click **Pay EMI** and select `SBI Bank Account` → `Active EMIs` updates to `1 / 4 paid`, `Remaining Principal = ₹15,000.00`, `ICICI Credit Card` Available Credit restores to `₹35,000.00`, and `SBI Bank Account` decreases by `₹5,000.00`.
