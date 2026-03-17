from django.urls import include, path

urlpatterns = [
    path("", include("apps.common.api.urls")),
    path("", include("apps.accounts.api.urls")),
]
