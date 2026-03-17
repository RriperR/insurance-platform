"""Маршрутизация API продуктов."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.products.api.views import InsuranceProductViewSet

router = DefaultRouter()
router.register("products", InsuranceProductViewSet, basename="products")

urlpatterns = [
    path("", include(router.urls)),
]
