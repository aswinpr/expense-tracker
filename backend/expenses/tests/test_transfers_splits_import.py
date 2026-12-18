import io
from decimal import Decimal

import openpyxl
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    EntryType,
    PaymentAccount,
    UserCategory,
    ensure_default_accounts_for_user,
)


class TransfersSplitsImportTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        ensure_default_accounts_for_user(self.user)
        self.sbi = PaymentAccount.objects.get(user=self.user, name="SBI Bank Account")
        self.kotak = PaymentAccount.objects.get(user=self.user, name="Kotak Bank Account")
        self.wallet = PaymentAccount.objects.get(user=self.user, name="Amazon Pay Wallet")
        self.gift = PaymentAccount.objects.get(user=self.user, name="Amazon Gift Card")
        self.icici = PaymentAccount.objects.get(user=self.user, name="ICICI Credit Card")
        self.apl = PaymentAccount.objects.get(user=self.user, name="Amazon Pay Later")

        self.sbi.opening_balance = Decimal("50000.00")
        self.sbi.save()
        self.kotak.opening_balance = Decimal("5000.00")
        self.kotak.save()
        self.wallet.opening_balance = Decimal("2000.00")
        self.wallet.save()
        self.gift.opening_balance = Decimal("500.00")
        self.gift.save()
        self.icici.credit_limit = Decimal("50000.00")
        self.icici.save()
        self.apl.credit_limit = Decimal("20000.00")
        self.apl.save()

        self.shopping = UserCategory.objects.get(name="Shopping", is_default=True)
        self.tx_url = reverse("transaction-list")
        self.accounts_url = reverse("account-list")
        token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_inter_account_transfers_and_bill_repayments_zero_double_counting(self):
        # SBI -> Kotak ₹5,000.00
        t1 = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "amount": "5000.00",
                "transaction_date": "2026-12-10",
                "source_account": self.sbi.id,
                "destination_account": self.kotak.id,
                "notes": "Move to Kotak",
            },
            format="json",
        )
        self.assertEqual(t1.status_code, status.HTTP_201_CREATED)

        # Expense on ICICI ₹10,390.08 + Pay Later ₹1,380.44
        self.client.post(
            self.tx_url,
            {
                "amount": "10390.08",
                "transaction_date": "2026-12-11",
                "category": self.shopping.id,
                "payment_way": "ICICI Credit Card",
            },
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "amount": "1380.44",
                "transaction_date": "2026-12-11",
                "category": self.shopping.id,
                "payment_way": "Amazon Pay Later",
            },
            format="json",
        )

        # Bill repayments via Transfer: SBI -> ICICI (10390.08) & SBI -> APL (1380.44)
        self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "amount": "10390.08",
                "transaction_date": "2026-12-12",
                "source_account": self.sbi.id,
                "destination_account": self.icici.id,
            },
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "amount": "1380.44",
                "transaction_date": "2026-12-12",
                "source_account": self.sbi.id,
                "destination_account": self.apl.id,
            },
            format="json",
        )

        # Same-account transfer rejected
        bad = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "amount": "100.00",
                "transaction_date": "2026-12-12",
                "source_account": self.sbi.id,
                "destination_account": self.sbi.id,
            },
            format="json",
        )
        self.assertEqual(bad.status_code, status.HTTP_400_BAD_REQUEST)

        acc_map = {a["name"]: a for a in self.client.get(self.accounts_url).data["accounts"]}
        self.assertEqual(acc_map["SBI Bank Account"]["current_balance"], "33229.48")
        self.assertEqual(acc_map["Kotak Bank Account"]["current_balance"], "10000.00")
        self.assertEqual(acc_map["ICICI Credit Card"]["used_amount"], "0.00")
        self.assertEqual(acc_map["ICICI Credit Card"]["available_credit"], "50000.00")
        self.assertEqual(acc_map["Amazon Pay Later"]["used_amount"], "0.00")

        # Analytics & Summary exclude transfers from inflows/outflows
        sum_res = self.client.get(reverse("transaction-summary"))
        self.assertEqual(sum_res.data["total_inflows"], "0.00")
        self.assertEqual(sum_res.data["total_outflows"], "11770.52")
        ana_res = self.client.get(reverse("transaction-analytics"), {"year": "2026", "month": "12"})
        self.assertEqual(ana_res.data["kpi_summary"]["total_outflows"], "11770.52")

    def test_split_account_expense_payment(self):
        # ₹1,150.00 split across Amazon Gift Card (₹144.71) + Amazon Pay Wallet (₹1,005.29)
        res = self.client.post(
            self.tx_url,
            {
                "amount": "1150.00",
                "transaction_date": "2026-12-14",
                "category": self.shopping.id,
                "entry_type": EntryType.EXPENSE,
                "notes": "Split order",
                "splits": [
                    {"account": self.gift.id, "amount": "144.71"},
                    {"account": self.wallet.id, "amount": "1005.29"},
                ],
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(res.data["splits"]), 2)

        # Mismatched split sum rejected
        bad_sum = self.client.post(
            self.tx_url,
            {
                "amount": "1150.00",
                "transaction_date": "2026-12-14",
                "category": self.shopping.id,
                "splits": [
                    {"account": self.gift.id, "amount": "100.00"},
                    {"account": self.wallet.id, "amount": "500.00"},
                ],
            },
            format="json",
        )
        self.assertEqual(bad_sum.status_code, status.HTTP_400_BAD_REQUEST)

        acc_map = {a["name"]: a for a in self.client.get(self.accounts_url).data["accounts"]}
        self.assertEqual(acc_map["Amazon Gift Card"]["current_balance"], "355.29")
        self.assertEqual(acc_map["Amazon Pay Wallet"]["current_balance"], "994.71")

        sum_res = self.client.get(reverse("transaction-summary"))
        self.assertEqual(sum_res.data["total_outflows"], "1150.00")

    def test_multi_sheet_workbook_preview_commit_and_deduplication(self):
        wb = openpyxl.Workbook()
        ws_sbi = wb.active
        ws_sbi.title = "All_Transactions"
        ws_sbi.append(["Date", "Description", "Debit", "Credit", "UTR"])
        ws_sbi.append(["2026-12-01", "UPI/KOTAK/Transfer", "2000.00", "", "UTR001"])
        ws_sbi.append(["2026-12-02", "BBPS/AMAZONPAYC/ICICI", "10390.08", "", "UTR002"])
        ws_sbi.append(["2026-12-03", "AMAZONPAYL REPAY", "745.00", "", "UTR003"])
        ws_sbi.append(["2026-12-04", "AMAZONPAYB WALLET LOAD", "500.00", "", "UTR004"])
        ws_sbi.append(["2026-12-05", "Zero adjustment", "0.00", "", "UTR005"])

        ws_amz = wb.create_sheet("amazon")
        ws_amz.append(["Date", "Item", "Amount", "Gift Card", "Wallet", "Order ID"])
        ws_amz.append(["2026-12-06", "Keyboard Split", "1150.00", "144.71", "1005.29", "ORD101"])
        ws_amz.append(["2026-12-07", "Pay on Delivery Order", "563.00", "", "", "ORD102"])

        ws_icici = wb.create_sheet("icici credit card")
        ws_icici.append(["Date", "Description", "Amount", "Dr/Cr", "Ser No."])
        ws_icici.append(["2026-12-07", "AMAZON POD ORDER", "563.00", "DR", "SER201"])
        ws_icici.append(["2026-12-08", "EMI CONVERSION REVERSAL", "12000.00", "CR", "SER202"])
        ws_icici.append(["2026-12-09", "EMI 2/6 PRINCIPAL LAPTOP", "2000.00", "DR", "SER203"])

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        upload = SimpleUploadedFile(
            "statement.xlsx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        prev_res = self.client.post(
            reverse("import-workbook-preview"), {"file": upload}, format="multipart"
        )
        self.assertEqual(prev_res.status_code, status.HTTP_200_OK)
        self.assertEqual(prev_res.data["summary"]["ignored_zero_rows"], 1)
        self.assertEqual(prev_res.data["summary"]["transfer_rows"], 4)
        self.assertEqual(prev_res.data["summary"]["duplicate_rows"], 2)  # ₹563 cross-sheet + EMI reversal
        self.assertEqual(prev_res.data["summary"]["emi_plans_detected"], 1)

        # Commit preview
        commit_res = self.client.post(
            reverse("import-workbook-commit"),
            {"rows": prev_res.data["rows"], "emi_plans": prev_res.data["emi_plans"]},
            format="json",
        )
        self.assertEqual(commit_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(commit_res.data["imported_transactions"], 7)
        self.assertEqual(commit_res.data["imported_emis"], 1)

        # Re-uploading same workbook flags all as already_imported and imports 0
        buf.seek(0)
        upload2 = SimpleUploadedFile(
            "statement.xlsx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        prev2 = self.client.post(
            reverse("import-workbook-preview"), {"file": upload2}, format="multipart"
        )
        self.assertEqual(prev2.data["summary"]["new_rows"], 0)

    def test_atm_withdrawal_transfer_cash_split_and_legacy_atm_preservation(self):
        from datetime import date
        from expenses.models import Transaction

        cash = PaymentAccount.objects.get(user=self.user, name="In-Hand Cash")
        cash.opening_balance = Decimal("1000.00")
        cash.save()

        # Legacy "ATM" transaction remains untouched
        legacy_atm = Transaction.objects.create(
            user=self.user,
            amount=Decimal("2000.00"),
            transaction_date=date(2025, 1, 10),
            category=self.shopping,
            payment_way="ATM",
        )

        # Bank -> In-Hand Cash ATM transfer (₹5,000)
        tr_res = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "amount": "5000.00",
                "transaction_date": "2026-12-18",
                "source_account": self.sbi.id,
                "destination_account": cash.id,
                "notes": "ATM Cash Withdrawal",
            },
            format="json",
        )
        self.assertEqual(tr_res.status_code, status.HTTP_201_CREATED)

        # Cash + Wallet split payment (₹1,000 = ₹400 cash + ₹600 wallet)
        sp_res = self.client.post(
            self.tx_url,
            {
                "amount": "1000.00",
                "transaction_date": "2026-12-18",
                "category": self.shopping.id,
                "splits": [
                    {"account": cash.id, "amount": "400.00"},
                    {"account": self.wallet.id, "amount": "600.00"},
                ],
            },
            format="json",
        )
        self.assertEqual(sp_res.status_code, status.HTTP_201_CREATED)

        acc_map = {
            a["name"]: a for a in self.client.get(self.accounts_url).data["accounts"]
        }
        self.assertEqual(acc_map["SBI Bank Account"]["current_balance"], "45000.00")
        self.assertEqual(acc_map["In-Hand Cash"]["current_balance"], "5600.00")
        self.assertEqual(acc_map["Amazon Pay Wallet"]["current_balance"], "1400.00")

        # Outflows count only legacy ATM (2000) + split (1000) = 3000 (transfer not counted)
        sum_res = self.client.get(reverse("transaction-summary"))
        self.assertEqual(sum_res.data["total_outflows"], "3000.00")
        legacy_atm.refresh_from_db()
        self.assertEqual(legacy_atm.payment_way, "ATM")

        # Workbook importer classifies ATM WDL / ATM CASH as SBI -> In-Hand Cash transfer
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "All_Transactions"
        ws.append(["Date", "Description", "Debit", "Credit", "UTR"])
        ws.append(["2026-12-18", "ATM WDL/SBI/1234", "3000.00", "", "UTRATM1"])
        ws.append(["2026-12-18", "ATM CASH WITHDRAWAL", "1500.00", "", "UTRATM2"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        upload = SimpleUploadedFile(
            "atm.xlsx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        prev = self.client.post(
            reverse("import-workbook-preview"), {"file": upload}, format="multipart"
        )
        self.assertEqual(prev.status_code, status.HTTP_200_OK)
        self.assertEqual(prev.data["summary"]["transfer_rows"], 2)
        for row in prev.data["rows"]:
            self.assertEqual(row["entry_type"], EntryType.TRANSFER)
            self.assertEqual(row["source_account"], "SBI Bank Account")
            self.assertEqual(row["destination_account"], "In-Hand Cash")
