from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.refresh_url = reverse("auth-refresh")
        self.me_url = reverse("auth-me")

    def test_register_success_returns_user_and_tokens(self):
        payload = {
            "username": "aswin",
            "email": "aswin@example.com",
            "password": "StrongPassword123!",
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["username"], "aswin")
        self.assertEqual(response.data["user"]["email"], "aswin@example.com")
        self.assertTrue(User.objects.filter(username="aswin").exists())

    def test_register_rejects_duplicate_email_or_username(self):
        User.objects.create_user(
            username="aswin", email="aswin@example.com", password="StrongPassword123!"
        )
        res_dup_user = self.client.post(
            self.register_url,
            {
                "username": "aswin",
                "email": "other@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_dup_user.status_code, status.HTTP_400_BAD_REQUEST)

        res_dup_email = self.client.post(
            self.register_url,
            {
                "username": "aswin2",
                "email": "aswin@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_dup_email.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_and_me_and_refresh(self):
        User.objects.create_user(
            username="aswin", email="aswin@example.com", password="StrongPassword123!"
        )
        login_res = self.client.post(
            self.login_url,
            {"username": "aswin", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_res.data)
        self.assertIn("refresh", login_res.data)
        self.assertEqual(login_res.data["user"]["username"], "aswin")

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        me_res = self.client.get(self.me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["email"], "aswin@example.com")

        refresh_res = self.client.post(
            self.refresh_url,
            {"refresh": login_res.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_res.data)

    def test_unauthenticated_me_rejected(self):
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_health_endpoint_is_public_and_reports_db_ok(self):
        self.client.credentials()
        res = self.client.get(reverse("health"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], "ok")
        self.assertEqual(res.data["database"], "ok")

    def test_invalid_login_rejected(self):
        User.objects.create_user(
            username="aswin", email="aswin@example.com", password="StrongPassword123!"
        )
        response = self.client.post(
            self.login_url,
            {"username": "aswin", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
