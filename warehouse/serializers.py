from rest_framework import serializers
from warehouse.models import Location, Pallet

class LocationSerializer(serializers.ModelSerializer):
    occupied = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = [
            "id",
            "code",
            "row",
            "column",
            "is_transfer_point",
            "occupied",
            "pallet",
        ]

    def get_occupied(self, obj):
        return Pallet.objects.filter(
            location=obj,
            status=Pallet.Status.STORED,
        ).exists()

    def get_pallet(self, obj):
        pallet = Pallet.objects.filter(
            location=obj,
            status=Pallet.Status.STORED,
        ).first()

        if not pallet:
            return None

        return {
            "id": pallet.id,
            "pallet_number": pallet.pallet_number,
            "barcode": pallet.barcode,
            "product_name": pallet.product_name,
            "quantity": pallet.quantity,
        }

class PalletSerializer(serializers.ModelSerializer):
    location = LocationSerializer(read_only=True)

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location",
            "status",
            "created_at",
            "updated_at",
        ]