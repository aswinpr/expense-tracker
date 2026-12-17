# Research: Bulk Selection & Merchant Auto-Tagging Rules

**Feature**: `011-bulk-tagging-rules`  
**Date**: 2026-12-16

## Decisions & Rationale

### 1. Explicit IDs vs. `apply_to_filtered` Bulk Operations
- **Decision**: Support both explicit `transaction_ids` and `apply_to_filtered: true` (passing the active `filters` dictionary through `TransactionFilter`) in `POST /api/transactions/bulk-update/` and `POST /api/transactions/bulk-delete/`.
- **Rationale**: Allows selecting all 15+ matching rows across paginated pages in one atomic backend operation without needing to fetch every page on the client.

### 2. Longest-Keyword-First Rule Matching
- **Decision**: `find_matching_merchant_rule(user, text)` orders active `MerchantTagRule` rows for `user` by descending keyword length (`-Length("keyword")`) and returns the first case-insensitive substring match.
- **Rationale**: Ensures specific keywords (e.g., `"COCO MARADU"`) take precedence over shorter substrings (e.g., `"COCO"`).

### 3. Preserving Amounts, Dates, and Split/EMI Integrity on Bulk Update
- **Decision**: `bulk_update` executes inside `transaction.atomic()`, never mutates `amount` or `transaction_date`, and skips `account` reassignment on transactions that have `splits` or an active `emi_plan` (unless compatible).
- **Rationale**: Guarantees 100% financial integrity and zero accidental balance corruption during bulk category/merchant-tag updates.
