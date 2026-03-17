"""Serializers for insurance application APIs."""

from __future__ import annotations

from datetime import date

from rest_framework import serializers

from apps.applications.models import InsuranceApplication
from apps.applications.services import validate_application_dates
from apps.products.models import InsuranceProduct


class ApplicationSerializer(serializers.ModelSerializer[InsuranceApplication]):
    """Serialize insurance applications for list and detail responses."""

    class Meta:
        model = InsuranceApplication
        fields = [
            "id",
            "client",
            "product",
            "insured_object",
            "coverage_amount",
            "start_date",
            "end_date",
            "total_price",
            "status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "client",
            "total_price",
            "status",
            "reviewed_by",
            "reviewed_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs: dict[str, object]) -> dict[str, object]:
        """Validate coverage dates on create and update.

        Args:
            attrs: Serializer-validated payload.

        Returns:
            Normalized attributes.
        """
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if isinstance(start_date, date) and isinstance(end_date, date):
            validate_application_dates(start_date=start_date, end_date=end_date)
        return attrs

    def validate_product(self, value: InsuranceProduct) -> InsuranceProduct:
        """Ensure a client can only apply for active products.

        Args:
            value: Product selected for the application.

        Returns:
            The validated product instance.
        """
        if not value.is_active:
            raise serializers.ValidationError(
                "Only active products are available for applications."
            )
        return value


class ApplicationCalculateSerializer(serializers.Serializer[dict[str, object]]):
    """Expose a price calculation result."""

    total_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)


class ApplicationRejectionSerializer(serializers.Serializer[dict[str, object]]):
    """Capture a rejection reason for an application review."""

    reason = serializers.CharField(max_length=2000)
