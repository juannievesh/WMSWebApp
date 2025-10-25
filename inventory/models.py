from django.conf import settings
from django.db import models, transaction
from django.utils import timezone
from warehouse.models import Location


class Item(models.Model):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    uom = models.CharField(max_length=20, default="EA")
    barcode = models.CharField(max_length=64, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"


class Inventory(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    on_hand = models.IntegerField(default=0)
    allocated = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("item", "location")

    @property
    def available(self) -> int:
        return self.on_hand - self.allocated


class Movement(models.Model):
    class Reason(models.TextChoices):
        RECEIPT = "RECEIPT", "Receipt"
        PICK = "PICK", "Pick"
        MOVE = "MOVE", "Move"
        ADJUST = "ADJUST", "Adjust"

    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    from_location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, blank=True, null=True, related_name="moves_out"
    )
    to_location = models.ForeignKey(
        Location, on_delete=models.SET_NULL, blank=True, null=True, related_name="moves_in"
    )
    qty = models.IntegerField()
    reason = models.CharField(max_length=10, choices=Reason.choices)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)


class InventoryServices:
    @staticmethod
    @transaction.atomic
    def adjust(item: Item, location: Location, delta: int, user=None) -> Inventory:
        inv, _ = Inventory.objects.select_for_update().get_or_create(item=item, location=location)
        inv.on_hand = inv.on_hand + int(delta)
        if inv.on_hand < 0:
            raise ValueError("Inventory on_hand cannot be negative")
        inv.save()
        Movement.objects.create(
            item=item,
            from_location=None if delta >= 0 else location,
            to_location=location if delta >= 0 else None,
            qty=abs(delta),
            reason=Movement.Reason.ADJUST,
            created_by=user,
        )
        return inv

