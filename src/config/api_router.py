from django.urls import include, path

urlpatterns = [
    path("", include("apps.common.api.urls")),
]

