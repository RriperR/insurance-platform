"""Serializers for payment APIs."""

from __future__ import annotations

from rest_framework import serializers

from apps.payments.models import Payment


class PaymentSerializer(serializers.ModelSerializer[Payment]):
    """Serialize payment records."""

    class Meta:
        model = Payment
        fields = [
            "id",
            "application",
            "amount",
            "payment_date",
            "payment_status",
            "transaction_number",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "amount",
            "payment_date",
            "payment_status",
            "transaction_number",
            "created_at",
            "updated_at",
        ]


class PaymentCreateSerializer(serializers.Serializer[dict[str, object]]):
    """Capture the application used to create a payment."""

    application_id = serializers.IntegerField()
