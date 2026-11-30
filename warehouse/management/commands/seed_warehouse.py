from django.core.management.base import BaseCommand

from warehouse.models import Location


class Command(BaseCommand):
    help = "Initialize the 5x5 NexStore warehouse"

    def handle(self, *args, **options):
        columns = "ABCDE"
        created_count = 0
        updated_count = 0

        for row in range(1, 6):
            for column_index, column in enumerate(columns, start=1):
                code = f"{column}{row}"

                _, created = Location.objects.update_or_create(
                    code=code,
                    defaults={
                        "row": row,
                        "column": column_index,
                        "is_transfer_point": code == "A1",
                    },
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Warehouse initialized. "
                f"{created_count} locations created, "
                f"{updated_count} existing locations verified."
            )
        )