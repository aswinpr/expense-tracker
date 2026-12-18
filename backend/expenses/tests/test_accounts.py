from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    DEFAULT_ACCOUNTS,
    EntryType,
    PaymentAccount,
    Transaction,
    UserCategory,
    ensure_default_accounts_for_user,
)


class PaymentAccountTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.accounts_url = reverse("account-list")
        self.tx_url = reverse("transaction-list")
        self.pw_url = reverse("payment-ways")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_list_seeds_7_defaults_and_updates_opening_balance_and_credit_limit(self):
        res = self.client.get(self.accounts_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        names = [a["name"] for a in res.data["accounts"]]
        self.assertEqual(names, [name for name, _ in DEFAULT_ACCOUNTS])
        self.assertEqual(res.data["summary"]["total_liquid_cash"], "0.00")
        self.assertEqual(res.data["summary"]["total_credit_dues"], "0.00")

        sbi = next(a for a in res.data["accounts"] if a["name"] == "SBI Bank Account")
        icici = next(a for a in res.data["accounts"] if a["name"] == "ICICI Credit Card")

        # Update Opening Balance on SBI
        patch_sbi = self.client.patch(
            reverse("account-detail", args=[sbi["id"]]),
            {"opening_balance": "25000.00"},
            format="json",
        )
        self.assertEqual(patch_sbi.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_sbi.data["current_balance"], "25000.00")

        # Update Credit Limit on ICICI
        patch_icici = self.client.patch(
            reverse("account-detail", args=[icici["id"]]),
            {"credit_limit": "50000.00"},
            format="json",
        )
        self.assertEqual(patch_icici.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_icici.data["available_credit"], "50000.00")

        # Reject negative opening_balance / credit_limit
        self.assertEqual(
            self.client.patch(
                reverse("account-detail", args=[sbi["id"]]),
                {"opening_balance": "-10.00"},
                format="json",
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            self.client.patch(
                reverse("account-detail", args=[icici["id"]]),
                {"credit_limit": "-1.00"},
                format="json",
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Cross-user isolation
        self._auth(self.user_b)
        self.assertEqual(
            self.client.patch(
                reverse("account-detail", args=[sbi["id"]]),
                {"opening_balance": "999.00"},
                format="json",
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_transaction_linking_and_bill_repayment_flow(self):
        ensure_default_accounts_for_user(self.user_a)
        sbi = PaymentAccount.objects.get(user=self.user_a, name="SBI Bank Account")
        apl = PaymentAccount.objects.get(user=self.user_a, name="Amazon Pay Later")
        sbi.opening_balance = Decimal("10000.00")
        sbi.save()
        apl.credit_limit = Decimal("20000.00")
        apl.save()

        # Income into SBI (+5000) and Expense on SBI (-1200) -> 13800.00
        self.client.post(
            self.tx_url,
            {
                "amount": "5000.00",
                "transaction_date": "2026-12-10",
                "category": self.food.id,
                "payment_way": "SBI Bank Account",
                "entry_type": EntryType.INCOME,
            },
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "amount": "1200.00",
                "transaction_date": "2026-12-11",
                "category": self.food.id,
                "payment_way": "SBI Bank Account",
            },
            format="json",
        )

        # Expense on Amazon Pay Later (-3500)
        self.client.post(
            self.tx_url,
            {
                "amount": "3500.00",
                "transaction_date": "2026-12-12",
                "category": self.food.id,
                "payment_way": "Amazon Pay Later",
            },
            format="json",
        )

        mid_res = self.client.get(self.accounts_url)
        accounts_map = {a["name"]: a for a in mid_res.data["accounts"]}
        self.assertEqual(accounts_map["SBI Bank Account"]["current_balance"], "13800.00")
        self.assertEqual(accounts_map["Amazon Pay Later"]["used_amount"], "3500.00")
        self.assertEqual(accounts_map["Amazon Pay Later"]["available_credit"], "16500.00")
        self.assertEqual(accounts_map["Amazon Pay Later"]["utilization_percent"], "17.50")

        # Repay Amazon Pay Later (3500) from SBI Bank Account
        repay_res = self.client.post(
            reverse("account-repay", args=[apl.id]),
            {
                "amount": "3500.00",
                "repayment_date": "2026-12-14",
                "source_account": sbi.id,
                "notes": "Cleared APL bill",
            },
            format="json",
        )
        self.assertEqual(repay_res.status_code, status.HTTP_201_CREATED)

        after_res = self.client.get(self.accounts_url)
        after_map = {a["name"]: a for a in after_res.data["accounts"]}
        self.assertEqual(after_map["SBI Bank Account"]["current_balance"], "10300.00")
        self.assertEqual(after_map["Amazon Pay Later"]["used_amount"], "0.00")
        self.assertEqual(after_map["Amazon Pay Later"]["available_credit"], "20000.00")
        self.assertEqual(after_res.data["summary"]["total_credit_dues"], "0.00")

        # Transaction summary remains pure (not double-counted by internal repayment)
        sum_res = self.client.get(reverse("transaction-summary"))
        self.assertEqual(sum_res.data["total_inflows"], "5000.00")
        self.assertEqual(sum_res.data["total_outflows"], "4700.00")

        # Cannot repay a liquid account
        bad_target = self.client.post(
            reverse("account-repay", args=[sbi.id]),
            {"amount": "100.00", "repayment_date": "2026-12-14"},
            format="json",
        )
        self.assertEqual(bad_target.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_custom_account_validation_isolation_and_payment_ways_sync(self):
        res = self.client.post(
            self.accounts_url,
            {
                "name": "  HDFC Credit Card  ",
                "account_category": "credit_card",
                "credit_limit": "100000.00",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["name"], "HDFC Credit Card")
        self.assertEqual(res.data["available_credit"], "100000.00")

        # Duplicate case-insensitive rejected
        dup = self.client.post(
            self.accounts_url,
            {"name": "hdfc credit card", "account_category": "credit_card"},
            format="json",
        )
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        # Custom account appears in GET /api/payment-ways/ and can be used in transactions
        pw_res = self.client.get(self.pw_url)
        selectable_names = [o["name"] for o in pw_res.data["selectable_options"]]
        self.assertIn("HDFC Credit Card", selectable_names)
        self.assertIn("HDFC Credit Card", pw_res.data["filter_options"])

        tx_res = self.client.post(
            self.tx_url,
            {
                "amount": "2500.00",
                "transaction_date": "2026-12-14",
                "category": self.food.id,
                "payment_way": "HDFC Credit Card",
            },
            format="json",
        )
        self.assertEqual(tx_res.status_code, status.HTTP_201_CREATED)

        # User B does not see User A's custom account
        self._auth(self.user_b)
        bob_res = self.client.get(self.accounts_url)
        self.assertNotIn(
            "HDFC Credit Card", [a["name"] for a in bob_res.data["accounts"]]
        )

    def test_non_destructive_historical_mapping_preserves_legacy_payment_ways(self):
        ensure_default_accounts_for_user(self.user_a)
        tx_wallet = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("450.00"),
            transaction_date=date(2025, 5, 1),
            category=self.food,
            payment_way="Amazon Pay Wallet",
        )
        tx_gift = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("250.00"),
            transaction_date=date(2025, 5, 2),
            category=self.food,
            payment_way="Amazon Pay Gift Card",
        )
        tx_legacy = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("100.00"),
            transaction_date=date(2025, 5, 3),
            category=self.food,
            payment_way="GPay UPI",
        )

        # Legacy strings remain 100% intact
        tx_gift.refresh_from_db()
        tx_legacy.refresh_from_db()
        self.assertEqual(tx_gift.payment_way, "Amazon Pay Gift Card")
        self.assertEqual(tx_legacy.payment_way, "GPay UPI")
        self.assertIsNone(tx_legacy.account)
        self.assertEqual(tx_wallet.account.name, "Amazon Pay Wallet")
        self.assertEqual(tx_gift.account.name, "Amazon Gift Card")

        res = self.client.get(self.accounts_url)
        acc_map = {a["name"]: a for a in res.data["accounts"]}
        self.assertEqual(acc_map["Amazon Pay Wallet"]["current_balance"], "-450.00")
        self.assertEqual(acc_map["Amazon Gift Card"]["current_balance"], "-250.00")

    def test_in_hand_cash_opening_balance_and_liquid_total(self):
        res = self.client.get(self.accounts_url)
        cash = next(a for a in res.data["accounts"] if a["name"] == "In-Hand Cash")
        self.assertEqual(cash["account_category"], "cash")
        self.assertFalse(cash["is_credit"])

        self.client.patch(
            reverse("account-detail", args=[cash["id"]]),
            {"opening_balance": "2000.00"},
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "amount": "350.00",
                "transaction_date": "2026-12-18",
                "category": self.food.id,
                "payment_way": "In-Hand Cash",
            },
            format="json",
        )
        self.client.post(
            self.tx_url,
            {
                "amount": "500.00",
                "transaction_date": "2026-12-18",
                "category": self.food.id,
                "payment_way": "In-Hand Cash",
                "entry_type": EntryType.INCOME,
            },
            format="json",
        )
        after = self.client.get(self.accounts_url)
        after_cash = next(
            a for a in after.data["accounts"] if a["name"] == "In-Hand Cash"
        )
        self.assertEqual(after_cash["current_balance"], "2150.00")
        self.assertEqual(after.data["summary"]["total_liquid_cash"], "2150.00")
