"""Domain models for application payments."""

from __future__ import annotations

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.common.models import TimeStampedModel


class PaymentStatus(models.TextChoices):
    """Supported states of an application payment."""

    PENDING = "pending", "Pending"
    CONFIRMED = "confirmed", "Confirmed"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"


class Payment(TimeStampedModel):
    """Store a payment linked to an insurance application."""

    application = models.OneToOneField(
        "applications.InsuranceApplication",
        on_delete=models.CASCADE,
        related_name="payment",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    payment_date = models.DateTimeField(null=True, blank=True)
    payment_status = models.CharField(
        max_length=32,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
    )
    transaction_number = models.CharField(max_length=64, unique=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self) -> str:
        """Return a readable payment label."""
        return f"Payment #{self.pk} ({self.payment_status})"
