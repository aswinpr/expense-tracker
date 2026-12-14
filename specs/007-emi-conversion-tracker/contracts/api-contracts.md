# API Contracts: Convert to EMI & Installment Tracker

**Feature**: `007-emi-conversion-tracker`  
**Date**: 2026-12-14

## 1. `POST /api/transactions/{id}/convert-to-emi/`

**Auth**: Required (JWT Bearer token, transaction owned by `request.user`, credit/pay-later expense, not already converted)

**Request**:
```json
{
  "tenure_months": 6,
  "interest_rate": "0.00",
  "processing_fee": "0.00",
  "start_date": "2026-12-15",
  "flat_monthly_emi": null,
  "title": "Laptop Purchase"
}
```

**Response `201 Created`**: Returns the created `EMIPlan` with nested `installments`, `paid_count`, `remaining_principal`, and `next_due_date`.

## 2. `GET /api/emis/` & `POST /api/emis/`

- **`GET /api/emis/`**: Lists `request.user`'s `EMIPlan` records (ordered by `-created_at`), each with nested `installments` array and computed summary fields (`paid_count`, `remaining_principal`, `next_due_date`, `account_name`).
- **`POST /api/emis/`**: Creates a new Credit Card / Pay-Later expense `Transaction` + `EMIPlan` + `EMIInstallment` schedule atomically.
  - Request includes `account` (or `payment_way`), `category`, `principal_amount` (or `amount`), `transaction_date`, `tenure_months`, `interest_rate`, `processing_fee`, `start_date`, `flat_monthly_emi`, `title`, `notes`.
  - Response `201 Created`: Created `EMIPlan` with `source_transaction` ID and nested `installments`.

## 3. `POST /api/emis/{id}/pay-installment/`

**Auth**: Required (JWT Bearer token, `EMIPlan` owned by `request.user`)

**Request**:
```json
{
  "installment_id": 12,
  "paid_from_account": 1,
  "paid_date": "2026-12-15"
}
```
(`installment_id` is optional — defaults to the earliest unpaid installment; `paid_from_account` is optional — if provided, must be a liquid account owned by `request.user`; `paid_date` defaults to today).

**Response `200 OK`**: Returns the updated `EMIPlan` (with updated `status`, `paid_count`, `remaining_principal`, `next_due_date`, and `installments`).
