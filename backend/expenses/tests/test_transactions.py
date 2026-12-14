from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import EntryType, Transaction, UserCategory, UserPaymentWay


class TransactionTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.bob_cat = UserCategory.objects.create(user=self.user_b, name="BobPrivate")
        self.list_url = reverse("transaction-list")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_transaction_exact_decimal_and_derived_entry_type(self):
        res_outflow = self.client.post(
            self.list_url,
            {
                "amount": "1234.56",
                "transaction_date": "2026-12-12",
                "category": self.food.id,
                "payment_way": "SBI Bank Account",
                "notes": "Dinner",
            },
            format="json",
        )
        self.assertEqual(res_outflow.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_outflow.data["amount"], "1234.56")
        self.assertEqual(res_outflow.data["entry_type"], EntryType.EXPENSE)

        UserPaymentWay.objects.create(
            user=self.user_a,
            name="Salary Custom",
            default_entry_type=EntryType.INCOME,
        )
        res_inflow = self.client.post(
            self.list_url,
            {
                "amount": "50000.00",
                "transaction_date": "2026-12-01",
                "category": self.food.id,
                "payment_way": "Salary Custom",
                "notes": "Monthly salary",
            },
            format="json",
        )
        self.assertEqual(res_inflow.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_inflow.data["entry_type"], EntryType.INCOME)

    def test_reject_invalid_amounts_and_dropdowns(self):
        for bad_amount in ("0.00", "-10.00", "12.345", "abc"):
            res = self.client.post(
                self.list_url,
                {
                    "amount": bad_amount,
                    "transaction_date": "2026-12-12",
                    "category": self.food.id,
                    "payment_way": "SBI Bank Account",
                },
                format="json",
            )
            self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

        # Invalid payment_way
        res_bad_pay = self.client.post(
            self.list_url,
            {
                "amount": "100.00",
                "transaction_date": "2026-12-12",
                "category": self.food.id,
                "payment_way": "Bitcoin",
            },
            format="json",
        )
        self.assertEqual(res_bad_pay.status_code, status.HTTP_400_BAD_REQUEST)

        # Foreign user's custom category
        res_foreign_cat = self.client.post(
            self.list_url,
            {
                "amount": "100.00",
                "transaction_date": "2026-12-12",
                "category": self.bob_cat.id,
                "payment_way": "SBI Bank Account",
            },
            format="json",
        )
        self.assertEqual(res_foreign_cat.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_isolation_on_list_and_detail(self):
        tx_a = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("250.00"),
            transaction_date=date(2026, 12, 12),
            category=self.food,
            payment_way="Kotak Bank Account",
        )
        self._auth(self.user_b)
        list_res = self.client.get(self.list_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 0)

        detail_res = self.client.get(reverse("transaction-detail", args=[tx_a.id]))
        self.assertEqual(detail_res.status_code, status.HTTP_404_NOT_FOUND)

    def test_legacy_transactions_load_edit_and_preserve_inflow_without_migration(self):
        legacy_gpay = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("250.00"),
            transaction_date=date(2025, 3, 10),
            category=self.food,
            payment_way="GPay UPI",
            notes="Legacy chai",
        )
        legacy_inflow = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("3000.00"),
            transaction_date=date(2025, 3, 11),
            category=self.food,
            payment_way="Send by Brother",
            notes="Legacy transfer",
        )
        self.assertEqual(legacy_inflow.entry_type, EntryType.INCOME)

        # Both legacy records load cleanly
        list_res = self.client.get(self.list_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 2)

        # Editing legacy record without changing payment_way succeeds
        patch_gpay = self.client.patch(
            reverse("transaction-detail", args=[legacy_gpay.id]),
            {"amount": "275.50", "notes": "Updated legacy chai"},
            format="json",
        )
        self.assertEqual(patch_gpay.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_gpay.data["payment_way"], "GPay UPI")
        self.assertEqual(patch_gpay.data["amount"], "275.50")

        # Editing legacy inflow preserves entry_type='income'
        patch_inflow = self.client.patch(
            reverse("transaction-detail", args=[legacy_inflow.id]),
            {"amount": "3500.00", "payment_way": "Send by Brother"},
            format="json",
        )
        self.assertEqual(patch_inflow.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_inflow.data["entry_type"], EntryType.INCOME)

        # Reject empty payment_way even on legacy edit
        bad_empty = self.client.patch(
            reverse("transaction-detail", args=[legacy_gpay.id]),
            {"payment_way": "   "},
            format="json",
        )
        self.assertEqual(bad_empty.status_code, status.HTTP_400_BAD_REQUEST)
