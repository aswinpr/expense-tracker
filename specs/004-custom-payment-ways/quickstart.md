# Quickstart & Validation Guide: Custom Payment Way Options

**Feature**: `004-custom-payment-ways` | **Date**: 2026-12-12

## 1. Apply Migrations & Run Backend Tests

```bash
cd backend
python manage.py migrate
python -m pytest -v
```

## 2. Build Frontend

```bash
cd frontend
npm run build
```

## 3. End-to-End Validation

1. Open the Add Expense modal, select **+ Add Custom** at the bottom of the Payment Way dropdown, enter `HDFC Credit Card` (Expense) or `Freelance` (Income), and save.
2. Confirm the new option is auto-selected and appears in the Ledger/Analytics Payment Way filter dropdown, CSV export, and Analytics Payment Way chart.
