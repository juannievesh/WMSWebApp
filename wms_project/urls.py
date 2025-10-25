from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.db import connection
from django.http import HttpResponse, JsonResponse
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .views import DashboardView


def healthz(_request):
    return HttpResponse("ok")


def readyz(_request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return HttpResponse("ready")
    except Exception as exc:  # noqa: BLE001
        return JsonResponse({"error": str(exc)}, status=503)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", DashboardView.as_view(), name="dashboard"),
    # Health
    path("healthz", healthz),
    path("readyz", readyz),
    # API schema/docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    # App urls (UI + API)
    path("", include("warehouse.urls")),
    path("", include("inventory.urls")),
    path("", include("orders.urls")),
]
