from django.contrib import admin
from .models import Item, Inventory, Movement


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "uom", "is_active")
    search_fields = ("sku", "name")
    list_filter = ("is_active",)


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ("item", "location", "on_hand", "allocated", "updated_at")
    list_filter = ("location__warehouse", "location__type")
    search_fields = ("item__sku", "location__code")


@admin.register(Movement)
class MovementAdmin(admin.ModelAdmin):
    list_display = ("item", "from_location", "to_location", "qty", "reason", "created_at")
    list_filter = ("reason", "created_at")
    search_fields = ("item__sku",)

