from django.views.generic import TemplateView
from django.db.models import Sum
from inventory.models import Item, Inventory
from orders.models import Order


class DashboardView(TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):  # noqa: ANN001
        ctx = super().get_context_data(**kwargs)
        ctx["items_count"] = Item.objects.count()
        ctx["inventory_total"] = Inventory.objects.aggregate(total=Sum("on_hand")).get("total") or 0
        ctx["orders_open"] = Order.objects.exclude(status=Order.Status.SHIPPED).count()
        return ctx

