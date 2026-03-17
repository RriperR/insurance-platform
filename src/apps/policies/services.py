"""Service layer for policy issuance workflows."""

from __future__ import annotations

import uuid
from typing import cast

from django.utils import timezone

from apps.payments.models import Payment
from apps.policies.models import InsurancePolicy, PolicyStatus


def issue_policy_for_payment(payment: Payment) -> InsurancePolicy:
    """Create or return a policy for a confirmed payment."""
    existing_policy = cast(InsurancePolicy | None, getattr(payment.application, "policy", None))
    if existing_policy is not None:
        return existing_policy

    application = payment.application
    issue_date = timezone.localdate()
    policy_number = f"POL-{issue_date:%Y%m%d}-{uuid.uuid4().hex[:8].upper()}"
    return InsurancePolicy.objects.create(
        application=application,
        policy_number=policy_number,
        issue_date=issue_date,
        valid_from=application.start_date,
        valid_to=application.end_date,
        status=PolicyStatus.ACTIVE,
        pdf_url=f"/media/policies/{policy_number}.pdf",
    )
