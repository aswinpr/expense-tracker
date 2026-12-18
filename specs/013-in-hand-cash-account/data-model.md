# Data Model: In-Hand Cash Core Account & ATM Withdrawal Transfers

**Feature**: `013-in-hand-cash-account`  
**Date**: 2026-12-18

## Schema Updates (`0008_in_hand_cash_account.py`)

- `AccountCategory`: `"bank"`, `"wallet"`, `"gift_card"`, `"cash"`, `"credit_card"`, `"pay_later"`
- `LIQUID_ACCOUNT_CATEGORIES`: `{"bank", "wallet", "gift_card", "cash"}`
- `DEFAULT_ACCOUNTS` (8 total):
  1. `"SBI Bank Account"` (`bank`)
  2. `"Kotak Bank Account"` (`bank`)
  3. `"Amazon Pay Wallet"` (`wallet`)
  4. `"Amazon Gift Card"` (`gift_card`)
  5. `"In-Hand Cash"` (`cash`)
  6. `"ICICI Credit Card"` (`credit_card`)
  7. `"Amazon Pay Later"` (`pay_later`)
  8. `"Flipkart Pay Later"` (`pay_later`)
- `DEFAULT_PAYMENT_WAYS`: Includes all 8 core account names above.
