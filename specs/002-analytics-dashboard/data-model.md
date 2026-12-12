# Data Model: Interactive Analytics & Graphs Dashboard

**Feature**: `002-analytics-dashboard` | **Date**: 2026-12-12

## Schema Impact

No new database tables or migrations are required. Analytics reads directly from the existing `Transaction` and `UserCategory` models defined in [001-expense-tracker/data-model.md](file:///d:/project/expense-tracker/specs/001-expense-tracker/data-model.md), leveraging the composite index `tx_user_date_pay_cat_idx` on `(user, transaction_date, payment_way, category)`.

## Derived Read Model (`AnalyticsResponse`)

| Section | Fields | Precision / Rules |
|---------|--------|-------------------|
| `kpi_summary` | `total_inflows`, `total_outflows`, `net_savings`, `credit_usage`, `average_daily_spend`, `highest_spending_day`, `top_category`, `most_used_payment_way` | All monetary values `Decimal(12, 2)` formatted as strings; `null` for `highest_spending_day`/`top_category`/`most_used_payment_way` when no matching data |
| `daily_series` | `date` (`YYYY-MM-DD`), `outflows`, `inflows` | Ordered chronologically (`date ASC`); `Decimal(12, 2)` strings |
| `monthly_series` | `year`, `month`, `label`, `expenses`, `inflows`, `net` | 12 months padded when `year` is selected (without `month`); chronological otherwise |
| `category_breakdown` | `category_id`, `category_name`, `amount`, `percentage`, `count` | Outflows only, ordered by `amount DESC`; `percentage` `Decimal(5, 2)` string summing to `100.00` (when outflows > 0) |
| `payment_way_breakdown` | `payment_way`, `amount`, `count`, `is_credit`, `is_inflow` | Ordered by `amount DESC`; `is_credit=True` for `ICICI Credit Card` and `Amazon Pay Later` |
