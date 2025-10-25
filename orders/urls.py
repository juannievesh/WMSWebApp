from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    OrderListView,
    OrderCreateView,
    OrderUpdateView,
    OrderDeleteView,
    OrderViewSet,
    OrderLineViewSet,
)

router = DefaultRouter()
router.register(r"api/v1/orders", OrderViewSet, basename="order")
router.register(r"api/v1/orderlines", OrderLineViewSet, basename="orderline")

urlpatterns = [
    # UI
    path("orders/", OrderListView.as_view(), name="order_list"),
    path("orders/new/", OrderCreateView.as_view(), name="order_create"),
    path("orders/<int:pk>/edit/", OrderUpdateView.as_view(), name="order_edit"),
    path("orders/<int:pk>/delete/", OrderDeleteView.as_view(), name="order_delete"),
    # API
    path("", include(router.urls)),
]

