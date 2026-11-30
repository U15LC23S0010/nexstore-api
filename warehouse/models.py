from django.db import models


class Location(models.Model):
    code = models.CharField(max_length=2, unique=True)
    row = models.PositiveSmallIntegerField()
    column = models.PositiveSmallIntegerField()
    is_transfer_point = models.BooleanField(default=False)

    def __str__(self):
        return self.code


class Pallet(models.Model):
    class Status(models.TextChoices):
        STORED = "STORED", "Stored"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    location = models.OneToOneField(
        Location,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pallet",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.STORED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.pallet_number