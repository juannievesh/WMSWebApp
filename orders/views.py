from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from rest_framework import viewsets, decorators, response, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Order, OrderLine, OrderServices
from .serializers import OrderSerializer, OrderLineSerializer


class OrderListView(ListView):
    model = Order
    template_name = "orders/order_list.html"


class OrderCreateView(CreateView):
    model = Order
    fields = ["number", "type", "warehouse"]
    template_name = "orders/order_form.html"
    success_url = reverse_lazy("order_list")


class OrderUpdateView(UpdateView):
    model = Order
    fields = ["status"]
    template_name = "orders/order_form.html"
    success_url = reverse_lazy("order_list")


class OrderDeleteView(DeleteView):
    model = Order
    template_name = "orders/order_confirm_delete.html"
    success_url = reverse_lazy("order_list")


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.select_related("warehouse").all().order_by("-created_at")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["type", "status", "warehouse"]
    ordering_fields = ["created_at", "number"]
    search_fields = ["number"]

    @decorators.action(detail=True, methods=["post"], url_path="reserve")
    def reserve(self, request, pk=None):  # noqa: ANN001
        order = self.get_object()
        OrderServices.reserve(order)
        return response.Response(OrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="pick")
    def pick(self, request, pk=None):  # noqa: ANN001
        order = self.get_object()
        OrderServices.pick(order)
        return response.Response(OrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):  # noqa: ANN001
        order = self.get_object()
        OrderServices.complete(order)
        return response.Response(OrderSerializer(order).data)


class OrderLineViewSet(viewsets.ModelViewSet):
    queryset = OrderLine.objects.select_related("order", "item").all().order_by("id")
    serializer_class = OrderLineSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["order", "item"]
    ordering_fields = ["id"]

