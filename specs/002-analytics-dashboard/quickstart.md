# Quickstart & Validation Guide: Analytics & Graphs Dashboard

**Feature**: `002-analytics-dashboard` | **Date**: 2026-12-12

## 1. Run Backend Analytics Tests

```bash
cd backend
python -m pytest expenses/tests/test_analytics.py -v
```

**Expected**: All tests pass, verifying `kpi_summary`, `daily_series`, `monthly_series` (12-month padding + multi-year), `category_breakdown` percentages, `payment_way_breakdown` credit flags, filter integration, empty states, and user isolation.

## 2. Build Frontend with Recharts

```bash
cd frontend
npm install
npm run build
```

## 3. End-to-End UI Validation

1. Log in at `http://localhost:5173` and switch to the **Analytics & Graphs** tab.
2. Verify it defaults to the current month and year and renders all 5 KPI cards in `₹`.
3. Click **Full Year** and **Multi-Year** scope toggles and verify all 4 charts update dynamically.
4. Select a future year (e.g., `2099`) with zero entries and verify clean empty states without errors.
