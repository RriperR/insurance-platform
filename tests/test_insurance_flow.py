"""End-to-end tests for application, payment, and policy flow."""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.accounts.models import UserRole
from apps.products.models import InsuranceProduct


@pytest.mark.django_db
def test_application_payment_policy_happy_path() -> None:
    """Client can submit an application, pay it, and receive a policy."""
    user_model = get_user_model()
    client_user = user_model.objects.create_user(
        email="client@example.com",
        password="password123",
        full_name="Client User",
        role=UserRole.CLIENT,
    )
    manager_user = user_model.objects.create_user(
        email="manager@example.com",
        password="password123",
        full_name="Manager User",
        role=UserRole.MANAGER,
    )
    product = InsuranceProduct.objects.create(
        title="Auto Protect",
        description="Car insurance product",
        category="auto",
        base_price=Decimal("1000.00"),
        duration_months=12,
        is_active=True,
    )

    client_api = APIClient()
    client_api.force_authenticate(user=client_user)

    create_response = client_api.post(
        "/api/applications/",
        {
            "product": product.id,
            "insured_object": "Toyota Camry",
            "coverage_amount": "50000.00",
            "start_date": "2026-04-01",
            "end_date": "2027-03-31",
        },
        format="json",
    )
    assert create_response.status_code == 201
    application_id = create_response.json()["id"]

    calculate_response = client_api.post(f"/api/applications/{application_id}/calculate/")
    assert calculate_response.status_code == 200
    assert calculate_response.json()["total_price"] == "1500.00"

    submit_response = client_api.post(f"/api/applications/{application_id}/submit/")
    assert submit_response.status_code == 200
    assert submit_response.json()["status"] == "submitted"

    manager_api = APIClient()
    manager_api.force_authenticate(user=manager_user)
    approve_response = manager_api.patch(f"/api/admin/applications/{application_id}/approve/")
    assert approve_response.status_code == 200
    assert approve_response.json()["status"] == "approved"

    payment_response = client_api.post(
        "/api/payments/",
        {"application_id": application_id},
        format="json",
    )
    assert payment_response.status_code == 201
    payment_id = payment_response.json()["id"]

    confirm_response = client_api.post(f"/api/payments/{payment_id}/confirm/")
    assert confirm_response.status_code == 200
    assert confirm_response.json()["payment_status"] == "confirmed"

    policy_list_response = client_api.get("/api/policies/")
    assert policy_list_response.status_code == 200
    policy_payload = policy_list_response.json()
    assert isinstance(policy_payload, list)
    assert len(policy_payload) == 1
    assert policy_payload[0]["status"] == "active"

    policy_id = policy_payload[0]["id"]
    download_response = client_api.get(f"/api/policies/{policy_id}/download/")
    assert download_response.status_code == 200
    assert download_response.json()["pdf_url"].endswith(".pdf")
