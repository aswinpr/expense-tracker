# API Contract: Analytics Endpoint

## `GET /api/transactions/analytics/`

- **Authentication**: Required (`Authorization: Bearer <access_token>`)
- **Query Parameters** (`TransactionFilter`): `date`, `start_date`, `end_date`, `month`, `year`, `payment_way`, `category`, `search`
- **Validation**: `400 Bad Request` if `start_date > end_date` or invalid filter values.

### Response `200 OK`

```json
{
  "kpi_summary": {
    "total_inflows": "52000.00",
    "total_outflows": "14250.50",
    "net_savings": "37749.50",
    "credit_usage": "3200.00",
    "average_daily_spend": "459.69",
    "highest_spending_day": {
      "date": "2026-12-12",
      "amount": "2400.00"
    },
    "top_category": {
      "id": 1,
      "name": "Food",
      "amount": "5400.00"
    },
    "most_used_payment_way": {
      "payment_way": "GPay UPI",
      "count": 14,
      "amount": "6850.50"
    }
  },
  "daily_series": [
    { "date": "2026-12-01", "outflows": "450.00", "inflows": "50000.00" },
    { "date": "2026-12-12", "outflows": "2400.00", "inflows": "0.00" }
  ],
  "monthly_series": [
    {
      "year": 2026,
      "month": 12,
      "label": "Dec 2026",
      "expenses": "14250.50",
      "inflows": "52000.00",
      "net": "37749.50"
    }
  ],
  "category_breakdown": [
    {
      "category_id": 1,
      "category_name": "Food",
      "amount": "5400.00",
      "percentage": "37.89",
      "count": 8
    }
  ],
  "payment_way_breakdown": [
    {
      "payment_way": "GPay UPI",
      "amount": "6850.50",
      "count": 14,
      "is_credit": false,
      "is_inflow": false
    },
    {
      "payment_way": "ICICI Credit Card",
      "amount": "3200.00",
      "count": 3,
      "is_credit": true,
      "is_inflow": false
    }
  ]
}
```
