from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from dashboard.models import OccupancySnapshot
from warehouse.models import Pallet


class Command(BaseCommand):
    help = "Create reproducible seven-day warehouse occupancy history"

    def handle(self, *args, **options):
        today = timezone.localdate()

        sample_occupied = [8, 10, 9, 12, 11, 13]

        for days_ago, occupied in enumerate(
            reversed(sample_occupied), start=1
        ):
            snapshot_date = today - timedelta(days=days_ago)

            OccupancySnapshot.objects.update_or_create(
                date=snapshot_date,
                defaults={
                    "occupied_count": occupied,
                    "free_count": 24 - occupied,
                },
            )

        occupied_today = Pallet.objects.filter(
            status=Pallet.Status.STORED,
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        OccupancySnapshot.objects.update_or_create(
            date=today,
            defaults={
                "occupied_count": occupied_today,
                "free_count": 24 - occupied_today,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Seven-day occupancy history created successfully."
            )
        )