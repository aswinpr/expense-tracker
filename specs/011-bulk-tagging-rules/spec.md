# Feature Specification: Bulk Selection & Merchant Auto-Tagging Rules

**Feature Branch**: `011-bulk-tagging-rules`

**Created**: 2026-12-16

**Status**: Draft

**Input**: User description: "Add Bulk Selection & Post-Entry Merchant Tagging (with reusable auto-tagging rules) to the Expense Tracker so raw bank/UPI merchant strings like "COCO MAR" can be selected in bulk after entry or import and tagged with clean Category, Merchant Name, Notes, or Payment Account in one action.

Functional Requirements:
1. Multi-Row Selection & Floating Bulk Action Bar:
   - Add row selection checkboxes to the Transactions table/list along with a header "Select All on Page" checkbox and a "Select All Matching Current Filter (N entries)" banner when filtered (e.g., searching "COCO MAR").
   - When 1 or more rows are selected, display a sticky floating Bulk Action Bar showing selected count and one-click bulk editors for:
     * Category ("For What" — e.g., Fuel, Food, Travel, Bills & Recharge)
     * Clean Merchant / Tag Name (e.g., tagging raw "COCO MAR" as "COCO Maradu")
     * Payment Account (e.g., reassigning legacy rows to SBI Bank Account or Kotak Bank Account)
     * Append or Replace Note
     * Bulk Delete (with confirmation)
2. Reusable Merchant Auto-Tag Rules:
   - Include a "Save as auto-tag rule for future entries" checkbox inside the Bulk Tag modal (mapping a case-insensitive keyword like "COCO MAR" -> Category "Fuel" + Merchant Tag "COCO Maradu").
   - Automatically apply active MerchantTagRules during Quick-Entry and Excel/CSV statement imports, and provide a small "Manage Auto-Tag Rules" drawer to view, edit, or delete saved rules.
3. Backward Compatibility: Preserve all existing transaction amounts, dates, and account balances accurately when bulk-updating tags or categories."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Multi-Row Selection & Floating Bulk Action Bar (Priority: P1)

An authenticated user viewing the transaction ledger can select individual rows using checkboxes, toggle **Select All on Page**, or click a **Select All Matching Current Filter (N entries)** banner when a filter (such as searching `COCO MAR`) is active. Whenever 1 or more entries are selected, a sticky floating **Bulk Action Bar** appears showing the selected count and one-click bulk actions to update `Category ("For What")`, `Merchant / Tag Name` (e.g., tagging raw `COCO MAR` as `COCO Maradu`), `Payment Account`, `Note` (append or replace), or **Bulk Delete** (with confirmation).

**Why this priority**: Cleaning up dozens of raw bank/UPI narration entries after importing statements is tedious one-by-one; bulk selection and editing turns a 20-minute chore into a 5-second action.

**Independent Test**: Can be fully tested by filtering for `"COCO MAR"`, clicking `Select All Matching Current Filter`, applying Category `Fuel` + Merchant Tag `COCO Maradu`, and verifying all matching rows update in one request while amounts, dates, and account balances remain intact.

**Acceptance Scenarios**:

1. **Given** a user searches for `COCO MAR` and sees 15 matching transactions across pages, **When** they check `Select All on Page` and click `Select All Matching Current Filter (15 entries)`, **Then** all 15 matching transactions are targeted for the bulk action.
2. **Given** 1 or more transactions are selected, **When** the user opens Bulk Tag / Edit and sets Category to `Fuel` and Merchant Tag to `COCO Maradu` (or appends/replaces Notes, or reassigns Payment Account), **Then** all selected transactions update atomically without altering their amounts or dates.
3. **Given** selected transactions are deleted via `Bulk Delete`, **When** the user confirms the deletion, **Then** all selected transactions are removed and account balances and summary totals update immediately.

---

### User Story 2 - Reusable Merchant Auto-Tag Rules (Priority: P1)

Inside the Bulk Tag modal, the user can check **Save as auto-tag rule for future entries** (mapping a case-insensitive keyword such as `COCO MAR` to Category `Fuel`, clean Merchant Tag `COCO Maradu`, and optional Note/Account). Saved rules apply automatically during both Quick-Entry and Excel/CSV statement imports, and a **Manage Auto-Tag Rules** drawer allows viewing, editing, toggling, or deleting saved rules.

**Why this priority**: Saving a rule once prevents the user from ever having to manually re-tag recurring merchants on future statement imports or quick entries.

**Independent Test**: Can be fully tested by saving a rule (`"COCO MAR"` → Category `Fuel`, Merchant Tag `COCO Maradu`), then logging a Quick-Entry or importing a statement row containing `"UPI/COCO MAR/1234"`, and verifying the new entry automatically receives Category `Fuel` and Merchant Tag `COCO Maradu`.

**Acceptance Scenarios**:

