from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import PaymentWay, Transaction, UserCategory


class SummaryTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.other = UserCategory.objects.get(name="Other", is_default=True)
        token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.summary_url = reverse("transaction-summary")

        Transaction.objects.create(
            user=self.user,
            amount=Decimal("50000.00"),
            transaction_date=date(2026, 12, 1),
            category=self.other,
            payment_way=PaymentWay.SALARY,
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("2000.50"),
            transaction_date=date(2026, 12, 1),
            category=self.other,
            payment_way=PaymentWay.SEND_BY_BROTHER,
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("1250.25"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way=PaymentWay.ICICI_CREDIT_CARD,
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("349.75"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way=PaymentWay.AMAZON_PAY_LATER,
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            transaction_date=date(2025, 11, 15),
            category=self.food,
            payment_way=PaymentWay.GPAY_UPI,
        )

    def test_summary_inflows_outflows_credit_and_period_breakdowns(self):
        res = self.client.get(self.summary_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["total_inflows"], "52000.50")
        self.assertEqual(res.data["total_outflows"], "1700.00")
        self.assertEqual(res.data["net_balance"], "50300.50")
        self.assertEqual(res.data["credit_usage"], "1600.00")

        self.assertEqual(len(res.data["daily_totals"]), 3)
        self.assertEqual(len(res.data["monthly_totals"]), 2)
        self.assertEqual(len(res.data["yearly_totals"]), 2)

        dec12 = next(
            d for d in res.data["daily_totals"] if d["date"] == "2026-12-12"
        )
        self.assertEqual(dec12["outflows"], "1600.00")
        self.assertEqual(dec12["credit_usage"], "1600.00")
        self.assertEqual(dec12["count"], 2)
