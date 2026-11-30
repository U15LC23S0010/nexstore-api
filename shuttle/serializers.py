from rest_framework import serializers
from shuttle.models import Shuttle


class ShuttleSerializer(serializers.ModelSerializer):
    battery_percentage = serializers.IntegerField(
        min_value=0,
        max_value=100
    )

    class Meta:
        model = Shuttle
        fields = [
            "id",
            "identifier",
            "status",
            "battery_percentage",
        ]