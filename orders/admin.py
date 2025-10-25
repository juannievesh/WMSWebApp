from django.contrib import admin
from .models import Order, OrderLine


class OrderLineInline(admin.TabularInline):
    model = OrderLine
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "type", "status", "warehouse", "created_at")
    list_filter = ("type", "status", "warehouse")
    search_fields = ("number",)
    inlines = [OrderLineInline]

