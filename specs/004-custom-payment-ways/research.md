# Research & Technical Decisions: Custom Payment Way Options

**Feature**: `004-custom-payment-ways` | **Date**: 2026-12-12

## 1. Storing `Transaction.payment_way` as a Validated String

- **Decision**: Alter `Transaction.payment_way` from `CharField(max_length=32, choices=PaymentWay.choices)` to `CharField(max_length=50)` and enforce choice validation dynamically in `TransactionSerializer.validate_payment_way` against the 11 built-in `PaymentWay` constants plus `UserPaymentWay` rows owned by `request.user`.
- **Rationale**: Keeping `payment_way` as a `CharField` preserves existing data, preserves the composite index `tx_user_date_pay_cat_idx` on `(user, transaction_date, payment_way, category)`, avoids breaking existing `summary`/`analytics`/`export` queries, and allows per-user custom options without altering DB enum types on every user addition.
- **Alternatives Considered**:
  - Replacing `payment_way` with a nullable FK: Requires data migration of all existing string rows and rewriting `django-filter` / `analytics.py` grouping keys.

## 2. Merged `/api/payment-ways/` Endpoint

- **Decision**: Expose `GET /api/payment-ways/` and `POST /api/payment-ways/` (plus `DELETE /api/payment-ways/{id}/` for unused custom options). `GET` returns the 11 built-in defaults (`is_default: true`, `id: null`) followed by `request.user`'s `UserPaymentWay` rows (`is_default: false`).
- **Rationale**: A single merged endpoint lets both `TransactionFormModal.jsx` and `FilterBar.jsx` share one source of truth.

## 3. `TransactionFilter` & `Analytics` Alignment

- **Decision**: Update `TransactionFilter.payment_way` from `ChoiceFilter(choices=PaymentWay.choices)` to `CharFilter(field_name="payment_way", lookup_expr="exact")`, and update `analytics.py` to check `UserPaymentWay.default_entry_type == "income"` when computing `is_inflow` in `payment_way_breakdown`.
- **Rationale**: `ChoiceFilter` with static `PaymentWay.choices` would reject valid custom payment ways when filtering `/api/transactions/`, `/api/transactions/summary/`, `/api/transactions/export/`, or `/api/transactions/analytics/`.
