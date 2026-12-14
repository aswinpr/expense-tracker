from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import (
    EMIPlan,
    EMIStatus,
    PaymentAccount,
    Transaction,
    UserCategory,
    ensure_default_accounts_for_user,
)


class EMITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.food = UserCategory.objects.get(name="Food", is_default=True)
        self.shopping = UserCategory.objects.get(name="Shopping", is_default=True)
        ensure_default_accounts_for_user(self.user_a)
        ensure_default_accounts_for_user(self.user_b)

        self.sbi = PaymentAccount.objects.get(user=self.user_a, name="SBI Bank Account")
        self.sbi.opening_balance = Decimal("30000.00")
        self.sbi.save()

        self.icici = PaymentAccount.objects.get(
            user=self.user_a, name="ICICI Credit Card"
        )
        self.icici.credit_limit = Decimal("50000.00")
        self.icici.save()

        self.apl = PaymentAccount.objects.get(user=self.user_a, name="Amazon Pay Later")
        self.apl.credit_limit = Decimal("25000.00")
        self.apl.save()

        self.tx_url = reverse("transaction-list")
        self.accounts_url = reverse("account-list")
        self.emi_url = reverse("emi-list")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_convert_20000_purchase_no_cost_emi_no_double_counting_and_repay(self):
        # Regular unbilled spend on ICICI (₹2,000) + large purchase (₹20,000)
        self.client.post(
            self.tx_url,
            {
                "amount": "2000.00",
                "transaction_date": "2026-12-01",
                "category": self.food.id,
                "payment_way": "ICICI Credit Card",
                "notes": "Regular dinner",
            },
            format="json",
        )
        tx_res = self.client.post(
            self.tx_url,
            {
                "amount": "20000.00",
                "transaction_date": "2026-12-05",
                "category": self.shopping.id,
                "payment_way": "ICICI Credit Card",
                "notes": "Monitor",
            },
            format="json",
        )
        tx_id = tx_res.data["id"]

        # Convert ₹20,000 to 4-month 0% No-Cost EMI
        conv_res = self.client.post(
            reverse("transaction-convert-to-emi", args=[tx_id]),
            {
                "tenure_months": 4,
                "interest_rate": "0.00",
                "processing_fee": "0.00",
                "start_date": "2026-12-15",
            },
            format="json",
        )
        self.assertEqual(conv_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(conv_res.data["monthly_emi"], "5000.00")
        self.assertEqual(conv_res.data["paid_count"], 0)
        self.assertEqual(conv_res.data["remaining_principal"], "20000.00")
        self.assertEqual(len(conv_res.data["installments"]), 4)
        self.assertEqual(
            sum(Decimal(i["principal_component"]) for i in conv_res.data["installments"]),
            Decimal("20000.00"),
        )

        # Duplicate conversion rejected
        dup_res = self.client.post(
            reverse("transaction-convert-to-emi", args=[tx_id]),
            {"tenure_months": 3},
            format="json",
        )
        self.assertEqual(dup_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Credit limit blocked = 2000 regular + 20000 EMI = 22000 (NOT 42000)
        acc_res = self.client.get(self.accounts_url)
        icici_data = next(
            a for a in acc_res.data["accounts"] if a["name"] == "ICICI Credit Card"
        )
        self.assertEqual(icici_data["used_amount"], "22000.00")
        self.assertEqual(icici_data["available_credit"], "28000.00")

        # Summary outflows = 22000.00 (no double-counting)
        sum_res = self.client.get(reverse("transaction-summary"))
        self.assertEqual(sum_res.data["total_outflows"], "22000.00")

        # Pay Installment 1 from SBI Bank Account
        emi_id = conv_res.data["id"]
        pay_res = self.client.post(
            reverse("emi-pay-installment", args=[emi_id]),
            {"paid_from_account": self.sbi.id, "paid_date": "2026-12-15"},
            format="json",
        )
        self.assertEqual(pay_res.status_code, status.HTTP_200_OK)
        self.assertEqual(pay_res.data["paid_count"], 1)
        self.assertEqual(pay_res.data["remaining_principal"], "15000.00")

        # ICICI Available Credit restored by ₹5,000 (28000 -> 33000); SBI deducted ₹5,000 (30000 -> 25000)
        after_acc = self.client.get(self.accounts_url)
        acc_map = {a["name"]: a for a in after_acc.data["accounts"]}
        self.assertEqual(acc_map["ICICI Credit Card"]["used_amount"], "17000.00")
        self.assertEqual(acc_map["ICICI Credit Card"]["available_credit"], "33000.00")
        self.assertEqual(acc_map["SBI Bank Account"]["current_balance"], "25000.00")

    def test_interest_bearing_emi_direct_creation_and_completion(self):
        # Create new ₹10,000 EMI purchase directly on Amazon Pay Later (3 months @ 12% p.a. + ₹199 fee)
        create_res = self.client.post(
            self.emi_url,
            {
                "account": self.apl.id,
                "category": self.shopping.id,
                "principal_amount": "10000.00",
                "transaction_date": "2026-12-01",
                "tenure_months": 3,
                "interest_rate": "12.00",
                "processing_fee": "199.00",
                "start_date": "2026-12-15",
                "title": "Headphones",
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        installments = create_res.data["installments"]
        self.assertEqual(len(installments), 3)
        self.assertEqual(
            sum(Decimal(i["principal_component"]) for i in installments),
            Decimal("10000.00"),
        )
        self.assertEqual(installments[0]["fee_component"], "199.00")
        self.assertTrue(Decimal(installments[0]["interest_component"]) > Decimal("0.00"))

        emi_id = create_res.data["id"]
        inst1_total = Decimal(installments[0]["total_amount"])
        inst1_principal = Decimal(installments[0]["principal_component"])

        # Pay Installment 1 from SBI Bank Account
        pay1 = self.client.post(
            reverse("emi-pay-installment", args=[emi_id]),
            {"paid_from_account": self.sbi.id, "paid_date": "2026-12-15"},
            format="json",
        )
        self.assertEqual(pay1.status_code, status.HTTP_200_OK)

        # Paying already-paid installment #1 rejected
        dup_pay = self.client.post(
            reverse("emi-pay-installment", args=[emi_id]),
            {"installment_id": installments[0]["id"], "paid_from_account": self.sbi.id},
            format="json",
        )
        self.assertEqual(dup_pay.status_code, status.HTTP_400_BAD_REQUEST)

        # SBI deducted by total_amount (principal + interest + fee); APL restored by principal only
        acc_res = self.client.get(self.accounts_url)
        acc_map = {a["name"]: a for a in acc_res.data["accounts"]}
        self.assertEqual(
            Decimal(acc_map["SBI Bank Account"]["current_balance"]),
            Decimal("30000.00") - inst1_total,
        )
        self.assertEqual(
            Decimal(acc_map["Amazon Pay Later"]["used_amount"]),
            Decimal("10000.00") - inst1_principal,
        )

        # Pay remaining 2 installments -> status becomes 'completed'
        self.client.post(
            reverse("emi-pay-installment", args=[emi_id]),
            {"paid_from_account": self.sbi.id, "paid_date": "2027-01-15"},
            format="json",
        )
        pay3 = self.client.post(
            reverse("emi-pay-installment", args=[emi_id]),
            {"paid_from_account": self.sbi.id, "paid_date": "2027-02-15"},
            format="json",
        )
        self.assertEqual(pay3.data["status"], EMIStatus.COMPLETED)
        self.assertEqual(pay3.data["paid_count"], 3)
        self.assertEqual(pay3.data["remaining_principal"], "0.00")
        self.assertIsNone(pay3.data["next_due_date"])

    def test_validation_non_credit_rejection_and_user_isolation(self):
        # Cannot convert liquid SBI Bank Account expense to EMI
        sbi_tx = Transaction.objects.create(
            user=self.user_a,
            amount=Decimal("5000.00"),
            transaction_date=date(2026, 12, 10),
            category=self.food,
            payment_way="SBI Bank Account",
        )
        bad_conv = self.client.post(
            reverse("transaction-convert-to-emi", args=[sbi_tx.id]),
            {"tenure_months": 3},
            format="json",
        )
        self.assertEqual(bad_conv.status_code, status.HTTP_400_BAD_REQUEST)

        # User B cannot access User A's EMI plans
        plan = EMIPlan.objects.create(
            user=self.user_a,
            account=self.icici,
            principal_amount=Decimal("6000.00"),
            tenure_months=3,
            monthly_emi=Decimal("2000.00"),
            start_date=date(2026, 12, 15),
        )
        self._auth(self.user_b)
        self.assertEqual(len(self.client.get(self.emi_url).data), 0)
        self.assertEqual(
            self.client.post(
                reverse("emi-pay-installment", args=[plan.id]),
                {},
                format="json",
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
