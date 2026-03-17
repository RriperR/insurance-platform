"""Admin registrations for policies."""

from django.contrib import admin

from apps.policies.models import InsurancePolicy


@admin.register(InsurancePolicy)
class InsurancePolicyAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    """Register issued policies in Django admin."""

    list_display = ("id", "policy_number", "application", "status", "valid_from", "valid_to")
    list_filter = ("status", "issue_date")
    search_fields = ("policy_number", "application__id", "application__client__email")
