import io
from datetime import date
from decimal import Decimal

import openpyxl
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    MerchantTagRule,
    PaymentAccount,
    Transaction,
    UserCategory,
    ensure_default_accounts_for_user,
)


class BulkTaggingAndMerchantRuleTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        ensure_default_accounts_for_user(self.user_a)
        ensure_default_accounts_for_user(self.user_b)

        self.other = UserCategory.objects.get(name="Other", is_default=True)
        self.fuel = UserCategory.objects.get(name="Fuel", is_default=True)
        self.sbi = PaymentAccount.objects.get(user=self.user_a, name="SBI Bank Account")
        self.kotak = PaymentAccount.objects.get(user=self.user_a, name="Kotak Bank Account")

        self.tx1 = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("500.00"),
            transaction_date=date(2026, 12, 1),
            category=self.other,
            payment_way="GPay UPI",
            notes="UPI/COCO MAR/1111",
        )
        self.tx2 = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("750.00"),
            transaction_date=date(2026, 12, 5),
            category=self.other,
            payment_way="GPay UPI",
            notes="UPI/COCO MAR/2222",
        )
        self.tx3 = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("200.00"),
            transaction_date=date(2026, 12, 6),
            category=self.other,
            payment_way="SBI Bank Account",
            notes="Coffee shop",
        )
        # User B transaction (must remain isolated)
        self.tx_b = Transaction.objects.create(
            user=self.user_b,
            amount=Decimal("999.00"),
            transaction_date=date(2026, 12, 6),
            category=self.other,
            payment_way="GPay UPI",
            notes="UPI/COCO MAR/9999",
        )

        self.bulk_update_url = reverse("transaction-bulk-update")
        self.bulk_delete_url = reverse("transaction-bulk-delete")
        self.rules_url = reverse("merchant-rule-list")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_bulk_update_filtered_coco_mar_saves_rule_and_preserves_amounts(self):
        res = self.client.post(
            self.bulk_update_url,
            {
                "apply_to_filtered": True,
                "filters": {"search": "COCO MAR"},
                "category_id": self.fuel.id,
                "merchant_tag": "COCO Maradu",
                "account_id": self.sbi.id,
                "note_mode": "append",
                "note_text": "Petrol",
                "save_rule_keyword": "COCO MAR",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["updated_count"], 2)
        self.assertTrue(res.data["rule_saved"])

        self.tx1.refresh_from_db()
        self.tx2.refresh_from_db()
        self.tx3.refresh_from_db()
        self.tx_b.refresh_from_db()

        self.assertEqual(self.tx1.category_id, self.fuel.id)
        self.assertEqual(self.tx1.merchant_tag, "COCO Maradu")
        self.assertEqual(self.tx1.amount, Decimal("500.00"))
        self.assertEqual(self.tx1.payment_way, "SBI Bank Account")
        self.assertIn("Petrol", self.tx1.notes)

        self.assertEqual(self.tx2.merchant_tag, "COCO Maradu")
        # Untouched rows
        self.assertIsNone(self.tx3.merchant_tag)
        self.assertIsNone(self.tx_b.merchant_tag)
        self.assertEqual(self.tx_b.category_id, self.other.id)

        # Search by merchant_tag works
        search_res = self.client.get(reverse("transaction-list"), {"search": "Maradu"})
        self.assertEqual(search_res.data["count"], 2)

    def test_auto_tag_rule_applies_on_quick_entry_and_workbook_import(self):
        MerchantTagRule.objects.create(
            user=self.user_a,
            keyword="COCO MAR",
            clean_merchant_name="COCO Maradu",
            category=self.fuel,
            default_account=self.kotak,
            is_active=True,
        )

        # Quick-entry creation with apply_auto_tag=True
        tx_res = self.client.post(
            reverse("transaction-list"),
            {
                "amount": "1000.00",
                "transaction_date": "2026-12-16",
                "category": self.other.id,
                "payment_way": "SBI Bank Account",
                "notes": "UPI/coco mar/5555",
                "apply_auto_tag": True,
            },
            format="json",
        )
        self.assertEqual(tx_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(tx_res.data["merchant_tag"], "COCO Maradu")
        self.assertEqual(tx_res.data["category"], self.fuel.id)
        self.assertEqual(tx_res.data["payment_way"], "Kotak Bank Account")

        # Workbook import preview + commit applies rule automatically
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "All_Transactions"
        ws.append(["Date", "Description", "Debit", "Credit", "UTR"])
        ws.append(["2026-12-16", "POS/COCO MAR/8888", "850.00", "", "UTR900"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        upload = SimpleUploadedFile(
            "fuel.xlsx",
            buf.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        prev = self.client.post(
            reverse("import-workbook-preview"), {"file": upload}, format="multipart"
        )
        self.assertEqual(prev.status_code, status.HTTP_200_OK)
        self.assertEqual(prev.data["rows"][0]["merchant_tag"], "COCO Maradu")
        self.assertEqual(prev.data["rows"][0]["category_name"], "Fuel")

    def test_bulk_delete_and_merchant_rule_crud_isolation(self):
        # User A creates rule
        r_res = self.client.post(
            self.rules_url,
            {
                "keyword": "SWIGGY",
                "clean_merchant_name": "Swiggy",
                "category": self.other.id,
            },
            format="json",
        )
        self.assertEqual(r_res.status_code, status.HTTP_201_CREATED)
        rule_id = r_res.data["id"]

        # User B cannot see or delete User A's rule or bulk-delete User A's transactions
        self._auth(self.user_b)
        self.assertEqual(len(self.client.get(self.rules_url).data), 0)
        self.assertEqual(
            self.client.delete(reverse("merchant-rule-detail", args=[rule_id])).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        del_b = self.client.post(
            self.bulk_delete_url, {"transaction_ids": [self.tx3.id]}, format="json"
        )
        self.assertEqual(del_b.data["deleted_count"], 0)

        # User A bulk-deletes tx3
        self._auth(self.user_a)
        del_a = self.client.post(
            self.bulk_delete_url, {"transaction_ids": [self.tx3.id]}, format="json"
        )
        self.assertEqual(del_a.data["deleted_count"], 1)
        self.assertFalse(Transaction.objects.filter(pk=self.tx3.id).exists())
