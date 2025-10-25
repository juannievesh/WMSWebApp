from django.http import HttpResponseBadRequest
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from rest_framework import viewsets, decorators, response, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Item, Inventory, Movement, InventoryServices
from .serializers import ItemSerializer, InventorySerializer, MovementSerializer


class ItemListView(ListView):
    model = Item
    template_name = "inventory/item_list.html"


class ItemCreateView(CreateView):
    model = Item
    fields = ["sku", "name", "uom", "barcode", "is_active"]
    template_name = "inventory/item_form.html"
    success_url = reverse_lazy("item_list")


class ItemUpdateView(UpdateView):
    model = Item
    fields = ["sku", "name", "uom", "barcode", "is_active"]
    template_name = "inventory/item_form.html"
    success_url = reverse_lazy("item_list")


class ItemDeleteView(DeleteView):
    model = Item
    template_name = "inventory/item_confirm_delete.html"
    success_url = reverse_lazy("item_list")


class InventoryListView(ListView):
    model = Inventory
    template_name = "inventory/inventory_list.html"


class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all().order_by("id")
    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["sku", "name", "is_active"]
    search_fields = ["sku", "name"]
    ordering_fields = ["sku", "name", "id"]


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.select_related("item", "location").all().order_by("id")
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["item", "location", "location__warehouse"]
    ordering_fields = ["id", "on_hand", "allocated"]

    @decorators.action(detail=True, methods=["post"], url_path="adjust")
    def adjust(self, request, pk=None):  # noqa: ANN001
        inv = self.get_object()
        delta = request.data.get("delta")
        try:
            delta = int(delta)
        except Exception:  # noqa: BLE001
            return HttpResponseBadRequest("delta must be integer")
        InventoryServices.adjust(inv.item, inv.location, delta, user=request.user if request.user.is_authenticated else None)
        inv.refresh_from_db()
        return response.Response(InventorySerializer(inv).data, status=status.HTTP_200_OK)


class MovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Movement.objects.select_related("item", "from_location", "to_location").all().order_by("-created_at")
    serializer_class = MovementSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["item", "reason"]
    ordering_fields = ["created_at", "id"]

