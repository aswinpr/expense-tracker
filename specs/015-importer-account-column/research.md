# Research: Importer Account / Payment Way Column Support

**Feature**: `015-importer-account-column`
**Date**: 2026-12-19

## Decisions & Rationale

### 1. Alias & Custom Account Resolution (`resolve_account_from_column`)
- **Decision**: Implement `resolve_account_from_column(raw_value, user_accounts, user_payment_ways=None)` in `backend/expenses/importer.py`. Normalize `raw_value` by trimming whitespace and lowercasing, check a static `IMPORT_ACCOUNT_ALIASES` dictionary for the 8 core accounts, then check `user_accounts` (keyed by `name.lower()`) and optional `user_payment_ways` (keyed by `name.lower()`). Return `(canonical_name, was_explicitly_matched)` or `("SBI Bank Account", False)` when blank/unrecognized.
- **Rationale**: Tracking whether the column explicitly matched a value lets `parse_statement_workbook` avoid overwriting an explicit `Account` cell with a `MerchantTagRule.default_account`, while still allowing `MerchantTagRule.default_account` to fill in blank/absent `Account` cells.
- **Alternatives Considered**: Overwriting `Account` unconditionally with `MerchantTagRule.default_account`; rejected because if a user explicitly wrote `"In-Hand Cash"` in their Excel `Account` column, a generic merchant rule for e.g. `"Coffee"` shouldn't silently move it back to `"SBI Bank Account"`.

### 2. Column Header Detection
- **Decision**: Use `_pick(row, "account", "payment_way", "payment_mode", "payment_account")` inside `_parse_all_transactions`, leveraging the existing `_norm_header` helper (`re.sub(r"[^a-z0-9]+", "_", ...)`).
- **Rationale**: `_norm_header` already turns `"Account"`, `"Payment Way"`, `"Payment Mode"`, and `"Payment Account"` into `"account"`, `"payment_way"`, `"payment_mode"`, and `"payment_account"` case-insensitively.

### 3. Transfer Classification Precedence
- **Decision**: Keep `_classify_sbi_transfer(desc, is_credit)` running before standard Expense/Income account assignment so `"atm wdl"` / `"atm cash"` debits continue routing as `Transfer: SBI Bank Account -> In-Hand Cash`.
- **Rationale**: Preserves 100% backward compatibility with existing SBI bank statement imports.
