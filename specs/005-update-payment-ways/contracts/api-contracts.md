# API Contracts: Update Default Payment Way Options

**Feature**: `005-update-payment-ways`  
**Date**: 2026-12-14

## 1. `GET /api/payment-ways/`

**Auth**: Required (JWT Bearer token)

**Response `200 OK`**:
```json
{
  "selectable_options": [
    {
      "id": null,
      "name": "SBI Bank Account",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "Kotak Bank Account",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "Amazon Pay Wallet",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "Amazon Pay Later",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "Amazon Gift Card",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "ICICI Credit Card",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": null,
      "name": "Flipkart Pay Later",
      "default_entry_type": "expense",
      "is_default": true
    },
    {
      "id": 12,
      "name": "Cash",
      "default_entry_type": "expense",
      "is_default": false,
      "created_at": "2026-12-14T10:00:00Z"
    }
  ],
  "filter_options": [
    "SBI Bank Account",
    "Kotak Bank Account",
    "Amazon Pay Wallet",
    "Amazon Pay Later",
    "Amazon Gift Card",
    "ICICI Credit Card",
    "Flipkart Pay Later",
    "Cash",
    "GPay UPI",
    "Salary"
  ]
}
```

- `selectable_options`: The 7 `DEFAULT_PAYMENT_WAYS` in exact order, followed by `request.user`'s `UserPaymentWay` records ordered by `name`.
- `filter_options`: Deduplicated list of payment way names starting with `selectable_options` names in order, followed by any distinct `Transaction.payment_way` values belonging to `request.user` not already present (sorted alphabetically).

## 2. `POST /api/payment-ways/`

**Auth**: Required (JWT Bearer token)

**Request**:
```json
{
  "name": "Cash",
  "default_entry_type": "expense"
}
```

**Response `201 Created`**:
```json
{
  "id": 12,
  "name": "Cash",
  "default_entry_type": "expense",
  "is_default": false,
  "created_at": "2026-12-14T10:00:00Z"
}
```

- Rejects (`400 Bad Request`) if `name` matches any of the 7 `DEFAULT_PAYMENT_WAYS` or any existing `UserPaymentWay` for `request.user` (case-insensitive, trimmed).

## 3. `POST /api/transactions/` & `PATCH /api/transactions/{id}/`

- `POST`: `payment_way` must be in `filter_options` (the 7 defaults, user's `UserPaymentWay`, or user's historical `Transaction.payment_way` values). Unrecognized values return `400 Bad Request`.
- `PATCH` / `PUT`: Allows any value in `filter_options`, and when editing a legacy record whose `payment_way` is not in `DEFAULT_PAYMENT_WAYS` or `UserPaymentWay`, allows any non-empty trimmed string up to 50 characters.

## 4. `GET /api/transactions/summary/` & `GET /api/transactions/analytics/`

- `credit_usage` (in `summary` overall, `daily_totals`, `monthly_totals`, `yearly_totals`) and `credit_exposure` / `is_credit` (in `analytics`) aggregate transactions where `payment_way` is in `{"ICICI Credit Card", "Amazon Pay Later", "Flipkart Pay Later"}`.
- All amounts returned as two-decimal strings formatted for `INR` (`₹`).
