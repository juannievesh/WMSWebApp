from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    WarehouseListView,
    WarehouseCreateView,
    WarehouseUpdateView,
    WarehouseDeleteView,
    LocationListView,
    LocationCreateView,
    LocationUpdateView,
    LocationDeleteView,
    WarehouseViewSet,
    LocationViewSet,
)

router = DefaultRouter()
router.register(r"api/v1/warehouses", WarehouseViewSet, basename="warehouse")
router.register(r"api/v1/locations", LocationViewSet, basename="location")

urlpatterns = [
    # UI
    path("warehouses/", WarehouseListView.as_view(), name="warehouse_list"),
    path("warehouses/new/", WarehouseCreateView.as_view(), name="warehouse_create"),
    path("warehouses/<int:pk>/edit/", WarehouseUpdateView.as_view(), name="warehouse_edit"),
    path("warehouses/<int:pk>/delete/", WarehouseDeleteView.as_view(), name="warehouse_delete"),

    path("locations/", LocationListView.as_view(), name="location_list"),
    path("locations/new/", LocationCreateView.as_view(), name="location_create"),
    path("locations/<int:pk>/edit/", LocationUpdateView.as_view(), name="location_edit"),
    path("locations/<int:pk>/delete/", LocationDeleteView.as_view(), name="location_delete"),

    # API
    path("", include(router.urls)),
]

