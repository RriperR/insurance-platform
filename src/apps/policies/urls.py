"""URL configuration for policy endpoints."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.policies.views import AdminPolicyViewSet, PolicyViewSet

policy_router = DefaultRouter()
policy_router.register("policies", PolicyViewSet, basename="policy")

admin_policy_router = DefaultRouter()
admin_policy_router.register("admin/policies", AdminPolicyViewSet, basename="admin-policy")

urlpatterns = [
    path("", include(policy_router.urls)),
    path("", include(admin_policy_router.urls)),
]
