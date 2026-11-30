from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from warehouse.models import Location, Pallet


User = get_user_model()


class WarehousePermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="warehouse_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.auditor = User.objects.create_user(
            username="warehouse_auditor",
            password="TestPassword123!",
            role="AUDITOR",
        )

        self.technician = User.objects.create_user(
            username="warehouse_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

    def test_all_roles_can_view_locations_and_pallets(self):
        for user in [self.admin, self.auditor, self.technician]:
            self.client.force_authenticate(user=user)

            locations_response = self.client.get(reverse("locations"))
            pallets_response = self.client.get(reverse("pallets"))

            self.assertEqual(locations_response.status_code, 200)
            self.assertEqual(pallets_response.status_code, 200)

    def test_auditor_cannot_load_or_unload_pallets(self):
        location = Location.objects.create(
            code="B1",
            row=1,
            column=2,
            is_transfer_point=False,
        )

        pallet = Pallet.objects.create(
            pallet_number="PALLET-AUDIT",
            barcode="BARCODE-AUDIT",
            product_name="Test Product",
            quantity=10,
            location=location,
        )

        self.client.force_authenticate(user=self.auditor)

        load_response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-NEW",
                "barcode": "BARCODE-NEW",
                "product_name": "New Product",
                "quantity": 5,
                "destination": "C1",
            },
            format="json",
        )

        unload_response = self.client.post(
            reverse("unload-pallet", args=[pallet.id])
        )

        self.assertEqual(load_response.status_code, 403)
        self.assertEqual(unload_response.status_code, 403)


class WarehouseOperationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="operation_admin",
            password="TestPassword123!",
            role="ADMIN",
        )

        self.technician = User.objects.create_user(
            username="operation_technician",
            password="TestPassword123!",
            role="TECHNICIAN",
        )

        self.transfer_location = Location.objects.create(
            code="A1",
            row=1,
            column=1,
            is_transfer_point=True,
        )

        self.free_location = Location.objects.create(
            code="B1",
            row=1,
            column=2,
            is_transfer_point=False,
        )

    def test_admin_can_load_pallet(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-001",
                "barcode": "BARCODE-001",
                "product_name": "Laptop",
                "quantity": 10,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        pallet = Pallet.objects.get(pallet_number="PALLET-001")

        self.assertEqual(pallet.location, self.free_location)
        self.assertEqual(pallet.status, Pallet.Status.STORED)

    def test_technician_can_unload_pallet(self):
        pallet = Pallet.objects.create(
            pallet_number="PALLET-002",
            barcode="BARCODE-002",
            product_name="Keyboard",
            quantity=5,
            location=self.free_location,
        )

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            reverse("unload-pallet", args=[pallet.id])
        )

        self.assertEqual(response.status_code, 200)

        pallet.refresh_from_db()

        self.assertEqual(pallet.status, Pallet.Status.UNLOADED)
        self.assertIsNone(pallet.location)

    def test_loading_into_transfer_point_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-003",
                "barcode": "BARCODE-003",
                "product_name": "Monitor",
                "quantity": 2,
                "destination": "A1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            Pallet.objects.filter(
                pallet_number="PALLET-003"
            ).exists()
        )

    def test_loading_with_zero_quantity_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-004",
                "barcode": "BARCODE-004",
                "product_name": "Mouse",
                "quantity": 0,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_into_occupied_location_is_rejected(self):
        Pallet.objects.create(
            pallet_number="PALLET-005",
            barcode="BARCODE-005",
            product_name="Printer",
            quantity=1,
            location=self.free_location,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-006",
                "barcode": "BARCODE-006",
                "product_name": "Scanner",
                "quantity": 3,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_with_negative_quantity_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-007",
                "barcode": "BARCODE-007",
                "product_name": "Mouse",
                "quantity": -5,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_with_decimal_quantity_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-008",
                "barcode": "BARCODE-008",
                "product_name": "Mouse",
                "quantity": 2.5,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_duplicate_pallet_number_is_rejected(self):
        Pallet.objects.create(
            pallet_number="PALLET-009",
            barcode="BARCODE-009",
            product_name="Keyboard",
            quantity=5,
            location=self.free_location,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-009",
                "barcode": "BARCODE-NEW",
                "product_name": "Mouse",
                "quantity": 2,
                "destination": "C1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_duplicate_barcode_is_rejected(self):
        Pallet.objects.create(
            pallet_number="PALLET-010",
            barcode="BARCODE-010",
            product_name="Keyboard",
            quantity=5,
            location=self.free_location,
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-NEW",
                "barcode": "BARCODE-010",
                "product_name": "Mouse",
                "quantity": 2,
                "destination": "C1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_destination_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-011",
                "barcode": "BARCODE-011",
                "product_name": "Mouse",
                "quantity": 2,
                "destination": "Z9",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_required_fields_are_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-012",
                "product_name": "Mouse",
                "quantity": 2,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_whitespace_only_product_name_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            reverse("load-pallet"),
            {
                "pallet_number": "PALLET-013",
                "barcode": "BARCODE-013",
                "product_name": "   ",
                "quantity": 2,
                "destination": "B1",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)