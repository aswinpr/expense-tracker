# Data Model: Inter-Account Transfers, Split Payments & Multi-Sheet Statement Importer

**Feature**: `010-transfers-and-importer`  
**Date**: 2026-12-16

## Schema Additions (`0006_transfers_splits_external_ref.py`)

### 1. `Transaction` Updates (`backend/expenses/models.py`)
- `EntryType`: Add `TRANSFER = "transfer", "Transfer"`
- `category`: Altered to `null=True, blank=True` (required for `expense`/`income`, optional for `transfer`)
- `destination_account`: `ForeignKey(PaymentAccount, on_delete=SET_NULL, null=True, blank=True, related_name="incoming_transfers")`
- `external_ref`: `CharField(max_length=128, null=True, blank=True, db_index=True)`
- Constraint: `UniqueConstraint(fields=["user", "external_ref"], condition=Q(external_ref__isnull=False), name="uniq_tx_user_external_ref")`

### 2. `TransactionSplit` (`backend/expenses/models.py`)
- `transaction`: `ForeignKey(Transaction, on_delete=CASCADE, related_name="splits")`
- `account`: `ForeignKey(PaymentAccount, on_delete=CASCADE, related_name="transaction_splits")`
- `amount`: `DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])`

## Updated Balance & Credit Formulas

- **Liquid accounts** (`bank`, `wallet`, `gift_card`):
  `current_balance = opening_balance + agg_inflows + agg_splits_in + agg_transfers_in - agg_outflows - agg_splits_out - agg_transfers_out - agg_repayments_paid - agg_emi_principal_paid`
- **Credit / Pay-Later accounts** (`credit_card`, `pay_later`):
  `used_amount = (agg_outflows + agg_splits_out) - (agg_inflows + agg_splits_in + agg_repayments_received + agg_transfers_in) + agg_emi_principal`
  `available_credit = credit_limit - used_amount`
