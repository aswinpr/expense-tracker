# API Contract: Payment Ways

**Auth**: Required (`Authorization: Bearer <access_token>`)

## `GET /api/payment-ways/`

Returns the 11 built-in options followed by `request.user`'s custom `UserPaymentWay` options:

```json
[
  { "id": null, "name": "GPay UPI", "default_entry_type": "expense", "is_default": true },
  { "id": null, "name": "Salary", "default_entry_type": "income", "is_default": true },
  { "id": 1, "name": "HDFC Credit Card", "default_entry_type": "expense", "is_default": false }
]
```

## `POST /api/payment-ways/`

- **Request**: `{ "name": "HDFC Credit Card", "default_entry_type": "expense" }` (`default_entry_type` optional, defaults to `"expense"`)
- **Response `201 Created`**: `{ "id": 1, "name": "HDFC Credit Card", "default_entry_type": "expense", "is_default": false, "created_at": "..." }`
- **Errors**: `400 Bad Request` on empty name, `> 50` chars, or case-insensitive duplicate of any built-in or user-owned payment way.
