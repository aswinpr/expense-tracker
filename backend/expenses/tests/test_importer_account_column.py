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
    AccountCategory,
    EntryType,
    MerchantTagRule,
    PaymentAccount,
    UserCategory,
    ensure_default_accounts_for_user,
)


class ImporterAccountColumnTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="imp_col_user",
            email="imp_col@example.com",
            password="Password123!",
        )
        ensure_default_accounts_for_user(self.user)
        token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.preview_url = reverse("import-workbook-preview")
        self.commit_url = reverse("import-workbook-commit")
        self.accounts_url = reverse("account-list")

        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.cash = PaymentAccount.objects.get(user=self.user, name="In-Hand Cash")
        self.cash.opening_balance = Decimal("1000.00")
        self.cash.save(update_fields=["opening_balance"])

    def test_csv_payment_way_column_aliases_and_commit_cash_balance(self):
        csv_body = (
            "Date,Description,Debit,Credit,Category,Payment Way\n"
            "2026-12-18,Tea & Snacks,120.00,,Food,Cash\n"
            "2026-12-18,Metro Recharge,300.00,,Travel,Kotak\n"
            "2026-12-18,ATM WDL,500.00,,Other,\n"
            "2026-12-18,Groceries,200.00,,Food,\n"
        ).encode("utf-8")
        uploaded = SimpleUploadedFile("mixed.csv", csv_body, content_type="text/csv")
        res = self.client.post(self.preview_url, {"file": uploaded}, format="multipart")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        rows = res.data["rows"]
        self.assertEqual(len(rows), 4)
        # 1) Payment Way="Cash" -> In-Hand Cash
        self.assertEqual(rows[0]["payment_way"], "In-Hand Cash")
        self.assertEqual(rows[0]["source_account"], "In-Hand Cash")
        # 2) Payment Way="Kotak" -> Kotak Bank Account
        self.assertEqual(rows[1]["payment_way"], "Kotak Bank Account")
        self.assertEqual(rows[1]["source_account"], "Kotak Bank Account")
        # 3) ATM WDL -> Transfer: SBI Bank Account -> In-Hand Cash
        self.assertEqual(rows[2]["entry_type"], EntryType.TRANSFER)
        self.assertEqual(rows[2]["source_account"], "SBI Bank Account")
        self.assertEqual(rows[2]["destination_account"], "In-Hand Cash")
        # 4) Blank Payment Way -> defaults to SBI Bank Account
        self.assertEqual(rows[3]["payment_way"], "SBI Bank Account")
        self.assertEqual(rows[3]["source_account"], "SBI Bank Account")

        commit_res = self.client.post(
            self.commit_url,
            {"rows": rows, "emi_plans": []},
            format="json",
        )
        self.assertEqual(commit_res.status_code, status.HTTP_201_CREATED)

        acc_res = self.client.get(self.accounts_url)
        acc_map = {a["name"]: a for a in acc_res.data["accounts"]}
        # In-Hand Cash: 1000.00 + 500.00 (ATM) - 120.00 (Cash expense) = 1380.00
        self.assertEqual(acc_map["In-Hand Cash"]["current_balance"], "1380.00")

    def test_xlsx_account_column_custom_account_and_merchant_rule_priority(self):
        custom_acc = PaymentAccount.objects.create(
            user=self.user,
            name="HDFC Savings",
            account_category=AccountCategory.BANK,
            opening_balance=Decimal("2000.00"),
            is_default=False,
        )
        sbi_acc = PaymentAccount.objects.get(user=self.user, name="SBI Bank Account")
        MerchantTagRule.objects.create(
            user=self.user,
            keyword="CAFE COFFEE",
            clean_merchant_name="Cafe Coffee Day",
            category=self.food,
            default_account=sbi_acc,
            is_active=True,
        )

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "MyStatement"
        ws.append(["Date", "Description", "Amount", "Account"])
        ws.append(["2026-12-18", "CAFE COFFEE", "180.00", "in hand cash"])
        ws.append(["2026-12-18", "CAFE COFFEE", "90.00", ""])
        ws.append(["2026-12-18", "Office Lunch", "450.00", "hdfc savings"])
        ws.append(["2026-12-18", "Amazon Order", "700.00", "ICICI"])

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        uploaded = SimpleUploadedFile(
            "statement.xlsx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

        res = self.client.post(self.preview_url, {"file": uploaded}, format="multipart")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        rows = res.data["rows"]
        self.assertEqual(len(rows), 4)

        # Explicit "in hand cash" is NOT overwritten by MerchantTagRule.default_account=SBI,
        # while merchant_tag and category_name ARE still applied
        self.assertEqual(rows[0]["payment_way"], "In-Hand Cash")
        self.assertEqual(rows[0]["merchant_tag"], "Cafe Coffee Day")
        self.assertEqual(rows[0]["category_name"], "Food")

        # Blank Account cell falls back to MerchantTagRule.default_account (SBI Bank Account)
        self.assertEqual(rows[1]["payment_way"], "SBI Bank Account")

        # Custom PaymentAccount matched case-insensitively
        self.assertEqual(rows[2]["payment_way"], custom_acc.name)

        # Built-in alias "ICICI" -> "ICICI Credit Card"
        self.assertEqual(rows[3]["payment_way"], "ICICI Credit Card")
