from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdminOrTechnician
from warehouse.models import Location, Pallet
from warehouse.serializers import LocationSerializer, PalletSerializer


class LocationListView(generics.ListAPIView):
    queryset = Location.objects.all().order_by("row", "column")
    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticated]


class PalletListView(generics.ListAPIView):
    queryset = Pallet.objects.filter(
        status=Pallet.Status.STORED
    ).select_related("location")
    serializer_class = PalletSerializer
    permission_classes = [IsAuthenticated]


class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    @transaction.atomic
    def post(self, request):
        pallet_number = request.data.get("pallet_number")
        barcode = request.data.get("barcode")
        product_name = request.data.get("product_name")
        raw_quantity = request.data.get("quantity")
        destination = request.data.get("destination")

        text_fields = {
            "pallet_number": pallet_number,
            "barcode": barcode,
            "product_name": product_name,
            "destination": destination,
        }

        for field_name, value in text_fields.items():
            if not isinstance(value, str) or not value.strip():
                return Response(
                    {"error": f"{field_name.replace('_', ' ').capitalize()} is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        pallet_number = pallet_number.strip()
        barcode = barcode.strip()
        product_name = product_name.strip()
        destination = destination.strip().upper()

        if len(pallet_number) > 50:
            return Response(
                {"error": "Pallet number cannot exceed 50 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(barcode) > 100:
            return Response(
                {"error": "Barcode cannot exceed 100 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(product_name) > 200:
            return Response(
                {"error": "Product name cannot exceed 200 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if isinstance(raw_quantity, bool):
            quantity = None
        elif isinstance(raw_quantity, int):
            quantity = raw_quantity
        elif isinstance(raw_quantity, str) and raw_quantity.strip().isdigit():
            quantity = int(raw_quantity.strip())
        else:
            quantity = None

        if quantity is None or quantity <= 0:
            return Response(
                {"error": "Quantity must be a positive integer."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Pallet.objects.filter(
            pallet_number=pallet_number
        ).exists():
            return Response(
                {"error": "Pallet number already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Pallet.objects.filter(barcode=barcode).exists():
            return Response(
                {"error": "Barcode already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        location = get_object_or_404(
            Location.objects.select_for_update(),
            code=destination,
        )

        if location.is_transfer_point:
            return Response(
                {"error": "A1 is a transfer point, not a storage location."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Pallet.objects.filter(
            location=location,
            status=Pallet.Status.STORED,
        ).exists():
            return Response(
                {"error": "Destination is already occupied."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pallet = Pallet.objects.create(
            pallet_number=pallet_number,
            barcode=barcode,
            product_name=product_name,
            quantity=quantity,
            location=location,
            status=Pallet.Status.STORED,
        )

        return Response(
            PalletSerializer(pallet).data,
            status=status.HTTP_201_CREATED,
        )


class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    @transaction.atomic
    def post(self, request, pallet_id):
        pallet = get_object_or_404(
            Pallet.objects.select_for_update(),
            id=pallet_id,
            status=Pallet.Status.STORED,
        )

        pallet.status = Pallet.Status.UNLOADED
        pallet.location = None
        pallet.save(update_fields=["status", "location", "updated_at"])

        return Response(
            {"message": f"Pallet {pallet.pallet_number} unloaded successfully."},
            status=status.HTTP_200_OK,
        )