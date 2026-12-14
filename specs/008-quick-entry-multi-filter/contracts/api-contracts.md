# API Contracts: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Feature**: `008-quick-entry-multi-filter`  
**Date**: 2026-12-14

## `GET /api/transactions/`

**Query Parameters** (all optional, combinable simultaneously):
- `accounts`: e.g. `1,5`
- `payment_ways`: e.g. `SBI Bank Account,GPay UPI`
- `categories`: e.g. `2,4`
- `entry_type`: `expense` | `income` | `emi`
- `start_date` / `end_date`: `YYYY-MM-DD`
- `min_amount` / `max_amount`: decimal strings (e.g. `500.00`)
- `search`: keyword matching `notes`, `category.name`, or `payment_way`
- Legacy single-value params (`date`, `month`, `year`, `category`, `payment_way`) remain supported.

**Response `200 OK`**:
```json
{
  "count": 12,
  "next": null,
  "previous": null,
  "filtered_totals": {
    "count": 12,
    "total_inflows": "5000.00",
    "total_outflows": "1250.50",
    "net_balance": "3749.50"
  },
  "results": [ ... ]
}
```
