# Research: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Feature**: `008-quick-entry-multi-filter`  
**Date**: 2026-12-14

## Decisions & Rationale

### 1. Multi-Value Comma-Separated Query Parameters in `django-filter`
- **Decision**: Extend `TransactionFilter` in `backend/expenses/filters.py` with custom `CharFilter(method=...)` handlers for `accounts` (comma-separated `PaymentAccount` IDs), `payment_ways` (comma-separated `payment_way` strings for legacy/unlinked entries), `categories` (comma-separated `UserCategory` IDs), `entry_type` (`expense`, `income`, `emi`), `min_amount`/`max_amount` (`NumberFilter`), and multi-field `search` (`notes`, `category__name`, `payment_way`).
- **Rationale**: Preserves 100% backward compatibility with existing single-value parameters (`category`, `payment_way`, `date`, `month`, `year`) while enabling arbitrary simultaneous multi-select combinations.

### 2. Returning `filtered_totals` Alongside Paginated `GET /api/transactions/`
- **Decision**: Override `TransactionViewSet.list` to compute `qs.aggregate(**_summary_annotations())` on the filtered queryset before pagination and include `"filtered_totals": { "count", "total_inflows", "total_outflows", "net_balance" }` in the paginated JSON response.
- **Rationale**: Eliminates the need for a second round-trip `summary` request on every keystroke/filter chip toggle while keeping exact `Decimal(12, 2)` PostgreSQL aggregation.

### 3. URLSearchParams State Synchronization
- **Decision**: Read initial filter state from `window.location.search` via `URLSearchParams` on `DashboardPage` mount and sync changes back via `window.history.replaceState` without full page reloads.
- **Rationale**: Zero external router dependency required; refreshing the browser or switching between Ledger and Analytics tabs preserves all active filters.
