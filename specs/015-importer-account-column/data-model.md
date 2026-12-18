# Data Model: Importer Account / Payment Way Column Support

**Feature**: `015-importer-account-column`
**Date**: 2026-12-19

## No Schema Changes Required

This feature uses existing models (`PaymentAccount`, `UserPaymentWay`, `Transaction`, `MerchantTagRule`) without database migrations.

### Mapping Table (`IMPORT_ACCOUNT_ALIASES`)

| Normalized Input (`raw.strip().lower()`) | Canonical `PaymentAccount.name` |
|---|---|
| `in-hand cash`, `in hand cash`, `cash` | `In-Hand Cash` |
| `sbi`, `sbi bank`, `sbi bank account` | `SBI Bank Account` |
| `kotak`, `kotak bank`, `kotak bank account` | `Kotak Bank Account` |
| `amazon wallet`, `amazon pay wallet` | `Amazon Pay Wallet` |
| `amazon gift card`, `gift card`, `gift cards` | `Amazon Gift Card` |
| `amazon pay later` | `Amazon Pay Later` |
| `icici`, `icici credit card` | `ICICI Credit Card` |
| `flipkart pay later` | `Flipkart Pay Later` |

Fallback when not in `IMPORT_ACCOUNT_ALIASES`:
1. Exact case-insensitive match against the user's `PaymentAccount` names.
2. Exact case-insensitive match against the user's `UserPaymentWay` names.
3. Default `"SBI Bank Account"` (`explicit_account = False`).
