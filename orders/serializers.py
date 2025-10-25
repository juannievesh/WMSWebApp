from rest_framework import serializers
from .models import Order, OrderLine


class OrderLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderLine
        fields = ["id", "order", "item", "qty_requested", "qty_fulfilled"]

    def validate(self, attrs):
        qty_requested = attrs.get("qty_requested", self.instance.qty_requested if self.instance else None)
        qty_fulfilled = attrs.get("qty_fulfilled", self.instance.qty_fulfilled if self.instance else 0)
        if qty_fulfilled is not None and qty_requested is not None and qty_fulfilled > qty_requested:
            raise serializers.ValidationError("qty_fulfilled cannot exceed qty_requested")
        return attrs


class OrderSerializer(serializers.ModelSerializer):
    lines = OrderLineSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "number", "type", "status", "warehouse", "created_at", "lines"]

