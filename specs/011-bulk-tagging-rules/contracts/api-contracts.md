# API Contracts: Bulk Selection & Merchant Auto-Tagging Rules

**Feature**: `011-bulk-tagging-rules`  
**Date**: 2026-12-16

## 1. `POST /api/transactions/bulk-update/`

**Request**:
```json
{
  "transaction_ids": [101, 102],
  "apply_to_filtered": false,
  "filters": {},
  "category_id": 2,
  "merchant_tag": "COCO Maradu",
  "account_id": 1,
  "note_mode": "append",
  "note_text": "Fuel",
  "save_rule_keyword": "COCO MAR"
}
```
**Response `200 OK`**:
```json
{
  "updated_count": 2,
  "rule_saved": true
}
```

## 2. `POST /api/transactions/bulk-delete/`

**Request**: `{ "transaction_ids": [101, 102], "apply_to_filtered": false, "filters": {} }`  
**Response `200 OK`**: `{ "deleted_count": 2 }`

## 3. `/api/merchant-rules/` (`GET`, `POST`, `PATCH`, `DELETE`)

Standard user-scoped DRF `ModelViewSet` returning `{ id, keyword, clean_merchant_name, category, category_name, default_account, default_account_name, is_active, created_at }`.
