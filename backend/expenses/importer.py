import csv
import hashlib
import io
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import openpyxl
from django.db import transaction as db_transaction

from .emi import generate_emi_schedule
from .models import (
    EMIInstallment,
    EMIPlan,
    EMIStatus,
    EntryType,
    PaymentAccount,
    Transaction,
    TransactionSplit,
    UserCategory,
    UserPaymentWay,
    ensure_default_accounts_for_user,
    find_matching_merchant_rule,
)

ZERO = Decimal("0.00")

IMPORT_ACCOUNT_ALIASES = {
    "in-hand cash": "In-Hand Cash",
    "in hand cash": "In-Hand Cash",
    "cash": "In-Hand Cash",
    "sbi": "SBI Bank Account",
    "sbi bank": "SBI Bank Account",
    "sbi bank account": "SBI Bank Account",
    "kotak": "Kotak Bank Account",
    "kotak bank": "Kotak Bank Account",
    "kotak bank account": "Kotak Bank Account",
    "amazon wallet": "Amazon Pay Wallet",
    "amazon pay wallet": "Amazon Pay Wallet",
    "amazon gift card": "Amazon Gift Card",
    "gift card": "Amazon Gift Card",
    "gift cards": "Amazon Gift Card",
    "amazon pay later": "Amazon Pay Later",
    "icici": "ICICI Credit Card",
    "icici credit card": "ICICI Credit Card",
    "flipkart pay later": "Flipkart Pay Later",
}


def resolve_account_from_column(
    raw_value,
    user_accounts: dict[str, str] | None = None,
    user_payment_ways: dict[str, str] | None = None,
) -> tuple[str, bool]:
    """Resolve an optional Account / Payment Way cell to a canonical account name.

    Returns (canonical_name, was_explicitly_matched). Blank or unrecognized values
    fall back to ("SBI Bank Account", False).
    """
    if raw_value in (None, ""):
        return "SBI Bank Account", False
    cleaned = str(raw_value).strip()
    if not cleaned:
        return "SBI Bank Account", False
    low = cleaned.lower()
    if low in IMPORT_ACCOUNT_ALIASES:
        return IMPORT_ACCOUNT_ALIASES[low], True
    if user_accounts and low in user_accounts:
        return user_accounts[low], True
    if user_payment_ways and low in user_payment_ways:
        return user_payment_ways[low], True
    return "SBI Bank Account", False


def _to_decimal(val) -> Decimal:
    if val is None or val == "":
        return ZERO
    if isinstance(val, Decimal):
        return val.quantize(Decimal("0.01"))
    s = str(val).replace("₹", "").replace(",", "").strip()
    if not s or s == "-":
        return ZERO
    try:
        return Decimal(s).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return ZERO


def _to_date(val) -> date | None:
    if val is None or val == "":
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    s = str(val).strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d-%b-%Y", "%d %b %Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(s[:11].strip(), fmt).date()
        except ValueError:
            continue
    return None


def _norm_header(h) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(h or "").strip().lower()).strip("_")


def _sheet_rows_as_dicts(ws) -> list[dict]:
    rows_iter = ws.iter_rows(values_only=True)
    headers = None
    for row in rows_iter:
        if any(cell is not None and str(cell).strip() != "" for cell in row):
            headers = [_norm_header(c) for c in row]
            break
    if not headers:
        return []
    result = []
    for row in rows_iter:
        if not any(cell is not None and str(cell).strip() != "" for cell in row):
            continue
        item = {}
        for idx, key in enumerate(headers):
            if key:
                item[key] = row[idx] if idx < len(row) else None
        result.append(item)
    return result


def _pick(row: dict, *keys):
    for k in keys:
        if k in row and row[k] not in (None, ""):
            return row[k]
    return None


def _make_ref(sheet_tag: str, raw_ref, row_date: date, amount: Decimal, desc: str) -> str:
    if raw_ref not in (None, ""):
        cleaned = re.sub(r"\s+", "", str(raw_ref).strip())
        if cleaned:
            return f"{sheet_tag}:{cleaned}"[:120]
    digest = hashlib.sha1(
        f"{sheet_tag}|{row_date.isoformat()}|{amount:.2f}|{desc.strip().lower()}".encode("utf-8")
    ).hexdigest()[:16]
    return f"{sheet_tag}:fp:{digest}"


