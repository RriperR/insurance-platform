"""Сериализаторы API продуктов."""

from rest_framework import serializers

from apps.products.models import InsuranceProduct


class InsuranceProductSerializer(serializers.ModelSerializer[InsuranceProduct]):
    """Сериализатор ресурса страхового продукта."""

    class Meta:
        model = InsuranceProduct
        fields = (
            "id",
            "title",
            "description",
            "category",
            "base_price",
            "duration_months",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")
