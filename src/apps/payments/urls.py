"""URL configuration for payment endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.payments.views import PaymentCreateView, PaymentViewSet

payment_router = DefaultRouter()
payment_router.register("payments", PaymentViewSet, basename="payment")

urlpatterns = [
    path("payments/", PaymentCreateView.as_view(), name="payment-create"),
    path("", include(payment_router.urls)),
]
