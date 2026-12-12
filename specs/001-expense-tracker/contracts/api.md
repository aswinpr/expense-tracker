# API Contracts: Multi-Year Personal Expense Tracker

**Base URL**: `/api` | **Auth**: `Authorization: Bearer <access_token>` (except `/api/auth/register/`, `/api/auth/login/`, `/api/auth/refresh/`, `/api/health/`)

## 1. Authentication Endpoints

### `POST /api/auth/register/`
- **Request**: `{ "username": "aswin", "email": "aswin@example.com", "password": "..." }`
- **Response `201 Created`**: `{ "user": { "id": 1, "username": "aswin", "email": "aswin@example.com" }, "access": "<jwt>", "refresh": "<jwt>" }`
- **Errors**: `400 Bad Request` on duplicate username/email or weak password.

### `POST /api/auth/login/`
- **Request**: `{ "username": "aswin", "password": "..." }`
- **Response `200 OK`**: `{ "user": { "id": 1, "username": "aswin", "email": "aswin@example.com" }, "access": "<jwt>", "refresh": "<jwt>" }`
- **Errors**: `401 Unauthorized` on invalid credentials.

### `POST /api/auth/refresh/`
- **Request**: `{ "refresh": "<jwt>" }`
- **Response `200 OK`**: `{ "access": "<jwt>" }`

### `GET /api/auth/me/`
- **Response `200 OK`**: `{ "id": 1, "username": "aswin", "email": "aswin@example.com" }`

## 2. Category ("For What") Endpoints

### `GET /api/categories/`
- **Response `200 OK`**: List of all system default categories (`is_default: true`) + authenticated user's custom categories (`is_default: false`), ordered by `is_default DESC, name ASC`.
```json
[
  { "id": 1, "name": "Food", "is_default": true },
  { "id": 11, "name": "Gifts", "is_default": false }
]
```

### `POST /api/categories/`
- **Request**: `{ "name": "Gifts" }`
- **Response `201 Created`**: `{ "id": 11, "name": "Gifts", "is_default": false }`
- **Errors**: `400 Bad Request` if empty or case-insensitive duplicate of any default or user-owned category.

### `DELETE /api/categories/{id}/`
- **Response `204 No Content`** if owned by `request.user`, `is_default=false`, and unreferenced by transactions.
- **Errors**: `403`/`404` if not owned or default; `409 Conflict` / `400` if referenced by existing transactions.

## 3. Transaction Endpoints

### `GET /api/transactions/`
- **Query Parameters (`django-filter`)**:
  - `date`: Exact `YYYY-MM-DD`
  - `start_date`: Inclusive `YYYY-MM-DD` (`transaction_date__gte`)
  - `end_date`: Inclusive `YYYY-MM-DD` (`transaction_date__lte`)
  - `month`: Integer `1..12` (`transaction_date__month`)
  - `year`: Integer e.g. `2026` (`transaction_date__year`)
  - `payment_way`: Exact payment way string (must be one of the 11 choices)
  - `category`: `UserCategory` ID
  - `search`: Case-insensitive substring match in `notes` (`notes__icontains`)
- **Validation**: Returns `400 Bad Request` if `start_date > end_date` or invalid filter values.
- **Response `200 OK`**:
```json
{
  "count": 2,
  "results": [
    {
      "id": 42,
      "amount": "450.00",
      "transaction_date": "2026-12-12",
      "category": 1,
      "category_name": "Food",
      "payment_way": "GPay UPI",
      "entry_type": "expense",
      "notes": "Lunch",
      "created_at": "2026-12-12T06:30:00Z",
      "updated_at": "2026-12-12T06:30:00Z"
    }
  ]
}
```

### `POST /api/transactions/`
- **Request**:
```json
{
  "amount": "450.00",
  "transaction_date": "2026-12-12",
  "category": 1,
  "payment_way": "GPay UPI",
  "notes": "Lunch"
}
```
- **Response `201 Created`**: Created transaction object.
- **Errors**: `400 Bad Request` on `amount <= 0`, `> 2` decimal places, invalid `payment_way`, or `category` not belonging to defaults/user.

### `GET /api/transactions/{id}/`, `PATCH /api/transactions/{id}/`, `PUT /api/transactions/{id}/`, `DELETE /api/transactions/{id}/`
- Scoped strictly to `user=request.user`; returns `404 Not Found` for other users' records.

## 4. Aggregation & Summary Endpoints

### `GET /api/transactions/summary/`
- Accepts the same `django-filter` query parameters (`date`, `start_date`, `end_date`, `month`, `year`, `payment_way`, `category`, `search`).
- **Response `200 OK`**:
```json
{
  "total_inflows": "50000.00",
  "total_outflows": "12450.50",
  "net_balance": "37549.50",
  "credit_usage": "3200.00",
  "daily_totals": [
    {
      "date": "2026-12-12",
      "inflows": "0.00",
      "outflows": "450.00",
      "net": "-450.00",
      "credit_usage": "0.00",
      "count": 1
    }
  ],
  "monthly_totals": [
    {
      "year": 2026,
      "month": 12,
      "inflows": "50000.00",
      "outflows": "12450.50",
      "net": "37549.50",
      "credit_usage": "3200.00",
      "count": 15
    }
  ],
  "yearly_totals": [
    {
      "year": 2026,
      "inflows": "50000.00",
      "outflows": "12450.50",
      "net": "37549.50",
      "credit_usage": "3200.00",
      "count": 15
    }
  ]
}
```

## 5. CSV Export Endpoint

### `GET /api/transactions/export/`
- Accepts the same `django-filter` query parameters (including `?year=2026` for full-year export or combined filters for filtered export).
- **Response `200 OK`**:
  - `Content-Type: text/csv; charset=utf-8`
  - `Content-Disposition: attachment; filename="expenses_export.csv"`
  - Columns: `Date,Amount (INR),For What,Payment Way,Flow Type,Note`

## 6. Healthcheck Endpoint

### `GET /api/health/`
- Unauthenticated `200 OK` `{ "status": "ok" }` for container readiness checks.
