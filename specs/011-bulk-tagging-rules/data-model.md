# Data Model: Bulk Selection & Merchant Auto-Tagging Rules

**Feature**: `011-bulk-tagging-rules`  
**Date**: 2026-12-16

## Schema Additions (`0007_merchant_tags_and_rules.py`)

### 1. `Transaction` Updates (`backend/expenses/models.py`)
- `merchant_tag`: `CharField(max_length=100, null=True, blank=True, db_index=True)`

### 2. `MerchantTagRule` (`backend/expenses/models.py`)
- `user`: `ForeignKey(AUTH_USER_MODEL, on_delete=CASCADE, related_name="merchant_rules")`
- `keyword`: `CharField(max_length=100)` — trimmed, non-empty, case-insensitive unique per user (`uniq_merchant_rule_lower_keyword`)
- `clean_merchant_name`: `CharField(max_length=100, blank=True, default="")`
- `category`: `ForeignKey(UserCategory, on_delete=SET_NULL, null=True, blank=True, related_name="merchant_rules")`
- `default_account`: `ForeignKey(PaymentAccount, on_delete=SET_NULL, null=True, blank=True, related_name="merchant_rules")`
- `is_active`: `BooleanField(default=True)`
- `created_at`: `DateTimeField(auto_now_add=True)`
