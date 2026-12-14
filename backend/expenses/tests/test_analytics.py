from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import Transaction, UserCategory


class AnalyticsTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.other_user = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.fuel = UserCategory.objects.get(name="Fuel", is_default=True)
        self.other = UserCategory.objects.get(name="Other", is_default=True)
        self.analytics_url = reverse("transaction-analytics")
        self._auth(self.user)

        # User transactions in 2026
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("50000.00"),
            transaction_date=date(2026, 12, 1),
            category=self.other,
            payment_way="Salary",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("600.00"),
            transaction_date=date(2026, 12, 5),
            category=self.food,
            payment_way="GPay UPI",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("400.00"),
            transaction_date=date(2026, 12, 10),
            category=self.fuel,
            payment_way="ICICI Credit Card",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("1000.00"),
            transaction_date=date(2026, 12, 10),
            category=self.food,
            payment_way="Amazon Pay Later",
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal("500.00"),
            transaction_date=date(2026, 12, 10),
            category=self.food,
            payment_way="Flipkart Pay Later",
        )
        # Other user transaction (must be isolated)
        Transaction.objects.create(
            user=self.other_user,
            amount=Decimal("99999.00"),
            transaction_date=date(2026, 12, 10),
            category=self.food,
            payment_way="GPay UPI",
        )

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_kpi_summary_and_user_isolation(self):
        res = self.client.get(self.analytics_url, {"year": "2026", "month": "12"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        kpi = res.data["kpi_summary"]
        self.assertEqual(kpi["total_inflows"], "50000.00")
        self.assertEqual(kpi["total_outflows"], "2500.00")
        self.assertEqual(kpi["net_savings"], "47500.00")
        self.assertEqual(kpi["credit_usage"], "1900.00")
        # 2500.00 / 31 days in Dec 2026 = 80.65
        self.assertEqual(kpi["average_daily_spend"], "80.65")
        self.assertEqual(
            kpi["highest_spending_day"], {"date": "2026-12-10", "amount": "1900.00"}
        )
        self.assertEqual(
            kpi["top_category"], {"id": self.food.id, "name": "Food", "amount": "2100.00"}
        )
        self.assertEqual(
            kpi["most_used_payment_way"],
            {"payment_way": "Salary", "count": 1, "amount": "50000.00"},
        )

    def test_daily_series_and_12_month_padding(self):
        res = self.client.get(self.analytics_url, {"year": "2026"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        daily = res.data["daily_series"]
        self.assertEqual([d["date"] for d in daily], ["2026-12-01", "2026-12-05", "2026-12-10"])
        self.assertEqual(daily[2]["outflows"], "1900.00")

        monthly = res.data["monthly_series"]
        self.assertEqual(len(monthly), 12)
        self.assertEqual(monthly[0]["label"], "Jan 2026")
        self.assertEqual(monthly[0]["expenses"], "0.00")
        self.assertEqual(monthly[11]["label"], "Dec 2026")
        self.assertEqual(monthly[11]["expenses"], "2500.00")
        self.assertEqual(monthly[11]["inflows"], "50000.00")

    def test_category_breakdown_and_payment_way_credit_flags(self):
        res = self.client.get(self.analytics_url, {"year": "2026", "month": "12"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        cats = res.data["category_breakdown"]
        self.assertEqual(len(cats), 2)
        self.assertEqual(cats[0]["category_name"], "Food")
        self.assertEqual(cats[0]["percentage"], "84.00")
        self.assertEqual(cats[1]["category_name"], "Fuel")
        self.assertEqual(cats[1]["percentage"], "16.00")

        ways = {w["payment_way"]: w for w in res.data["payment_way_breakdown"]}
        self.assertTrue(ways["ICICI Credit Card"]["is_credit"])
        self.assertTrue(ways["Amazon Pay Later"]["is_credit"])
        self.assertTrue(ways["Flipkart Pay Later"]["is_credit"])
        self.assertFalse(ways["GPay UPI"]["is_credit"])
        self.assertTrue(ways["Salary"]["is_inflow"])

    def test_empty_and_inflow_only_edge_cases(self):
        empty_res = self.client.get(self.analytics_url, {"year": "2099"})
        self.assertEqual(empty_res.status_code, status.HTTP_200_OK)
        self.assertEqual(empty_res.data["kpi_summary"]["total_outflows"], "0.00")
        self.assertIsNone(empty_res.data["kpi_summary"]["highest_spending_day"])
        self.assertIsNone(empty_res.data["kpi_summary"]["top_category"])
        self.assertIsNone(empty_res.data["kpi_summary"]["most_used_payment_way"])
        self.assertEqual(empty_res.data["category_breakdown"], [])
        self.assertEqual(empty_res.data["payment_way_breakdown"], [])

        inflow_only_res = self.client.get(
            self.analytics_url, {"date": "2026-12-01"}
        )
        self.assertEqual(inflow_only_res.status_code, status.HTTP_200_OK)
        self.assertEqual(inflow_only_res.data["kpi_summary"]["total_inflows"], "50000.00")
        self.assertEqual(inflow_only_res.data["kpi_summary"]["total_outflows"], "0.00")
        self.assertIsNone(inflow_only_res.data["kpi_summary"]["top_category"])
