"""Domain models for issued insurance policies."""

from __future__ import annotations

from django.db import models

from apps.common.models import TimeStampedModel


class PolicyStatus(models.TextChoices):
    """Supported states of an insurance policy."""

    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"


class InsurancePolicy(TimeStampedModel):
    """Store an issued insurance policy."""

    application = models.OneToOneField(
        "applications.InsuranceApplication",
        on_delete=models.CASCADE,
        related_name="policy",
    )
    policy_number = models.CharField(max_length=64, unique=True)
    issue_date = models.DateField()
    valid_from = models.DateField()
    valid_to = models.DateField()
    status = models.CharField(
        max_length=32,
        choices=PolicyStatus.choices,
        default=PolicyStatus.ACTIVE,
    )
    pdf_url = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Insurance policy"
        verbose_name_plural = "Insurance policies"

    def __str__(self) -> str:
        """Return a readable policy label."""
        return self.policy_number
