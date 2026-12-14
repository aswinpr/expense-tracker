# Research: Convert to EMI & Installment Tracker

**Feature**: `007-emi-conversion-tracker`  
**Date**: 2026-12-14

## Decisions & Rationale

### 1. Preventing Double-Counting Across Credit Limits & Ledger Outflows
- **Decision**:
  1. In `PaymentAccount` credit aggregations (`_annotated_accounts_queryset`), `agg_outflows` excludes `Transaction` rows that have an active/associated `EMIPlan` (`emi_plan__isnull=True`), while `agg_emi_principal` sums `EMIInstallment.principal_component` across unpaid installments (`is_paid=False`, `emi_plan__status='active'`).
  2. When an `EMIInstallment` is marked paid from a liquid bank/wallet account, `agg_emi_principal_paid` deducts `principal_component` from the paying bank account's `current_balance` without creating a duplicate principal `Transaction`; if `interest_component + fee_component > 0`, a separate `Transaction` (`payment_transaction`) is created on the paying liquid account for `interest + fee` only.
- **Rationale**: The original purchase `Transaction` (`₹20,000`) already represents the principal outflow in `Summary`/`Analytics`. Excluding it from `agg_outflows` on the credit card prevents double-counting it alongside `Remaining EMI Principal`, and deducting only `principal_component` via `emi_principal_paid` + logging `interest + fee` as a separate `Transaction` ensures `Summary.total_outflows = ₹20,000 + interest + fee`, `SBI Bank Account` drops by `principal + interest + fee`, and `ICICI Credit Card` `available_credit` restores by `principal`.
- **Alternatives considered**: Deleting `source_transaction` on EMI conversion. Rejected because it destroys historical purchase records and violates backward compatibility.

### 2. Amortization & Exact Paisa Rounding
- **Decision**: Compute schedules in Python `decimal.Decimal` (`ROUND_HALF_UP` to `0.01`), supporting:
  - `0%` No-Cost EMI (even principal division, remainder absorbed in final installment)
  - Reducing-balance `interest_rate > 0` (% p.a., `r = rate / 1200`), final installment principal = remaining principal
  - Optional `flat_monthly_emi` override, splitting principal evenly and computing `interest_component = max(0, flat_monthly_emi - principal_component)`
  - Optional `processing_fee` attached to installment #1's `fee_component`
- **Rationale**: Guarantees `sum(principal_component) == principal_amount` to the exact paisa (`0.01`) with zero floating-point drift.

### 3. Month-Stepping for Due Dates
- **Decision**: Advance `start_date` by `i - 1` calendar months using `calendar.monthrange(year, month)` day clamping (e.g., `2026-01-31` + 1 month → `2026-02-28`).
- **Rationale**: Avoids `ValueError` on month-end dates without needing external dependencies like `dateutil`.
