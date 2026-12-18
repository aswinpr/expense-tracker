# Quickstart Validation: Importer Account / Payment Way Column Support

**Feature**: `015-importer-account-column`

## Validation Scenarios

1. Run `docker compose exec backend pytest` and verify all existing tests plus new importer account-column tests pass:
   - CSV / single-sheet Excel with `Account` / `Payment Way` / `Payment Mode` / `Payment Account` column mapping `"cash"`, `"In-Hand Cash"`, `"Kotak"`, `"ICICI"`, etc.
   - Custom `PaymentAccount` case-insensitive match.
   - Blank/absent column defaulting to `"SBI Bank Account"` (or `MerchantTagRule.default_account` when a rule matches).
   - Explicit `Account` preserved when a `MerchantTagRule` also matches (`merchant_tag` and `category_name` still applied).
   - `"ATM WDL"` debit still classified as `Transfer: SBI Bank Account -> In-Hand Cash`.
2. Verify `In-Hand Cash` balance deducts accurately after committing an imported `"In-Hand Cash"` expense.
