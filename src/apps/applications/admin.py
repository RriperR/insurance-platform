"""Admin registrations for insurance applications."""

from django.contrib import admin

from apps.applications.models import InsuranceApplication


@admin.register(InsuranceApplication)
class InsuranceApplicationAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    """Register insurance applications in Django admin."""

    list_display = ("id", "client", "product", "status", "total_price", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("id", "insured_object", "client__email", "client__full_name")
