"""Service layer for payment workflows."""

from __future__ import annotations

import uuid
from typing import cast

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.applications.models import ApplicationStatus, InsuranceApplication
from apps.payments.models import Payment, PaymentStatus


@transaction.atomic
def create_payment_for_application(application: InsuranceApplication) -> Payment:
    """Create a pending payment for an approved application."""
    if application.status != ApplicationStatus.APPROVED:
        raise ValidationError(
            {"application_id": "Payment is available only for approved applications."}
        )

    existing_payment = cast(Payment | None, getattr(application, "payment", None))
    if existing_payment is not None:
        return existing_payment

    return Payment.objects.create(
        application=application,
        amount=application.total_price,
        transaction_number=uuid.uuid4().hex[:16].upper(),
    )


@transaction.atomic
def confirm_payment(payment: Payment) -> Payment:
    """Confirm a payment and issue a policy."""
    if payment.payment_status != PaymentStatus.PENDING:
        raise ValidationError({"payment_status": "Only pending payments can be confirmed."})

    payment.payment_status = PaymentStatus.CONFIRMED
    payment.payment_date = timezone.now()
    payment.save(update_fields=["payment_status", "payment_date", "updated_at"])

    application = payment.application
    application.status = ApplicationStatus.PAID
    application.save(update_fields=["status", "updated_at"])

    from apps.policies.services import issue_policy_for_payment

    issue_policy_for_payment(payment)
    return payment
