from django.urls import include, path

urlpatterns = [
    path("", include("apps.common.api.urls")),
    path("", include("apps.accounts.api.urls")),
    path("", include("apps.products.api.urls")),
    path("", include("apps.applications.urls")),
    path("", include("apps.payments.urls")),
    path("", include("apps.policies.urls")),
]
