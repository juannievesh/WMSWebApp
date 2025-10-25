from django.db import models, transaction
from django.utils import timezone
from warehouse.models import Warehouse, Location
from inventory.models import Item, Inventory, Movement


class Order(models.Model):
    class OrderType(models.TextChoices):
        INBOUND = "INBOUND", "Inbound"
        OUTBOUND = "OUTBOUND", "Outbound"

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        PICKING = "PICKING", "Picking"
        PACKED = "PACKED", "Packed"
        SHIPPED = "SHIPPED", "Shipped"
        CANCELLED = "CANCELLED", "Cancelled"

    number = models.CharField(max_length=50, unique=True)
    type = models.CharField(max_length=10, choices=OrderType.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"{self.number} ({self.type})"


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    item = models.ForeignKey(Item, on_delete=models.PROTECT)
    qty_requested = models.IntegerField()
    qty_fulfilled = models.IntegerField(default=0)

    def clean(self):
        if self.qty_fulfilled > self.qty_requested:
            from django.core.exceptions import ValidationError

            raise ValidationError("qty_fulfilled cannot exceed qty_requested")

    def __str__(self) -> str:
        return f"{self.order.number} - {self.item.sku} ({self.qty_fulfilled}/{self.qty_requested})"


class OrderServices:
    @staticmethod
    @transaction.atomic
    def create_outbound(number: str, warehouse: Warehouse, lines: list[tuple[Item, int]]) -> Order:
        order = Order.objects.create(number=number, type=Order.OrderType.OUTBOUND, warehouse=warehouse)
        for item, qty in lines:
            OrderLine.objects.create(order=order, item=item, qty_requested=int(qty))
        return order

    @staticmethod
    @transaction.atomic
    def reserve(order: Order) -> Order:
        if order.type != Order.OrderType.OUTBOUND:
            return order
        order.status = Order.Status.PICKING
        order.save()
        # Allocate from STOCK locations within the warehouse
        stock_locations = Location.objects.filter(warehouse=order.warehouse, type=Location.LocationType.STOCK, is_active=True)
        for line in order.lines.select_related("item").all():
            remaining = line.qty_requested - line.qty_fulfilled
            if remaining <= 0:
                continue
            for loc in stock_locations.select_for_update():
                inv, _ = Inventory.objects.get_or_create(item=line.item, location=loc)
                can_alloc = max(0, inv.on_hand - inv.allocated)
                if can_alloc <= 0:
                    continue
                alloc = min(can_alloc, remaining)
                inv.allocated += alloc
                inv.save()
                remaining -= alloc
                if remaining == 0:
                    break
            if remaining > 0:
                raise ValueError(f"Insufficient stock for item {line.item.sku}")
        return order

    @staticmethod
    @transaction.atomic
    def pick(order: Order, picking_location: Location | None = None) -> Order:
        if order.status not in (Order.Status.PICKING, Order.Status.NEW):
            return order
        ship_loc = Location.objects.filter(warehouse=order.warehouse, type=Location.LocationType.SHIPPING).first()
        if not ship_loc:
            raise ValueError("No SHIPPING location configured")
        stock_locations = Location.objects.filter(warehouse=order.warehouse, type=Location.LocationType.STOCK, is_active=True)

        for line in order.lines.select_related("item").all():
            remaining = line.qty_requested - line.qty_fulfilled
            if remaining <= 0:
                continue
            for loc in stock_locations.select_for_update():
                inv, _ = Inventory.objects.get_or_create(item=line.item, location=loc)
                available_alloc = min(inv.allocated, inv.on_hand)
                if available_alloc <= 0:
                    continue
                pick_qty = min(available_alloc, remaining)
                inv.on_hand -= pick_qty
                inv.allocated -= pick_qty
                inv.save()
                Movement.objects.create(item=line.item, from_location=loc, to_location=ship_loc, qty=pick_qty, reason=Movement.Reason.PICK)
                line.qty_fulfilled += pick_qty
                remaining -= pick_qty
                if remaining == 0:
                    break
            if remaining > 0:
                raise ValueError(f"Allocated stock missing for item {line.item.sku}")
        order.status = Order.Status.PACKED
        order.save()
        return order

    @staticmethod
    @transaction.atomic
    def complete(order: Order) -> Order:
        if order.status != Order.Status.PACKED:
            return order
        order.status = Order.Status.SHIPPED
        order.save()
        return order

