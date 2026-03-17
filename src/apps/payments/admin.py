"""Admin registrations for payments."""

from django.contrib import admin

from apps.payments.models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    """Register payments in Django admin."""

    list_display = ("id", "application", "amount", "payment_status", "payment_date", "created_at")
    list_filter = ("payment_status", "created_at")
    search_fields = ("transaction_number", "application__id", "application__client__email")
