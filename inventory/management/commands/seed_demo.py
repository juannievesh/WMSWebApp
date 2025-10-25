from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from warehouse.models import Warehouse, Location
from inventory.models import Item, InventoryServices
from orders.models import OrderServices


class Command(BaseCommand):
    help = "Seed demo data: warehouse, locations, items, inventory and an outbound order"

    def handle(self, *args, **options):  # noqa: ANN001, D401
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin")
            self.stdout.write(self.style.SUCCESS("Created default superuser admin/admin"))

        wh, _ = Warehouse.objects.get_or_create(code="MAIN", defaults={"name": "Main Warehouse"})

        loc_stock, _ = Location.objects.get_or_create(warehouse=wh, code="STOCK-01", defaults={"type": Location.LocationType.STOCK})
        loc_pick, _ = Location.objects.get_or_create(warehouse=wh, code="PICK-01", defaults={"type": Location.LocationType.PICKING})
        loc_recv, _ = Location.objects.get_or_create(warehouse=wh, code="RECV-01", defaults={"type": Location.LocationType.RECEIVING})
        loc_ship, _ = Location.objects.get_or_create(warehouse=wh, code="SHIP-01", defaults={"type": Location.LocationType.SHIPPING})

        item1, _ = Item.objects.get_or_create(sku="SKU-001", defaults={"name": "Widget A"})
        item2, _ = Item.objects.get_or_create(sku="SKU-002", defaults={"name": "Widget B"})
        item3, _ = Item.objects.get_or_create(sku="SKU-003", defaults={"name": "Widget C"})

        InventoryServices.adjust(item1, loc_stock, 100)
        InventoryServices.adjust(item2, loc_stock, 50)
        InventoryServices.adjust(item3, loc_stock, 25)

        order = OrderServices.create_outbound("OUT-1001", wh, [(item1, 10), (item2, 5)])
        OrderServices.reserve(order)

        self.stdout.write(self.style.SUCCESS("Seeded demo data successfully."))

