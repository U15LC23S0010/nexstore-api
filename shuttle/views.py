from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from shuttle.models import Shuttle
from shuttle.serializers import ShuttleSerializer


class ShuttleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Shuttle.objects.all().order_by("id")
    serializer_class = ShuttleSerializer
    permission_classes = [IsAuthenticated]