def _classify_sbi_transfer(desc: str, is_credit: bool) -> tuple[str, str, str] | None:
    low = desc.lower()
    if "atm wdl" in low or "atm cash" in low:
        if not is_credit:
            return (EntryType.TRANSFER, "SBI Bank Account", "In-Hand Cash")
    if "amazonpayc" in low:
        return (EntryType.TRANSFER, "SBI Bank Account", "ICICI Credit Card")
    if "amazonpayl" in low:
        return (EntryType.TRANSFER, "SBI Bank Account", "Amazon Pay Later")
    if "amazonpayb" in low:
        return (EntryType.TRANSFER, "SBI Bank Account", "Amazon Pay Wallet")
    if "kotak" in low:
        if is_credit:
            return (EntryType.TRANSFER, "Kotak Bank Account", "SBI Bank Account")
        return (EntryType.TRANSFER, "SBI Bank Account", "Kotak Bank Account")
    return None


def _parse_all_transactions(
    rows: list[dict],
    user_accounts: dict[str, str] | None = None,
    user_payment_ways: dict[str, str] | None = None,
) -> tuple[list[dict], int]:
    parsed = []
    zero_count = 0
    for idx, row in enumerate(rows, start=1):
        dt = _to_date(_pick(row, "date", "txn_date", "transaction_date", "value_date"))
        if dt is None:
            continue
        desc = str(_pick(row, "description", "narration", "particulars", "details", "notes", "remark") or "").strip()
        debit = _to_decimal(_pick(row, "debit", "withdrawal", "withdrawal_amt", "dr"))
        credit = _to_decimal(_pick(row, "credit", "deposit", "deposit_amt", "cr"))
        raw_amt = _to_decimal(_pick(row, "amount", "txn_amount"))
        if debit > ZERO:
            amount, is_credit = debit, False
        elif credit > ZERO:
            amount, is_credit = credit, True
        else:
            amount = abs(raw_amt)
            is_credit = raw_amt > ZERO and str(_pick(row, "type", "entry_type", "dr_cr") or "").lower() in ("cr", "credit", "income")

        if amount == ZERO:
            zero_count += 1
            continue

        raw_ref = _pick(row, "utr", "ref_no", "reference", "ref", "chq_no", "txn_id", "ser_no")
        ext_ref = _make_ref("sbi", raw_ref, dt, amount, desc)

        transfer_info = _classify_sbi_transfer(desc, is_credit)
        if transfer_info is not None:
            e_type, src_acc, dst_acc = transfer_info
            parsed.append(
                {
                    "row_id": f"sbi-{idx}",
                    "sheet": "All_Transactions",
                    "transaction_date": dt.isoformat(),
                    "description": desc,
                    "amount": f"{amount:.2f}",
                    "entry_type": e_type,
                    "source_account": src_acc,
                    "destination_account": dst_acc,
                    "payment_way": src_acc,
                    "category_name": "Transfer",
                    "external_ref": ext_ref,
                    "splits": [],
                    "is_duplicate": False,
                    "already_imported": False,
                    "skip": False,
                    "duplicate_reason": "",
                }
            )
        else:
            e_type = EntryType.INCOME if is_credit else EntryType.EXPENSE
            cat = str(_pick(row, "category", "for_what") or "Other").strip() or "Other"
            raw_acc = _pick(row, "account", "payment_way", "payment_mode", "payment_account")
            resolved_acc, explicit_acc = resolve_account_from_column(
                raw_acc, user_accounts, user_payment_ways
            )
            parsed.append(
                {
                    "row_id": f"sbi-{idx}",
                    "sheet": "All_Transactions",
                    "transaction_date": dt.isoformat(),
                    "description": desc,
                    "amount": f"{amount:.2f}",
                    "entry_type": e_type,
                    "source_account": resolved_acc,
                    "destination_account": None,
                    "payment_way": resolved_acc,
                    "explicit_account": explicit_acc,
                    "category_name": cat,
                    "external_ref": ext_ref,
                    "splits": [],
                    "is_duplicate": False,
                    "already_imported": False,
                    "skip": False,
                    "duplicate_reason": "",
                }
            )
    return parsed, zero_count


