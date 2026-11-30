from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


class AccountPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="accounts_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.auditor = User.objects.create_user(
            username="accounts_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        self.technician = User.objects.create_user(
            username="accounts_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

        self.list_url = reverse("users-list")

    def test_admin_can_view_users(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

    def test_auditor_cannot_manage_users(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 403)

    def test_technician_cannot_manage_users(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_manage_users(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 401)


class AccountOperationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="operation_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.target_user = User.objects.create_user(
            username="target_user",
            password="OldPassword123!",
            role="TECHNICIAN",
        )

        self.client.force_authenticate(user=self.admin)

    def test_admin_can_create_user(self):
        response = self.client.post(
            reverse("users-list"),
            {
                "username": "new_technician",
                "password": "NewPassword123!",
                "first_name": "Test",
                "last_name": "User",
                "email": "test@example.com",
                "role": "TECHNICIAN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        user = User.objects.get(username="new_technician")

        self.assertEqual(user.role, "TECHNICIAN")
        self.assertTrue(user.check_password("NewPassword123!"))

    def test_admin_can_reset_user_password(self):
        response = self.client.post(
            reverse(
                "users-reset-password",
                args=[self.target_user.id],
            ),
            {"password": "UpdatedPassword123!"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.target_user.refresh_from_db()

        self.assertTrue(
            self.target_user.check_password("UpdatedPassword123!")
        )

    def test_short_password_reset_is_rejected(self):
        response = self.client.post(
            reverse(
                "users-reset-password",
                args=[self.target_user.id],
            ),
            {"password": "short"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_admin_can_deactivate_another_user(self):
        response = self.client.delete(
            reverse(
                "users-detail",
                args=[self.target_user.id],
            )
        )

        self.assertEqual(response.status_code, 204)

        self.target_user.refresh_from_db()

        self.assertFalse(self.target_user.is_active)
        self.assertTrue(
            User.objects.filter(id=self.target_user.id).exists()
        )

    def test_admin_cannot_deactivate_own_account(self):
        response = self.client.delete(
            reverse(
                "users-detail",
                args=[self.admin.id],
            )
        )

        self.assertEqual(response.status_code, 403)

        self.admin.refresh_from_db()

        self.assertTrue(self.admin.is_active)

    def test_common_password_is_rejected_when_creating_user(self):
        response = self.client.post(
            reverse("users-list"),
            {
                "username": "weak_password_user",
                "password": "password",
                "role": "TECHNICIAN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            User.objects.filter(
                username="weak_password_user"
            ).exists()
        )

    def test_numeric_password_is_rejected_when_creating_user(self):
        response = self.client.post(
            reverse("users-list"),
            {
                "username": "numeric_password_user",
                "password": "12345678",
                "role": "TECHNICIAN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            User.objects.filter(
                username="numeric_password_user"
            ).exists()
        )

    def test_common_password_is_rejected_when_resetting_password(self):
        response = self.client.post(
            reverse(
                "users-reset-password",
                args=[self.target_user.id],
            ),
            {"password": "password"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.target_user.refresh_from_db()

        self.assertTrue(
            self.target_user.check_password("OldPassword123!")
        )