from rest_framework import serializers
from .models import Item, Inventory, Movement


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ["id", "sku", "name", "uom", "barcode", "is_active"]


class InventorySerializer(serializers.ModelSerializer):
    available = serializers.IntegerField(read_only=True)

    class Meta:
        model = Inventory
        fields = ["id", "item", "location", "on_hand", "allocated", "updated_at", "available"]


class MovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movement
        fields = [
            "id",
            "item",
            "from_location",
            "to_location",
            "qty",
            "reason",
            "created_by",
            "created_at",
        ]

