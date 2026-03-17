"""URL configuration for insurance applications."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.applications.views import AdminApplicationViewSet, ApplicationViewSet

applications_router = DefaultRouter()
applications_router.register("applications", ApplicationViewSet, basename="application")

admin_applications_router = DefaultRouter()
admin_applications_router.register(
    "admin/applications",
    AdminApplicationViewSet,
    basename="admin-application",
)

urlpatterns = [
    path("", include(applications_router.urls)),
    path("", include(admin_applications_router.urls)),
]
