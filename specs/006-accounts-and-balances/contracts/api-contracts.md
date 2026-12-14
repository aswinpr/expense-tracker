# API Contracts: Accounts & Balances System

**Feature**: `006-accounts-and-balances`  
**Date**: 2026-12-14

## 1. `GET /api/accounts/`

**Auth**: Required (JWT Bearer token)

**Response `200 OK`**:
```json
{
  "accounts": [
    {
      "id": 1,
      "name": "SBI Bank Account",
      "account_category": "bank",
      "is_credit": false,
      "opening_balance": "25000.00",
      "credit_limit": null,
      "total_inflows": "5000.00",
      "total_outflows": "1200.00",
      "repayments_paid": "3500.00",
      "repayments_received": "0.00",
      "current_balance": "25300.00",
      "used_amount": null,
      "available_credit": null,
      "utilization_percent": null,
      "is_default": true,
      "created_at": "2026-12-14T16:00:00Z"
    },
    {
      "id": 5,
      "name": "ICICI Credit Card",
      "account_category": "credit_card",
      "is_credit": true,
      "opening_balance": "0.00",
      "credit_limit": "50000.00",
      "total_inflows": "0.00",
      "total_outflows": "1250.25",
      "repayments_paid": "0.00",
      "repayments_received": "0.00",
      "current_balance": null,
      "used_amount": "1250.25",
      "available_credit": "48749.75",
      "utilization_percent": "2.50",
      "is_default": true,
      "created_at": "2026-12-14T16:00:00Z"
    }
  ],
  "summary": {
    "total_liquid_cash": "25300.00",
    "total_credit_dues": "1250.25"
  }
}
```

## 2. `POST /api/accounts/`

**Auth**: Required (JWT Bearer token)

**Request**:
```json
{
  "name": "HDFC Credit Card",
  "account_category": "credit_card",
  "credit_limit": "100000.00"
}
```
(Or for liquid account: `account_category` in `["bank", "wallet", "gift_card"]` with optional `opening_balance`).

**Response `201 Created`**: Returns the created account object with computed `current_balance` / `used_amount` / `available_credit`.

## 3. `PATCH /api/accounts/{id}/`

**Auth**: Required (JWT Bearer token, strictly owned by `request.user`)

**Request**:
```json
{
  "opening_balance": "30000.00"
}
```
or
```json
{
  "credit_limit": "75000.00"
}
```

**Response `200 OK`**: Updated account object with recomputed `current_balance` / `available_credit`.

## 4. `POST /api/accounts/{id}/repay/`

**Auth**: Required (JWT Bearer token)

**Request**:
```json
{
  "amount": "3500.00",
  "repayment_date": "2026-12-14",
  "source_account": 1,
  "notes": "December bill payment"
}
```
(`source_account` is optional; if provided, must be a liquid account owned by `request.user`).

**Response `201 Created`**:
```json
{
  "id": 1,
  "credit_account": 5,
  "credit_account_name": "ICICI Credit Card",
  "source_account": 1,
  "source_account_name": "SBI Bank Account",
  "amount": "3500.00",
  "repayment_date": "2026-12-14",
  "notes": "December bill payment",
  "created_at": "2026-12-14T16:30:00Z"
}
```

## 5. `GET /api/payment-ways/` Integration

- `selectable_options` includes the 7 defaults + custom `UserPaymentWay` entries + any custom `PaymentAccount` names created via `/api/accounts/` (deduplicated) so custom accounts are immediately selectable in the Add/Edit Transaction dropdown.
