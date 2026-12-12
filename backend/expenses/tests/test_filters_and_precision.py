from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import PaymentWay, Transaction, UserCategory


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
            payment_way=PaymentWay.GPAY_UPI,
            notes="Morning chai",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("0.20"),
            transaction_date=date(2026, 6, 15),
            category=self.fuel,
            payment_way=PaymentWay.DEBIT_CARD,
            notes="Petrol refill",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("9999999999.99"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way=PaymentWay.GPAY_UPI,
            notes="Large test chai",
        )

    def test_combined_filters(self):
        res = self.client.get(
            self.list_url,
            {
                "year": "2026",
                "payment_way": PaymentWay.GPAY_UPI,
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

    def test_exact_decimal_addition_no_float_drift(self):
        res = self.client.get(
            reverse("transaction-summary"),
            {"start_date": "2025-01-01", "end_date": "2026-06-30"},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["total_outflows"], "0.30")
