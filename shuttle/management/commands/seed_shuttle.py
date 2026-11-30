from django.core.management.base import BaseCommand
from shuttle.models import Shuttle

class Command(BaseCommand):
    help = "Initialize the NexStore shuttle"

    def handle(self, *args, **options):
        shuttle, created = Shuttle.objects.get_or_create(
            identifier="SHUTTLE-01",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 100,
            },
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS("SHUTTLE-01 created successfully.")
            )
        else:
            self.stdout.write("SHUTTLE-01 already exists.")