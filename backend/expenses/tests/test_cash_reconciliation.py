from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    EntryType,
    PaymentAccount,
    Transaction,
    UserCategory,
    ensure_default_accounts_for_user,
)


class CashSpendingAndReconciliationTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="cash_alice", email="cash_alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="cash_bob", email="cash_bob@example.com", password="Password123!"
        )
        ensure_default_accounts_for_user(self.user_a)
        ensure_default_accounts_for_user(self.user_b)

        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.accounts_url = reverse("account-list")
        self.tx_url = reverse("transaction-list")
        self.summary_url = reverse("transaction-summary")

        self.sbi = PaymentAccount.objects.get(user=self.user_a, name="SBI Bank Account")
        self.cash = PaymentAccount.objects.get(user=self.user_a, name="In-Hand Cash")
        self.sbi.opening_balance = Decimal("5000.00")
        self.sbi.save(update_fields=["opening_balance"])
        self.cash.opening_balance = Decimal("500.00")
        self.cash.save(update_fields=["opening_balance"])

        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def _get_account_map(self):
        res = self.client.get(self.accounts_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        return {acc["name"]: acc for acc in res.data["accounts"]}, res.data["summary"]

    def test_atm_transfer_then_cash_expense_balance_and_analytics(self):
        # 1. ATM withdrawal: SBI -> In-Hand Cash ₹1,000.00 (Transfer, excluded from expenses)
        res_transfer = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.TRANSFER,
                "transaction_date": "2026-12-18",
                "amount": "1000.00",
                "source_account": self.sbi.id,
                "destination_account": self.cash.id,
                "notes": "ATM WDL",
            },
            format="json",
        )
        self.assertEqual(res_transfer.status_code, status.HTTP_201_CREATED)

        # 2. Cash expense: ₹250.00 on In-Hand Cash
        res_expense = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.EXPENSE,
                "transaction_date": "2026-12-18",
                "amount": "250.00",
                "category": self.food.id,
                "payment_way": "In-Hand Cash",
                "notes": "Lunch in cash",
            },
            format="json",
        )
        self.assertEqual(res_expense.status_code, status.HTTP_201_CREATED)

        acc_map, summary = self._get_account_map()
        # SBI: 5000 - 1000 = 4000.00; In-Hand Cash: 500 + 1000 - 250 = 1250.00
        self.assertEqual(acc_map["SBI Bank Account"]["current_balance"], "4000.00")
        self.assertEqual(acc_map["In-Hand Cash"]["current_balance"], "1250.00")
        self.assertEqual(summary["total_liquid_cash"], "5250.00")

        # Analytics summary counts ₹250.00 expense only (excludes ₹1,000.00 ATM transfer)
        res_sum = self.client.get(self.summary_url)
        self.assertEqual(res_sum.status_code, status.HTTP_200_OK)
        self.assertEqual(res_sum.data["total_outflows"], "250.00")
        self.assertEqual(res_sum.data["total_inflows"], "0.00")

    def test_cash_plus_sbi_split_purchase(self):
        res_split = self.client.post(
            self.tx_url,
            {
                "entry_type": EntryType.EXPENSE,
                "transaction_date": "2026-12-18",
                "amount": "500.00",
                "category": self.food.id,
                "notes": "Dinner split cash + UPI",
                "splits": [
                    {"account": self.cash.id, "amount": "200.00"},
                    {"account": self.sbi.id, "amount": "300.00"},
                ],
            },
            format="json",
        )
        self.assertEqual(res_split.status_code, status.HTTP_201_CREATED)

        acc_map, _ = self._get_account_map()
        self.assertEqual(acc_map["In-Hand Cash"]["current_balance"], "300.00")
        self.assertEqual(acc_map["SBI Bank Account"]["current_balance"], "4700.00")

        res_sum = self.client.get(self.summary_url)
        self.assertEqual(res_sum.status_code, status.HTTP_200_OK)
        self.assertEqual(res_sum.data["total_outflows"], "500.00")

    def test_reconcile_cash_expense_income_zero_and_security(self):
        url = reverse("account-reconcile-cash", kwargs={"pk": self.cash.id})

        # 1. Negative delta: App=500.00, Actual=349.50 -> Expense of 150.50
        res_down = self.client.post(
            url, {"actual_balance": "349.50"}, format="json"
        )
        self.assertEqual(res_down.status_code, status.HTTP_200_OK)
        self.assertEqual(res_down.data["difference"], "-150.50")
        self.assertEqual(res_down.data["adjustment_type"], EntryType.EXPENSE)
        self.assertEqual(res_down.data["adjustment_amount"], "150.50")
        self.assertEqual(res_down.data["new_balance"], "349.50")
        self.assertIsNotNone(res_down.data["transaction_id"])

        tx_down = Transaction.objects.get(pk=res_down.data["transaction_id"])
        self.assertEqual(tx_down.category.name, "Cash Adjustment / Misc")
        self.assertEqual(tx_down.entry_type, EntryType.EXPENSE)
        self.assertEqual(tx_down.amount, Decimal("150.50"))

        # 2. Zero delta: App=349.50, Actual=349.50 -> No transaction created
        res_zero = self.client.post(
            url, {"actual_balance": "349.50"}, format="json"
        )
        self.assertEqual(res_zero.status_code, status.HTTP_200_OK)
        self.assertEqual(res_zero.data["difference"], "0.00")
        self.assertEqual(res_zero.data["adjustment_type"], "none")
        self.assertIsNone(res_zero.data["transaction_id"])

        # 3. Positive delta: App=349.50, Actual=500.00 -> Income of 150.50
        res_up = self.client.post(
            url, {"actual_balance": "500.00"}, format="json"
        )
        self.assertEqual(res_up.status_code, status.HTTP_200_OK)
        self.assertEqual(res_up.data["difference"], "150.50")
        self.assertEqual(res_up.data["adjustment_type"], EntryType.INCOME)
        self.assertEqual(res_up.data["new_balance"], "500.00")

        # 4. Reject non-cash account (SBI Bank Account)
        sbi_url = reverse("account-reconcile-cash", kwargs={"pk": self.sbi.id})
        res_bad = self.client.post(sbi_url, {"actual_balance": "1000.00"}, format="json")
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

        # 5. Cross-user isolation -> 404
        self._auth(self.user_b)
        res_iso = self.client.post(url, {"actual_balance": "100.00"}, format="json")
        self.assertEqual(res_iso.status_code, status.HTTP_404_NOT_FOUND)
