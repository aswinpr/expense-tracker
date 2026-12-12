# Implementation Plan: Custom Payment Way Options

**Branch**: `004-custom-payment-ways` | **Date**: 2026-12-12 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/004-custom-payment-ways/spec.md)

## Summary

Add per-user custom Payment Way support by introducing `UserPaymentWay` (`user` FK, `name` max 50, `default_entry_type`, `created_at`, unique `(user, lower(name))`), altering `Transaction.payment_way` to `CharField(max_length=50)`, exposing `GET`/`POST` `/api/payment-ways/` returning the 11 built-in options merged with `request.user`'s custom options, updating `TransactionSerializer`, `TransactionFilter`, and `analytics.py`, and updating the plain-JavaScript React frontend (`.jsx`/`.js`) with inline `+ Add Custom` creation and filter/analytics integration.

## Technical Context

**Language/Version**: Python 3.12 (Backend), ES2022+ Plain JavaScript `.jsx`/`.js` (Frontend — per Constitution v1.1.0)

**Primary Dependencies**: Django 5.1, DRF, `django-filter`, PostgreSQL 16; React 18, Vite 5, Tailwind CSS, Recharts

**Testing**: `pytest` + `pytest-django` (`APITestCase`) and `npm run build` (`vite build`)

## Constitution Check

| Principle / Constraint | Status | Verification |
|------------------------|--------|--------------|
| Technology Stack: Plain JS Frontend (`.jsx`/`.js`, no TypeScript) | PASS | All frontend updates in `.jsx`/`.js` only |
| I. Exact Financial Precision & INR Formatting | PASS | Unchanged `Decimal(12, 2)` and `₹` formatting |
| III. Query Performance & Composite Indexing | PASS | Composite index `tx_user_date_pay_cat_idx` preserved |
| IV. Strict Validation & User Isolation | PASS | `TransactionSerializer` validates against 11 defaults + `request.user`'s `UserPaymentWay` rows |
| V. Automated Endpoint Testing | PASS | `test_payment_ways.py` covers `/api/payment-ways/`, validation, isolation, filtering, analytics, and CSV export |

## Project Structure

```text
backend/expenses/
├── models.py                    # Add UserPaymentWay, update Transaction.payment_way to CharField(50)
├── migrations/
│   └── 0003_userpaymentway_alter_transaction_payment_way.py
├── serializers.py               # Add UserPaymentWaySerializer, update TransactionSerializer validation & entry_type
├── filters.py                   # Update TransactionFilter.payment_way to CharFilter
├── analytics.py                 # Recognize custom Income payment ways in payment_way_breakdown
├── views.py                     # Add PaymentWayView (GET/POST /api/payment-ways/)
├── urls.py                      # Register /api/payment-ways/
└── tests/
    └── test_payment_ways.py     # Automated tests for custom payment ways

frontend/src/
├── api/expenses.js              # Add fetchPaymentWays() and createPaymentWay()
├── pages/DashboardPage.jsx      # Fetch merged paymentWays and pass to Modal, FilterBar, AnalyticsView
├── components/TransactionFormModal.jsx  # Render defaults + custom + "+ Add Custom" inline creator
├── components/FilterBar.jsx     # Populate Payment Way filter dropdown from paymentWays prop
└── components/analytics/AnalyticsView.jsx # Pass paymentWays to FilterBar
```

## Complexity Tracking

No constitution violations; no complexity exceptions required.