def _parse_amazon_sheet(rows: list[dict]) -> tuple[list[dict], int, list[tuple[date, Decimal, str]]]:
    parsed = []
    zero_count = 0
    amazon_signatures: list[tuple[date, Decimal, str]] = []
    for idx, row in enumerate(rows, start=1):
        dt = _to_date(_pick(row, "date", "order_date", "transaction_date"))
        if dt is None:
            continue
        desc = str(_pick(row, "description", "item", "items", "product", "order_details", "notes") or "Amazon Order").strip()
        amount = abs(_to_decimal(_pick(row, "amount", "total", "order_total", "grand_total")))
        if amount == ZERO:
            zero_count += 1
            continue

        gift_amt = _to_decimal(_pick(row, "gift_card", "gift_card_amount", "amazon_gift_card"))
        wallet_amt = _to_decimal(_pick(row, "wallet", "wallet_amount", "amazon_pay_wallet"))
        raw_mode = str(_pick(row, "payment_way", "payment_method", "payment_mode", "mode") or "Amazon Pay Wallet").strip()
        raw_ref = _pick(row, "order_id", "ref", "reference", "utr", "txn_id")
        ext_ref = _make_ref("amz", raw_ref, dt, amount, desc)

        splits = []
        if gift_amt > ZERO and wallet_amt > ZERO and (gift_amt + wallet_amt) == amount:
            splits = [
                {"account_name": "Amazon Gift Card", "amount": f"{gift_amt:.2f}"},
                {"account_name": "Amazon Pay Wallet", "amount": f"{wallet_amt:.2f}"},
            ]
            pw = "Amazon Gift Card + Amazon Pay Wallet"
        else:
            low_mode = raw_mode.lower()
            if "later" in low_mode:
                pw = "Amazon Pay Later"
            elif "gift" in low_mode:
                pw = "Amazon Gift Card"
            elif "icici" in low_mode or "credit" in low_mode:
                pw = "ICICI Credit Card"
            else:
                pw = "Amazon Pay Wallet"

        amazon_signatures.append((dt, amount, desc))
        parsed.append(
            {
                "row_id": f"amz-{idx}",
                "sheet": "amazon",
                "transaction_date": dt.isoformat(),
                "description": desc,
                "amount": f"{amount:.2f}",
                "entry_type": EntryType.EXPENSE,
                "source_account": None if splits else pw,
                "destination_account": None,
                "payment_way": pw,
                "category_name": str(_pick(row, "category", "for_what") or "Shopping").strip() or "Shopping",
                "external_ref": ext_ref,
                "splits": splits,
                "is_duplicate": False,
                "already_imported": False,
                "skip": False,
                "duplicate_reason": "",
            }
        )
    return parsed, zero_count, amazon_signatures


