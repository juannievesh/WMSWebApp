from django.db import models


class Warehouse(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30, unique=True)

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Location(models.Model):
    class LocationType(models.TextChoices):
        STOCK = "STOCK", "Stock"
        PICKING = "PICKING", "Picking"
        RECEIVING = "RECEIVING", "Receiving"
        SHIPPING = "SHIPPING", "Shipping"

    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="locations")
    code = models.CharField(max_length=50)
    type = models.CharField(max_length=20, choices=LocationType.choices, default=LocationType.STOCK)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("warehouse", "code")

    def __str__(self) -> str:
        return f"{self.warehouse.code}:{self.code} ({self.type})"

