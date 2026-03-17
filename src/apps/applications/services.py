"""Service layer for insurance application workflows."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.applications.models import ApplicationStatus, InsuranceApplication


def validate_application_dates(start_date: date, end_date: date) -> None:
    """Ensure application coverage dates are coherent.

    Args:
        start_date: Coverage start date.
        end_date: Coverage end date.

    Raises:
        ValidationError: If the end date precedes the start date.
    """
    if end_date < start_date:
        raise ValidationError({"end_date": "End date must be greater than or equal to start date."})


def calculate_application_price(application: InsuranceApplication) -> Decimal:
    """Calculate a placeholder price from product price and coverage.

    Args:
        application: Target application instance.

    Returns:
        Calculated total price.
    """
    base_price = Decimal(getattr(application.product, "base_price", Decimal("0.00")))
    coverage_component = application.coverage_amount * Decimal("0.01")
    total_price = (base_price + coverage_component).quantize(Decimal("0.01"))
    application.total_price = total_price
    application.save(update_fields=["total_price", "updated_at"])
    return total_price


@transaction.atomic
def submit_application(application: InsuranceApplication) -> InsuranceApplication:
    """Move a draft application into the submitted state.

    Args:
        application: Application being submitted.

    Returns:
        Updated application.
    """
    if application.status != ApplicationStatus.DRAFT:
        raise ValidationError({"status": "Only draft applications can be submitted."})

    validate_application_dates(application.start_date, application.end_date)
    if application.total_price <= Decimal("0.00"):
        calculate_application_price(application)

    application.status = ApplicationStatus.SUBMITTED
    application.rejection_reason = ""
    application.reviewed_by = None
    application.reviewed_at = None
    application.save(
        update_fields=["status", "rejection_reason", "reviewed_by", "reviewed_at", "updated_at"]
    )
    return application


@transaction.atomic
def approve_application(
    application: InsuranceApplication,
    reviewer: object,
) -> InsuranceApplication:
    """Approve a submitted application.

    Args:
        application: Application being approved.
        reviewer: Backoffice user approving the application.

    Returns:
        Updated application.
    """
    if application.status not in {ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW}:
        raise ValidationError({"status": "Only submitted applications can be approved."})

    application.status = ApplicationStatus.APPROVED
    application.reviewed_by_id = getattr(reviewer, "pk", None)
    application.reviewed_at = timezone.now()
    application.rejection_reason = ""
    application.save(
        update_fields=["status", "reviewed_by", "reviewed_at", "rejection_reason", "updated_at"]
    )
    return application


@transaction.atomic
def reject_application(
    application: InsuranceApplication,
    reviewer: object,
    reason: str,
) -> InsuranceApplication:
    """Reject a submitted application with a mandatory reason.

    Args:
        application: Application being rejected.
        reviewer: Backoffice user rejecting the application.
        reason: Rejection explanation.

    Returns:
        Updated application.
    """
    if application.status not in {ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW}:
        raise ValidationError({"status": "Only submitted applications can be rejected."})
    if not reason.strip():
        raise ValidationError({"reason": "Rejection reason is required."})

    application.status = ApplicationStatus.REJECTED
    application.reviewed_by_id = getattr(reviewer, "pk", None)
    application.reviewed_at = timezone.now()
    application.rejection_reason = reason.strip()
    application.save(
        update_fields=["status", "reviewed_by", "reviewed_at", "rejection_reason", "updated_at"]
    )
    return application