def _parse_icici_sheet(
    rows: list[dict], amazon_signatures: list[tuple[date, Decimal, str]]
) -> tuple[list[dict], int, list[dict]]:
    parsed = []
    zero_count = 0
    emi_plans = []
    for idx, row in enumerate(rows, start=1):
        dt = _to_date(_pick(row, "date", "txn_date", "transaction_date"))
        if dt is None:
            continue
        desc = str(_pick(row, "description", "particulars", "merchant", "transaction_details", "notes") or "").strip()
        amount = abs(_to_decimal(_pick(row, "amount", "billing_amount", "debit", "txn_amount")))
        if amount == ZERO:
            zero_count += 1
            continue

        raw_ref = _pick(row, "ser_no", "sr_no", "serial_no", "ref_no", "reference", "utr")
        ext_ref = _make_ref("icici", raw_ref, dt, amount, desc)
        low = desc.lower()
        dr_cr = str(_pick(row, "dr_cr", "type", "cr_dr") or "").strip().lower()

        # Skip EMI conversion reversals so they don't become phantom income
        if "reversal" in low or ("emi" in low and dr_cr in ("cr", "credit")):
            parsed.append(
                {
                    "row_id": f"icici-{idx}",
                    "sheet": "icici credit card",
                    "transaction_date": dt.isoformat(),
                    "description": desc,
                    "amount": f"{amount:.2f}",
                    "entry_type": EntryType.EXPENSE,
                    "source_account": "ICICI Credit Card",
                    "destination_account": None,
                    "payment_way": "ICICI Credit Card",
                    "category_name": "Other",
                    "external_ref": ext_ref,
                    "splits": [],
                    "is_duplicate": True,
                    "already_imported": False,
                    "skip": True,
                    "duplicate_reason": "EMI conversion reversal ignored",
                }
            )
            continue

        # Detect cross-sheet duplicate (e.g., Pay-on-Delivery / Amazon order present in both sheets)
        cross_dup = False
        for amz_dt, amz_amt, _ in amazon_signatures:
            if amz_amt == amount and abs((dt - amz_dt).days) <= 1:
                cross_dup = True
                break

        # Detect EMI installment/plan pattern e.g. "EMI 2/6" or "IGST" / "INTEREST"
        emi_match = re.search(r"emi\s*(\d+)\s*/\s*(\d+)", low)
        if emi_match and "principal" in low:
            paid_num = int(emi_match.group(1))
            total_num = int(emi_match.group(2))
            if total_num > 1:
                emi_plans.append(
                    {
                        "title": desc[:100],
                        "account_name": "ICICI Credit Card",
                        "principal_amount": f"{(amount * total_num):.2f}",
                        "tenure_months": total_num,
                        "paid_installments": min(paid_num, total_num),
                        "interest_rate": "0.00",
                        "start_date": dt.isoformat(),
                    }
                )

        cat = "Bills & Recharge" if ("igst" in low or "interest" in low or "fee" in low) else "Shopping"
        parsed.append(
            {
                "row_id": f"icici-{idx}",
                "sheet": "icici credit card",
                "transaction_date": dt.isoformat(),
                "description": desc,
                "amount": f"{amount:.2f}",
                "entry_type": EntryType.EXPENSE,
                "source_account": "ICICI Credit Card",
                "destination_account": None,
                "payment_way": "ICICI Credit Card",
                "category_name": cat,
                "external_ref": ext_ref,
                "splits": [],
                "is_duplicate": cross_dup,
                "already_imported": False,
                "skip": cross_dup,
                "duplicate_reason": "Cross-sheet duplicate (matches Amazon sheet)" if cross_dup else "",
            }
        )
    return parsed, zero_count, emi_plans


