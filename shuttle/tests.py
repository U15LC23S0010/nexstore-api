from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from shuttle.models import Shuttle
from shuttle.serializers import ShuttleSerializer


User = get_user_model()


class ShuttlePermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="shuttle_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.auditor = User.objects.create_user(
            username="shuttle_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        self.technician = User.objects.create_user(
            username="shuttle_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

        self.shuttle = Shuttle.objects.create(
            identifier="TEST-SHUTTLE-01",
            status=Shuttle.Status.IDLE,
            battery_percentage=100,
        )

        self.list_url = reverse("shuttles-list")
        self.detail_url = reverse(
            "shuttles-detail",
            args=[self.shuttle.id],
        )

    def test_all_roles_can_view_shuttle_list(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            response = self.client.get(self.list_url)

            self.assertEqual(response.status_code, 200)

    def test_all_roles_can_view_shuttle_details(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            response = self.client.get(self.detail_url)

            self.assertEqual(response.status_code, 200)

    def test_all_roles_cannot_update_shuttle(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            response = self.client.patch(
                self.detail_url,
                {"status": "MOVING"},
                format="json",
            )

            self.assertEqual(response.status_code, 405)

    def test_all_roles_cannot_create_shuttle(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            response = self.client.post(
                self.list_url,
                {
                    "identifier": "NEW-SHUTTLE",
                    "status": "IDLE",
                    "battery_percentage": 100,
                },
                format="json",
            )

            self.assertEqual(response.status_code, 405)

    def test_all_roles_cannot_delete_shuttle(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            response = self.client.delete(self.detail_url)

            self.assertEqual(response.status_code, 405)

    def test_unauthenticated_user_cannot_view_shuttle(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 401)

    def test_shuttle_serializer_rejects_battery_above_100(self):
        serializer = ShuttleSerializer(
            data={"battery_percentage": 105},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("battery_percentage", serializer.errors)

    def test_shuttle_serializer_rejects_negative_battery(self):
        serializer = ShuttleSerializer(
            data={"battery_percentage": -5},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("battery_percentage", serializer.errors)

    def test_shuttle_serializer_accepts_valid_battery(self):
        for battery in [0, 100]:
            serializer = ShuttleSerializer(
                data={"battery_percentage": battery},
                partial=True,
            )

            self.assertTrue(
                serializer.is_valid(),
                serializer.errors,
            )