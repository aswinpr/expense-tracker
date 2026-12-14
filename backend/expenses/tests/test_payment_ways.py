import csv
import io
from datetime import date

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    DEFAULT_PAYMENT_WAYS,
    EntryType,
    Transaction,
    UserCategory,
)


class CustomPaymentWayTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.pw_url = reverse("payment-ways")
        self.tx_url = reverse("transaction-list")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_list_returns_7_defaults_merged_with_user_customs(self):
        self.client.post(
            self.pw_url,
            {"name": "  HDFC Credit Card  ", "default_entry_type": "expense"},
            format="json",
        )
        res = self.client.get(self.pw_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        selectable = res.data["selectable_options"]
        names = [item["name"] for item in selectable]
        for default_name in DEFAULT_PAYMENT_WAYS:
            self.assertIn(default_name, names)
        self.assertIn("HDFC Credit Card", names)
        self.assertEqual(len(selectable), 8)
        self.assertEqual(res.data["filter_options"], names)

    def test_reject_empty_over_50_and_case_insensitive_duplicates(self):
        # Empty / whitespace
        self.assertEqual(
            self.client.post(self.pw_url, {"name": "   "}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        # Over 50 chars
        self.assertEqual(
            self.client.post(
                self.pw_url, {"name": "x" * 51}, format="json"
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        # Duplicate of built-in default (case-insensitive)
        self.assertEqual(
            self.client.post(
                self.pw_url, {"name": "sbi bank account"}, format="json"
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        # Create custom, then duplicate in different case
        ok = self.client.post(
            self.pw_url, {"name": "Cash"}, format="json"
        )
        self.assertEqual(ok.status_code, status.HTTP_201_CREATED)
        dup = self.client.post(
            self.pw_url, {"name": "  cAsH "}, format="json"
        )
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_isolation_and_transaction_validation(self):
        self.client.post(
            self.pw_url,
            {"name": "Freelance", "default_entry_type": "income"},
            format="json",
        )
        # User A can create an income transaction using "Freelance"
        tx_res = self.client.post(
            self.tx_url,
            {
                "amount": "15000.00",
                "transaction_date": "2026-12-12",
                "category": self.food.id,
                "payment_way": "Freelance",
                "notes": "Client project",
            },
            format="json",
        )
        self.assertEqual(tx_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(tx_res.data["entry_type"], EntryType.INCOME)

        # User B does not see "Freelance" and cannot use it
        self._auth(self.user_b)
        bob_list = self.client.get(self.pw_url)
        self.assertEqual(len(bob_list.data["selectable_options"]), 7)
        bob_tx = self.client.post(
            self.tx_url,
            {
                "amount": "100.00",
                "transaction_date": "2026-12-12",
                "category": self.food.id,
                "payment_way": "Freelance",
            },
            format="json",
        )
        self.assertEqual(bob_tx.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_export_and_analytics_with_custom_payment_way(self):
        self.client.post(
            self.pw_url,
            {"name": "Freelance", "default_entry_type": "income"},
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "amount": "8000.00",
                "transaction_date": date(2026, 12, 12).isoformat(),
                "category": self.food.id,
                "payment_way": "Freelance",
                "notes": "Design gig",
            },
            format="json",
        )

        # Filter by custom payment_way
        filtered = self.client.get(self.tx_url, {"payment_way": "Freelance"})
        self.assertEqual(filtered.status_code, status.HTTP_200_OK)
        self.assertEqual(filtered.data["count"], 1)

        # CSV export shows Flow Type = Inflow
        csv_res = self.client.get(
            reverse("transaction-export"), {"payment_way": "Freelance"}
        )
        self.assertEqual(csv_res.status_code, status.HTTP_200_OK)
        rows = list(csv.reader(io.StringIO(csv_res.content.decode("utf-8"))))
        self.assertEqual(rows[1][3], "Freelance")
        self.assertEqual(rows[1][4], "Inflow")

        # Analytics marks custom income payment way as is_inflow=True
        ana_res = self.client.get(
            reverse("transaction-analytics"), {"year": "2026", "month": "12"}
        )
        self.assertEqual(ana_res.status_code, status.HTTP_200_OK)
        ways = {w["payment_way"]: w for w in ana_res.data["payment_way_breakdown"]}
        self.assertTrue(ways["Freelance"]["is_inflow"])
        self.assertEqual(ana_res.data["kpi_summary"]["total_inflows"], "8000.00")

    def test_filter_options_include_historical_legacy_ways_scoped_to_user(self):
        Transaction.objects.create(
            user=self.user_a,
            amount="120.00",
            transaction_date=date(2025, 4, 10),
            category=self.food,
            payment_way="GPay UPI",
        )
        Transaction.objects.create(
            user=self.user_a,
            amount="500.00",
            transaction_date=date(2025, 4, 11),
            category=self.food,
            payment_way="Send by Brother",
        )
        Transaction.objects.create(
            user=self.user_b,
            amount="200.00",
            transaction_date=date(2025, 4, 12),
            category=self.food,
            payment_way="ATM",
        )

        res_a = self.client.get(self.pw_url)
        self.assertEqual(res_a.status_code, status.HTTP_200_OK)
        selectable_names = [item["name"] for item in res_a.data["selectable_options"]]
        self.assertEqual(selectable_names, DEFAULT_PAYMENT_WAYS)
        self.assertIn("GPay UPI", res_a.data["filter_options"])
        self.assertIn("Send by Brother", res_a.data["filter_options"])
        self.assertNotIn("ATM", res_a.data["filter_options"])