def parse_statement_workbook(file_obj, filename: str, user) -> dict:
    ensure_default_accounts_for_user(user)
    lower_name = (filename or "").lower()
    sheets_detected: list[str] = []
    all_rows: list[dict] = []
    zero_count = 0
    emi_plans: list[dict] = []

    user_accounts = {
        a.name.lower(): a.name for a in PaymentAccount.objects.filter(user=user)
    }
    user_payment_ways = {
        p.name.lower(): p.name for p in UserPaymentWay.objects.filter(user=user)
    }

    if lower_name.endswith(".csv"):
        text = file_obj.read().decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        csv_rows = [{_norm_header(k): v for k, v in r.items()} for r in reader]
        sheets_detected = ["CSV"]
        parsed, zc = _parse_all_transactions(csv_rows, user_accounts, user_payment_ways)
        all_rows.extend(parsed)
        zero_count += zc
    else:
        wb = openpyxl.load_workbook(file_obj, data_only=True)
        sheets_detected = list(wb.sheetnames)
        sheet_map = {name.strip().lower(): wb[name] for name in wb.sheetnames}

        amazon_sigs: list[tuple[date, Decimal, str]] = []
        if "all_transactions" in sheet_map:
            sbi_parsed, zc = _parse_all_transactions(
                _sheet_rows_as_dicts(sheet_map["all_transactions"]),
                user_accounts,
                user_payment_ways,
            )
            all_rows.extend(sbi_parsed)
            zero_count += zc
        if "amazon" in sheet_map:
            amz_parsed, zc, amazon_sigs = _parse_amazon_sheet(_sheet_rows_as_dicts(sheet_map["amazon"]))
            all_rows.extend(amz_parsed)
            zero_count += zc
        if "icici credit card" in sheet_map:
            icici_parsed, zc, detected_emis = _parse_icici_sheet(
                _sheet_rows_as_dicts(sheet_map["icici credit card"]), amazon_sigs
            )
            all_rows.extend(icici_parsed)
            zero_count += zc
            emi_plans.extend(detected_emis)

        # Fallback: if workbook has custom sheet names only, parse first sheet as general statement
        if not any(k in sheet_map for k in ("all_transactions", "amazon", "icici credit card")) and wb.sheetnames:
            fallback_parsed, zc = _parse_all_transactions(
                _sheet_rows_as_dicts(wb[wb.sheetnames[0]]),
                user_accounts,
                user_payment_ways,
            )
            all_rows.extend(fallback_parsed)
            zero_count += zc

    # Check already-imported external_ref values in DB for this user
    refs = [r["external_ref"] for r in all_rows if r.get("external_ref")]
    existing_refs = set(
        Transaction.objects.filter(user=user, external_ref__in=refs).values_list(
            "external_ref", flat=True
        )
    )
    for row in all_rows:
        if row.get("entry_type") != EntryType.TRANSFER:
            rule = find_matching_merchant_rule(user, row.get("description", ""))
            if rule is not None:
                if rule.clean_merchant_name:
                    row["merchant_tag"] = rule.clean_merchant_name
                if rule.category is not None:
                    row["category_name"] = rule.category.name
                if (
                    rule.default_account is not None
                    and not row.get("splits")
                    and not row.get("explicit_account")
                ):
                    row["payment_way"] = rule.default_account.name
                    row["source_account"] = rule.default_account.name
        if row["external_ref"] in existing_refs:
            row["already_imported"] = True
            row["skip"] = True
            row["duplicate_reason"] = "Already imported (matching external ref)"

    return {
        "sheets_detected": sheets_detected,
        "summary": {
            "total_rows": len(all_rows),
            "new_rows": sum(1 for r in all_rows if not r["skip"]),
            "transfer_rows": sum(1 for r in all_rows if r["entry_type"] == EntryType.TRANSFER and not r["skip"]),
            "duplicate_rows": sum(1 for r in all_rows if r["is_duplicate"] or r["already_imported"]),
            "ignored_zero_rows": zero_count,
            "emi_plans_detected": len(emi_plans),
        },
        "rows": all_rows,
        "emi_plans": emi_plans,
    }