1. **Given** the user saves a rule mapping keyword `COCO MAR` to Category `Fuel` and Merchant Tag `COCO Maradu`, **When** a new transaction or imported statement row has description/note matching `coco mar` (case-insensitive), **Then** its Category defaults/maps to `Fuel` and its Merchant Tag is set to `COCO Maradu` automatically.
2. **Given** the user opens the `Manage Auto-Tag Rules` drawer, **When** they edit a rule's keyword/category/merchant tag or delete a rule, **Then** changes persist privately to their account and affect only future entries/imports.

---

### User Story 3 - Backward Compatibility & Per-User Isolation (Priority: P1)

All existing transactions, amounts, dates, account balances, and credit limits remain 100% intact when bulk-updating categories or merchant tags, and all bulk mutations and auto-tag rules are strictly isolated per user.

**Why this priority**: Bulk operations must never corrupt historical financial totals or affect another user's records.

**Independent Test**: Can be fully tested by bulk-updating categories/merchant tags on historical transactions and verifying `Total Inflows`, `Total Outflows`, and `Current Balance` values remain identical, and verifying User B cannot bulk-edit or view User A's transactions or rules.

**Acceptance Scenarios**:

1. **Given** a user bulk-updates Category and Merchant Tag on existing transactions, **When** summaries and account balances are refreshed, **Then** transaction amounts, dates, and account balances remain identical.
2. **Given** User A creates an auto-tag rule `COCO MAR`, **When** User B imports or logs a transaction with `COCO MAR` or attempts to bulk-edit User A's transaction IDs, **Then** User A's rule does not apply to User B and User B cannot mutate User A's records.

---

### Edge Cases

- What happens if a user selects `Bulk Update` with no fields changed (all inputs left blank/unchanged)? The system warns or disables submit until at least one field (`Category`, `Merchant Tag`, `Payment Account`, or `Note`) is specified.
- What happens if a user bulk-reassigns `Payment Account` on a transaction that was previously converted to EMI? The system preserves existing EMI links or prevents invalid non-credit reassignment on active EMI transactions.
- What happens if two auto-tag rules match the same narration string? The system applies the most specific (longest keyword) or highest-priority active rule deterministically.
- What happens if a user deletes a custom `Category` that is referenced by an auto-tag rule? Deleting or updating the category safely handles or clears the rule reference without crashing.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide row selection checkboxes on the transaction list, a `Select All on Page` checkbox, and a `Select All Matching Current Filter (N entries)` option when filters are active.
- **FR-002**: System MUST display a sticky floating **Bulk Action Bar** whenever 1 or more transactions are selected, supporting bulk updates to `Category ("For What")`, `Merchant / Tag Name`, `Payment Account`, `Note` (append or replace mode), and `Bulk Delete` (with confirmation).
- **FR-003**: System MUST execute bulk updates and bulk deletes atomically on either explicit selected transaction IDs or the user's current active filter criteria, strictly scoped to the authenticated user, while preserving transaction amounts and dates.
- **FR-004**: System MUST allow saving a reusable **Merchant Auto-Tag Rule** directly from the Bulk Tag modal (case-insensitive keyword → `Category`, `Merchant Tag`, optional `Payment Account` / `Note`), and provide a `Manage Auto-Tag Rules` drawer to list, edit, toggle, and delete rules.
- **FR-005**: System MUST automatically apply matching active Merchant Auto-Tag Rules during Quick-Entry and Excel/CSV statement imports.
- **FR-006**: System MUST preserve 100% of existing transaction records, account balances, and per-user data isolation.

### Key Entities

- **Transaction (Extended)**: Gains an optional `Merchant Name / Tag` attribute (`up to 100 characters`) displayed alongside Category and Notes in the ledger and filterable via search.
- **Merchant Auto-Tag Rule**: A user-scoped rule with a case-insensitive `keyword`, target `Merchant Tag`, optional target `Category`, optional target `Payment Account`, optional `Note`, and `is_active` flag.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can select all filtered entries matching a merchant keyword (e.g., `COCO MAR`) and bulk-tag their Category and Merchant Name in a single operation in under 5 seconds.
- **SC-002**: 100% of bulk category/merchant-tag updates preserve original transaction amounts, dates, and account balances with zero unintended drift.
- **SC-003**: 100% of new Quick-Entry or imported statement rows matching an active Merchant Auto-Tag Rule receive the configured Category and Merchant Tag automatically.
- **SC-004**: 100% of bulk operations and auto-tag rules enforce strict per-user isolation.

## Assumptions

- **Display of Merchant Tag**: When a transaction has a `Merchant Name / Tag`, it appears as a clean pill/label in the ledger row alongside the Category and Note, and keyword search matches `Merchant Name / Tag` in addition to Notes, Category, and Account.
- **Quick-Entry Auto-Tagging**: As a user types a Note/Description in Quick-Entry matching an active rule's keyword (or on blur/submit if Category wasn't manually overridden), the matching rule's Category and Merchant Tag are suggested/applied automatically.
