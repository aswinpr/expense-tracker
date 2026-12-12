# Quickstart & Validation Guide: Multi-Year Personal Expense Tracker

**Feature**: `001-expense-tracker` | **Date**: 2026-12-12

## Prerequisites

- Docker and Docker Compose installed
- Available ports: `5173` (frontend), `8000` (backend), `5432` (PostgreSQL, internal/mapped)

## 1. Start Stack with Docker Compose

From the repository root:

```bash
docker compose up --build -d
```

Verify all three services (`postgres`, `backend`, `frontend`) are running and healthy:

```bash
docker compose ps
```

## 2. Run Automated Backend Unit Tests

Execute the Django REST Framework test suite inside the `backend` container:

```bash
docker compose exec backend python manage.py test
```

**Expected Outcome**: All unit/API tests pass (covering JWT auth, per-user isolation, `Decimal(12, 2)` precision, strict `payment_way` and `UserCategory` validation, `django-filter` queries, daily/monthly/yearly summary aggregations, and CSV export).

## 3. Verify Multi-Year Persistence Across Restarts

1. Open the frontend at `http://localhost:5173`, register a user, and log a sample transaction (e.g., `₹450.00`, `Food`, `GPay UPI`, today's date).
2. Restart the containers without removing volumes:
   ```bash
   docker compose down
   docker compose up -d
   ```
3. Log back in and verify the previously entered transaction and daily/monthly/yearly totals remain intact.

## 4. End-to-End Validation Scenarios

- **Strict Validation**: Attempt to submit `0.00`, `-10.00`, `10.123`, or an invalid `payment_way` via API or UI; verify rejection (`400 Bad Request` / form error).
- **Custom Category**: Add a custom "For What" category (e.g., `Gifts`), verify it appears in the dropdown for that user only, and verify duplicate names are rejected.
- **Multi-Filter & Aggregation**: Combine `year`, `month`, `payment_way`, `category`, and `search` filters; verify daily groups, inflows (`Salary`, `Send by Brother`), outflows, net balance, and credit usage (`ICICI Credit Card`, `Amazon Pay Later`) match exact `₹` totals.
- **CSV Export**: Export filtered results and full-year records; verify downloaded CSV contains properly escaped columns (`Date,Amount (INR),For What,Payment Way,Flow Type,Note`).