def commit_workbook_import(user, rows: list[dict], emi_plans: list[dict] | None = None) -> dict:
    ensure_default_accounts_for_user(user)
    accounts_by_lower = {
        a.name.lower(): a for a in PaymentAccount.objects.filter(user=user)
    }
    cats_by_lower = {
        c.name.lower(): c
        for c in UserCategory.objects.filter(is_default=True)
    }
    for c in UserCategory.objects.filter(user=user):
        cats_by_lower[c.name.lower()] = c
    default_other = cats_by_lower.get("other") or UserCategory.objects.filter(is_default=True).first()

    existing_refs = set(
        Transaction.objects.filter(user=user, external_ref__isnull=False).values_list(
            "external_ref", flat=True
        )
    )

    imported_tx = 0
    skipped_dups = 0
    imported_emis = 0

    with db_transaction.atomic():
        for row in rows:
            if row.get("skip"):
                skipped_dups += 1
                continue
            ext_ref = row.get("external_ref") or None
            if ext_ref and ext_ref in existing_refs:
                skipped_dups += 1
                continue

            amount = _to_decimal(row.get("amount"))
            dt = _to_date(row.get("transaction_date"))
            if amount <= ZERO or dt is None:
                continue

            entry_type = row.get("entry_type", EntryType.EXPENSE)
            desc = str(row.get("description") or "").strip()

            if entry_type == EntryType.TRANSFER:
                src = accounts_by_lower.get((row.get("source_account") or "").lower())
                dst = accounts_by_lower.get((row.get("destination_account") or "").lower())
                if src is None or dst is None or src.id == dst.id:
                    continue
                Transaction.objects.create(
                    user=user,
                    amount=amount,
                    transaction_date=dt,
                    category=None,
                    payment_way=src.name,
                    account=src,
                    destination_account=dst,
                    external_ref=ext_ref,
                    entry_type=EntryType.TRANSFER,
                    notes=desc,
                )
            else:
                cat_name = str(row.get("category_name") or "Other").strip().lower()
                cat = cats_by_lower.get(cat_name) or default_other
                merchant_tag = row.get("merchant_tag") or None
                if not merchant_tag:
                    rule = find_matching_merchant_rule(user, desc)
                    if rule is not None and rule.clean_merchant_name:
                        merchant_tag = rule.clean_merchant_name
                splits = row.get("splits") or []
                if splits:
                    tx = Transaction(
                        user=user,
                        amount=amount,
                        transaction_date=dt,
                        category=cat,
                        payment_way=str(row.get("payment_way") or "Split Payment")[:50],
                        external_ref=ext_ref,
                        merchant_tag=merchant_tag,
                        entry_type=entry_type,
                        notes=desc,
                    )
                    tx._skip_auto_account = True
                    tx.account = None
                    tx.save()
                    split_objs = []
                    for sp in splits:
                        sp_acc = accounts_by_lower.get((sp.get("account_name") or "").lower())
                        sp_amt = _to_decimal(sp.get("amount"))
                        if sp_acc is not None and sp_amt > ZERO:
                            split_objs.append(
                                TransactionSplit(transaction=tx, account=sp_acc, amount=sp_amt)
                            )
                    if split_objs:
                        TransactionSplit.objects.bulk_create(split_objs)
                else:
                    pw = str(row.get("payment_way") or "SBI Bank Account").strip()[:50]
                    acc = accounts_by_lower.get(pw.lower())
                    Transaction.objects.create(
                        user=user,
                        amount=amount,
                        transaction_date=dt,
                        category=cat,
                        payment_way=pw,
                        account=acc,
                        external_ref=ext_ref,
                        merchant_tag=merchant_tag,
                        entry_type=entry_type,
                        notes=desc,
                    )

            if ext_ref:
                existing_refs.add(ext_ref)
            imported_tx += 1

        for ep in emi_plans or []:
            if ep.get("skip"):
                continue
            acc = accounts_by_lower.get((ep.get("account_name") or "ICICI Credit Card").lower())
            if acc is None:
                continue
            principal = _to_decimal(ep.get("principal_amount"))
            tenure = int(ep.get("tenure_months") or 1)
            paid_count = int(ep.get("paid_installments") or 0)
            rate = _to_decimal(ep.get("interest_rate") or "0.00")
            start_dt = _to_date(ep.get("start_date")) or date.today()
            if principal <= ZERO or tenure < 1:
                continue
            monthly_emi, schedule = generate_emi_schedule(
                principal_amount=principal,
                annual_interest_rate=rate,
                tenure_months=tenure,
                start_date=start_dt,
            )
            plan = EMIPlan.objects.create(
                user=user,
                account=acc,
                title=str(ep.get("title") or "Imported EMI")[:120],
                principal_amount=principal,
                interest_rate=rate,
                tenure_months=tenure,
                monthly_emi=monthly_emi,
                start_date=start_dt,
                status=EMIStatus.COMPLETED if paid_count >= tenure else EMIStatus.ACTIVE,
            )
            EMIInstallment.objects.bulk_create(
                [
                    EMIInstallment(
                        emi_plan=plan,
                        is_paid=(inst["installment_number"] <= paid_count),
                        paid_date=start_dt if inst["installment_number"] <= paid_count else None,
                        **inst,
                    )
                    for inst in schedule
                ]
            )
            imported_emis += 1

    return {
        "imported_transactions": imported_tx,
        "skipped_duplicates": skipped_dups,
        "imported_emis": imported_emis,
    }
