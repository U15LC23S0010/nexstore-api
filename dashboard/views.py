from datetime import timedelta

from django.utils import timezone

from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrAuditor
from dashboard.models import OccupancySnapshot
from dashboard.serializers import OccupancySnapshotSerializer
from warehouse.models import Location, Pallet


class DashboardSummaryView(APIView):
    permission_classes = [IsAdminOrAuditor]

    def get(self, request):
        total_locations = Location.objects.filter(
            is_transfer_point=False
        ).count()

        occupied_count = Pallet.objects.filter(
            status=Pallet.Status.STORED,
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        free_count = max(total_locations - occupied_count, 0)

        return Response({
            "total_locations": total_locations,
            "occupied_count": occupied_count,
            "free_count": free_count,
        })


class OccupancyHistoryView(generics.ListAPIView):
    serializer_class = OccupancySnapshotSerializer
    permission_classes = [IsAdminOrAuditor]

    def get_queryset(self):
        today = timezone.localdate()
        start_date = today - timedelta(days=6)

        return OccupancySnapshot.objects.filter(
            date__gte=start_date,
            date__lte=today,
        ).order_by("date")