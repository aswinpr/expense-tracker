import csv
import io
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import PaymentWay, Transaction, UserCategory


class ExportAndMutationsTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.tx = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("150.00"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way=PaymentWay.GPAY_UPI,
            notes='Lunch, "special" thali',
        )
        Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("50000.00"),
            transaction_date=date(2025, 5, 1),
            category=self.food,
            payment_way=PaymentWay.SALARY,
            notes="2025 salary",
        )
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_edit_and_delete_transaction_with_isolation(self):
        detail_url = reverse("transaction-detail", args=[self.tx.id])

        # User B cannot edit or delete User A's transaction
        self._auth(self.user_b)
        self.assertEqual(
            self.client.patch(detail_url, {"amount": "999.00"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code, status.HTTP_404_NOT_FOUND
        )

        # User A can edit and delete
        self._auth(self.user_a)
        patch_res = self.client.patch(
            detail_url,
            {"amount": "200.50", "payment_way": PaymentWay.SALARY},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["amount"], "200.50")
        self.assertEqual(patch_res.data["entry_type"], "income")

        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Transaction.objects.filter(id=self.tx.id).exists())

    def test_csv_export_filtered_and_full_year(self):
        export_url = reverse("transaction-export")
        res = self.client.get(export_url, {"year": "2026"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("text/csv", res["Content-Type"])

        rows = list(csv.reader(io.StringIO(res.content.decode("utf-8"))))
        self.assertEqual(
            rows[0],
            ["Date", "Amount (INR)", "For What", "Payment Way", "Flow Type", "Note"],
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "150.00")
        self.assertEqual(rows[1][4], "Outflow")
        self.assertEqual(rows[1][5], 'Lunch, "special" thali')
