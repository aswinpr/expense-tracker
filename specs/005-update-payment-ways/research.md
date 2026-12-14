# Research: Update Default Payment Way Options

**Feature**: `005-update-payment-ways`  
**Date**: 2026-12-14

## Decisions & Rationale

### 1. Default Payment Way List & Legacy Enum Removal
- **Decision**: Replace the 11-item `PaymentWay` `TextChoices` with a 7-item `DEFAULT_PAYMENT_WAYS` list (`["SBI Bank Account", "Kotak Bank Account", "Amazon Pay Wallet", "Amazon Pay Later", "Amazon Gift Card", "ICICI Credit Card", "Flipkart Pay Later"]`) while keeping `INFLOW_PAYMENT_WAYS = frozenset({"Salary", "Send by Brother"})` for historical inflow classification.
- **Rationale**: `Transaction.payment_way` is already a `CharField(max_length=50)` without database-level `choices` constraint, so changing the Python constant requires zero database schema or data migrations and preserves 100% of existing rows.
- **Alternatives considered**: Keeping all 11 items in `PaymentWay` and hiding 4 in the UI. Rejected because the user explicitly wants the Add/Edit form defaults replaced with the 7 core accounts.

### 2. `GET /api/payment-ways/` Response Shape
- **Decision**: Return `{ "selectable_options": [...], "filter_options": [...] }` from `GET /api/payment-ways/`.
  - `selectable_options`: ordered list of option objects (`{ id, name, default_entry_type, is_default, created_at? }`) starting with the 7 `DEFAULT_PAYMENT_WAYS` (`id: null`, `is_default: true`, `default_entry_type: "expense"`) followed by the authenticated user's `UserPaymentWay` records (`is_default: false`).
  - `filter_options`: deduplicated list of strings starting with all names in `selectable_options` followed by any distinct `Transaction.payment_way` values for `request.user` not already in `selectable_options` (sorted alphabetically).
- **Rationale**: Separates form-entry choices from historical filter/analytics choices without losing metadata (`default_entry_type`, `is_default`) needed by the Add/Edit form.
- **Alternatives considered**: Returning a single merged flat array with an `is_historical` flag. Rejected because the user explicitly requested `selectable_options` and `filter_options` keys.

### 3. `TransactionSerializer` Validation for Legacy Records
- **Decision**: Validate `payment_way` in `TransactionSerializer.validate_payment_way`:
  1. Trim whitespace and reject empty or >50-character strings.
  2. Allow any value in `DEFAULT_PAYMENT_WAYS`, any `UserPaymentWay` owned by `request.user`, or any distinct historical `Transaction.payment_way` already saved by `request.user` (`filter_options`).
  3. When updating an existing transaction (`self.instance is not None`), if the existing record has a legacy `payment_way` (not in `DEFAULT_PAYMENT_WAYS` or `UserPaymentWay`), also allow any non-empty trimmed string up to 50 characters (including keeping `self.instance.payment_way` unchanged).
- **Rationale**: Prevents any edit to a legacy transaction (such as changing its amount, category, or notes) from failing validation, while still enforcing strict choice validation on new transactions.
- **Alternatives considered**: Only allowing `self.instance.payment_way` on update. Using `filter_options` + legacy-record guard handles both unchanged legacy edits and switching between historical values.

### 4. Credit & Pay-Later Aggregations
- **Decision**: Update `CREDIT_PAYMENT_WAYS` in `backend/expenses/models.py` (used by `views.py` summary annotations and `analytics.py` breakdown/exposure) and `CREDIT_WAYS` in `frontend/src/components/DailyGroupedList.jsx` (plus subtitle text in `SummaryCards.jsx`) to include `"ICICI Credit Card"`, `"Amazon Pay Later"`, and `"Flipkart Pay Later"`.
- **Rationale**: Centralizing `CREDIT_PAYMENT_WAYS` in `models.py` ensures `summary`, `analytics`, and `DailyGroupedList` badges stay synchronized.
- **Alternatives considered**: Hardcoding the 3 values separately in each view/aggregator. Rejected to avoid drift.

### 5. Frontend Dropdown Pre-selection for Legacy Edits
- **Decision**: In `TransactionFormModal.jsx`, consume `selectable_options` for the dropdown options, and if `initialData?.payment_way` is non-empty and not already present in `selectable_options`, include it as an option in the `<select>` so it remains pre-selected during editing.
- **Rationale**: HTML `<select>` drops or mis-renders values not present in `<option>` elements. Including the legacy value only when editing that record keeps the dropdown clean for new entries while guaranteeing zero-loss editing.
