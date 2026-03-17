"""Serializers for policy APIs."""

from rest_framework import serializers

from apps.policies.models import InsurancePolicy


class InsurancePolicySerializer(serializers.ModelSerializer[InsurancePolicy]):
    """Serialize issued policies."""

    class Meta:
        model = InsurancePolicy
        fields = [
            "id",
            "application",
            "policy_number",
            "issue_date",
            "valid_from",
            "valid_to",
            "status",
            "pdf_url",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields
