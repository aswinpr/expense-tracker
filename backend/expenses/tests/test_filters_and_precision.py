from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    EMIPlan,
    PaymentAccount,
    Transaction,
    UserCategory,
    ensure_default_accounts_for_user,
)


class FilterAndPrecisionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.fuel = UserCategory.objects.get(name="Fuel", is_default=True)
        token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.list_url = reverse("transaction-list")

        Transaction.objects.create(
            user=self.user,
            amount=Decimal("0.10"),
            transaction_date=date(2025, 1, 10),
            category=self.food,
            payment_way="GPay UPI",
            notes="Morning chai",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("0.20"),
            transaction_date=date(2026, 6, 15),
            category=self.fuel,
            payment_way="Debit Card",
            notes="Petrol refill",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("9999999999.99"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way="GPay UPI",
            notes="Large test chai",
        )

    def test_combined_filters(self):
        res = self.client.get(
            self.list_url,
            {
                "year": "2026",
                "payment_way": "GPay UPI",
                "category": str(self.food.id),
                "search": "CHAI",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["amount"], "9999999999.99")

    def test_date_and_date_range_filters(self):
        res_exact = self.client.get(self.list_url, {"date": "2025-01-10"})
        self.assertEqual(res_exact.status_code, status.HTTP_200_OK)
        self.assertEqual(res_exact.data["count"], 1)

        res_range = self.client.get(
            self.list_url, {"start_date": "2026-01-01", "end_date": "2026-12-31"}
        )
        self.assertEqual(res_range.status_code, status.HTTP_200_OK)
        self.assertEqual(res_range.data["count"], 2)

    def test_invalid_date_range_rejected(self):
        res = self.client.get(
            self.list_url, {"start_date": "2026-12-31", "end_date": "2026-01-01"}
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

        res_bad_amt = self.client.get(
            self.list_url, {"min_amount": "500.00", "max_amount": "100.00"}
        )
        self.assertEqual(res_bad_amt.status_code, status.HTTP_400_BAD_REQUEST)

    def test_simultaneous_multi_filters_and_filtered_totals(self):
        ensure_default_accounts_for_user(self.user)
        sbi = PaymentAccount.objects.get(user=self.user, name="SBI Bank Account")
        icici = PaymentAccount.objects.get(user=self.user, name="ICICI Credit Card")

        Transaction.objects.create(
            user=self.user,
            amount=Decimal("600.00"),
            transaction_date=date(2026, 12, 10),
            category=self.food,
            payment_way="SBI Bank Account",
            account=sbi,
            notes="Dinner party",
        )
        emi_tx = Transaction.objects.create(
            user=self.user,
            amount=Decimal("12000.00"),
            transaction_date=date(2026, 12, 11),
            category=self.fuel,
            payment_way="ICICI Credit Card",
            account=icici,
            notes="Annual pass",
        )
        EMIPlan.objects.create(
            user=self.user,
            account=icici,
            source_transaction=emi_tx,
            principal_amount=Decimal("12000.00"),
            tenure_months=6,
            monthly_emi=Decimal("2000.00"),
            start_date=date(2026, 12, 11),
        )

        # Multi-select accounts + categories + min_amount + max_amount
        res = self.client.get(
            self.list_url,
            {
                "accounts": f"{sbi.id},{icici.id}",
                "categories": f"{self.food.id},{self.fuel.id}",
                "min_amount": "500.00",
                "max_amount": "15000.00",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)
        self.assertEqual(res.data["filtered_totals"]["count"], 2)
        self.assertEqual(res.data["filtered_totals"]["total_outflows"], "12600.00")

        # Entry type = emi
        emi_res = self.client.get(self.list_url, {"entry_type": "emi"})
        self.assertEqual(emi_res.status_code, status.HTTP_200_OK)
        self.assertEqual(emi_res.data["count"], 1)
        self.assertEqual(emi_res.data["results"][0]["id"], emi_tx.id)

        # Multi-field search matches category name or payment_way
        search_res = self.client.get(self.list_url, {"search": "ICICI"})
        self.assertEqual(search_res.status_code, status.HTTP_200_OK)
        self.assertEqual(search_res.data["count"], 1)

    def test_exact_decimal_addition_no_float_drift(self):
        res = self.client.get(
            reverse("transaction-summary"),
            {"start_date": "2025-01-01", "end_date": "2026-06-30"},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["total_outflows"], "0.30")
