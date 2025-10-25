from django.core.management.base import BaseCommand
from warehouse.models import Warehouse, Location
from inventory.models import Item, InventoryServices


class Command(BaseCommand):
    help = "Create demo movements by adjusting stock up and down"

    def handle(self, *args, **options):  # noqa: ANN001, D401
        wh = Warehouse.objects.first()
        if not wh:
            self.stdout.write(self.style.ERROR("No warehouse found. Run seed_demo first."))
            return
        loc = Location.objects.filter(warehouse=wh, type=Location.LocationType.STOCK).first()
        if not loc:
            self.stdout.write(self.style.ERROR("No STOCK location found. Run seed_demo first."))
            return
        item = Item.objects.first()
        if not item:
            self.stdout.write(self.style.ERROR("No items found. Run seed_demo first."))
            return

        InventoryServices.adjust(item, loc, 5)
        InventoryServices.adjust(item, loc, -2)
        self.stdout.write(self.style.SUCCESS("Created demo movements (adjust +5, -2)."))

