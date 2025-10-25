from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ItemListView,
    ItemCreateView,
    ItemUpdateView,
    ItemDeleteView,
    InventoryListView,
    ItemViewSet,
    InventoryViewSet,
    MovementViewSet,
)

router = DefaultRouter()
router.register(r"api/v1/items", ItemViewSet, basename="item")
router.register(r"api/v1/inventory", InventoryViewSet, basename="inventory")
router.register(r"api/v1/movements", MovementViewSet, basename="movement")

urlpatterns = [
    # UI
    path("items/", ItemListView.as_view(), name="item_list"),
    path("items/new/", ItemCreateView.as_view(), name="item_create"),
    path("items/<int:pk>/edit/", ItemUpdateView.as_view(), name="item_edit"),
    path("items/<int:pk>/delete/", ItemDeleteView.as_view(), name="item_delete"),
    path("inventory/", InventoryListView.as_view(), name="inventory_list"),
    # API
    path("", include(router.urls)),
]

