from django.db import models


class Shuttle(models.Model):
    class Status(models.TextChoices):
        IDLE = "IDLE", "Idle"
        MOVING = "MOVING", "Moving"
        CHARGING = "CHARGING", "Charging"
        MAINTENANCE = "MAINTENANCE", "Maintenance"

    identifier = models.CharField(max_length=50, unique=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDLE,
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(battery_percentage__lte=100),
                name="shuttle_battery_max_100",
            ),
        ]

    def __str__(self):
        return self.identifier