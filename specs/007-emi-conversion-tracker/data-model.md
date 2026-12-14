# Data Model: Convert to EMI & Installment Tracker

**Feature**: `007-emi-conversion-tracker`  
**Date**: 2026-12-14

## Entities

### 1. `EMIPlan` (`backend/expenses/models.py`)
- `user`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="emi_plans")`
- `account`: `ForeignKey(PaymentAccount, on_delete=CASCADE, related_name="emi_plans")` (must be `credit_card` or `pay_later`)
- `source_transaction`: `OneToOneField(Transaction, on_delete=SET_NULL, null=True, blank=True, related_name="emi_plan")`
- `title`: `CharField(max_length=120, blank=True, default="")`
- `notes`: `TextField(blank=True, default="")`
- `principal_amount`: `DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])`
- `interest_rate`: `DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])`
- `processing_fee`: `DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])`
- `tenure_months`: `PositiveIntegerField(validators=[MinValueValidator(1)])`
- `monthly_emi`: `DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])`
- `start_date`: `DateField()`
- `status`: `CharField(max_length=16, choices=EMIStatus.choices, default=EMIStatus.ACTIVE)` (`"active"`, `"completed"`, `"cancelled"`)
- `created_at`: `DateTimeField(auto_now_add=True)`

### 2. `EMIInstallment` (`backend/expenses/models.py`)
- `emi_plan`: `ForeignKey(EMIPlan, on_delete=CASCADE, related_name="installments")`
- `installment_number`: `PositiveIntegerField()` (unique per `emi_plan`)
- `due_date`: `DateField()`
- `principal_component`: `DecimalField(max_digits=12, decimal_places=2)`
- `interest_component`: `DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))`
- `fee_component`: `DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))`
- `total_amount`: `DecimalField(max_digits=12, decimal_places=2)` (`principal + interest + fee`)
- `is_paid`: `BooleanField(default=False)`
- `paid_date`: `DateField(null=True, blank=True)`
- `paid_from_account`: `ForeignKey(PaymentAccount, on_delete=SET_NULL, null=True, blank=True, related_name="emi_payments_made")` (liquid account)
- `payment_transaction`: `ForeignKey(Transaction, on_delete=SET_NULL, null=True, blank=True, related_name="emi_installment_payments")` (records interest + fee outflow when `> 0`)

## Updated Balance & Credit Formulas

- **Credit / Pay-Later accounts** (`credit_card`, `pay_later`):
  - `unbilled_regular_spend = agg_outflows(emi_plan__isnull=True) - agg_inflows - agg_repayments_received`
  - `remaining_emi_principal = sum(EMIInstallment.principal_component where emi_plan__account=account and emi_plan__status='active' and is_paid=False)`
  - `used_amount = unbilled_regular_spend + remaining_emi_principal`
  - `available_credit = credit_limit - used_amount`
- **Liquid accounts** (`bank`, `wallet`, `gift_card`):
  - `current_balance = opening_balance + agg_inflows - agg_outflows - agg_repayments_paid - agg_emi_principal_paid`
  - (where `agg_outflows` includes any `payment_transaction` created for EMI interest + fee, and `agg_emi_principal_paid` sums `principal_component` of paid `EMIInstallment` rows funded from that liquid account).
