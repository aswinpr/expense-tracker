from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from expenses.models import DEFAULT_CATEGORIES, PaymentWay, Transaction, UserCategory


class CategoryTests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.list_url = reverse("category-list")
        self._auth(self.user_a)

    def _auth(self, user):
        token = str(RefreshToken.for_user(user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_list_includes_all_10_default_categories(self):
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        names = [item["name"] for item in res.data]
        for default_name in DEFAULT_CATEGORIES:
            self.assertIn(default_name, names)

    def test_create_custom_category_is_scoped_to_user(self):
        res = self.client.post(self.list_url, {"name": "Gifts"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["name"], "Gifts")
        self.assertFalse(res.data["is_default"])

        self._auth(self.user_b)
        bob_res = self.client.get(self.list_url)
        bob_names = [item["name"] for item in bob_res.data]
        self.assertNotIn("Gifts", bob_names)

    def test_reject_duplicate_default_or_custom_category_case_insensitive(self):
        res_default_dup = self.client.post(
            self.list_url, {"name": "  food  "}, format="json"
        )
        self.assertEqual(res_default_dup.status_code, status.HTTP_400_BAD_REQUEST)

        self.client.post(self.list_url, {"name": "Gifts"}, format="json")
        res_custom_dup = self.client.post(
            self.list_url, {"name": "gifts"}, format="json"
        )
        self.assertEqual(res_custom_dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_custom_category_rules(self):
        custom = UserCategory.objects.create(user=self.user_a, name="Gifts")
        default_cat = UserCategory.objects.filter(is_default=True).first()

        # Cannot delete default category
        del_default = self.client.delete(
            reverse("category-detail", args=[default_cat.id])
        )
        self.assertIn(
            del_default.status_code,
            (status.HTTP_400_BAD_REQUEST, status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND),
        )

        # Cannot delete if referenced by a transaction
        Transaction.objects.create(
            user=self.user_a,
            amount="100.00",
            transaction_date="2026-12-12",
            category=custom,
            payment_way=PaymentWay.GPAY_UPI,
        )
        del_used = self.client.delete(reverse("category-detail", args=[custom.id]))
        self.assertEqual(del_used.status_code, status.HTTP_409_CONFLICT)

        # Can delete once unreferenced
        Transaction.objects.filter(category=custom).delete()
        del_ok = self.client.delete(reverse("category-detail", args=[custom.id]))
        self.assertEqual(del_ok.status_code, status.HTTP_204_NO_CONTENT)
