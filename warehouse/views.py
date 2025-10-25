from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Warehouse, Location
from .serializers import WarehouseSerializer, LocationSerializer


class WarehouseListView(ListView):
    model = Warehouse
    template_name = "warehouse/warehouse_list.html"


class WarehouseCreateView(CreateView):
    model = Warehouse
    fields = ["name", "code"]
    template_name = "warehouse/warehouse_form.html"
    success_url = reverse_lazy("warehouse_list")


class WarehouseUpdateView(UpdateView):
    model = Warehouse
    fields = ["name", "code"]
    template_name = "warehouse/warehouse_form.html"
    success_url = reverse_lazy("warehouse_list")


class WarehouseDeleteView(DeleteView):
    model = Warehouse
    template_name = "warehouse/warehouse_confirm_delete.html"
    success_url = reverse_lazy("warehouse_list")


class LocationListView(ListView):
    model = Location
    template_name = "warehouse/location_list.html"


class LocationCreateView(CreateView):
    model = Location
    fields = ["warehouse", "code", "type", "is_active"]
    template_name = "warehouse/location_form.html"
    success_url = reverse_lazy("location_list")


class LocationUpdateView(UpdateView):
    model = Location
    fields = ["warehouse", "code", "type", "is_active"]
    template_name = "warehouse/location_form.html"
    success_url = reverse_lazy("location_list")


class LocationDeleteView(DeleteView):
    model = Location
    template_name = "warehouse/location_confirm_delete.html"
    success_url = reverse_lazy("location_list")


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all().order_by("id")
    serializer_class = WarehouseSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["code", "name"]
    search_fields = ["code", "name"]
    ordering_fields = ["code", "name", "id"]


class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.select_related("warehouse").all().order_by("id")
    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["warehouse", "type", "is_active", "code"]
    search_fields = ["code"]
    ordering_fields = ["code", "id"]

