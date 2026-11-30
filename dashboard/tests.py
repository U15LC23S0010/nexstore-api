from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from dashboard.models import OccupancySnapshot


User = get_user_model()


class DashboardPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="test_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        self.technician = User.objects.create_user(
            username="test_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

    def test_admin_can_access_dashboard(self):
        self.client.force_authenticate(user=self.admin)

        summary_response = self.client.get(
            reverse("dashboard-summary")
        )
        history_response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(summary_response.status_code, 200)
        self.assertEqual(history_response.status_code, 200)

    def test_auditor_can_access_dashboard(self):
        self.client.force_authenticate(user=self.auditor)

        summary_response = self.client.get(
            reverse("dashboard-summary")
        )
        history_response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(summary_response.status_code, 200)
        self.assertEqual(history_response.status_code, 200)

    def test_technician_cannot_access_dashboard(self):
        self.client.force_authenticate(user=self.technician)

        summary_response = self.client.get(
            reverse("dashboard-summary")
        )
        history_response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(summary_response.status_code, 403)
        self.assertEqual(history_response.status_code, 403)

    def test_unauthenticated_user_cannot_access_dashboard(self):
        summary_response = self.client.get(
            reverse("dashboard-summary")
        )
        history_response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(summary_response.status_code, 401)
        self.assertEqual(history_response.status_code, 401)


class OccupancyHistoryTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="history_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.client.force_authenticate(user=self.admin)

    def test_history_returns_only_last_seven_days(self):
        today = timezone.localdate()

        OccupancySnapshot.objects.create(
            date=today - timedelta(days=7),
            occupied_count=5,
            free_count=19,
        )

        OccupancySnapshot.objects.create(
            date=today - timedelta(days=6),
            occupied_count=8,
            free_count=16,
        )

        OccupancySnapshot.objects.create(
            date=today,
            occupied_count=12,
            free_count=12,
        )

        response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

        self.assertEqual(
            response.data[0]["occupied_count"],
            8,
        )

        self.assertEqual(
            response.data[1]["occupied_count"],
            12,
        )

    def test_history_is_ordered_by_date(self):
        today = timezone.localdate()

        OccupancySnapshot.objects.create(
            date=today - timedelta(days=2),
            occupied_count=10,
            free_count=14,
        )

        OccupancySnapshot.objects.create(
            date=today - timedelta(days=1),
            occupied_count=15,
            free_count=9,
        )

        response = self.client.get(
            reverse("occupancy-history")
        )

        self.assertEqual(response.status_code, 200)
        self.assertLess(
            response.data[0]["date"],
            response.data[1]["date"],
        )