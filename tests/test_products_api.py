"""Tests for product API endpoints."""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.accounts.models import UserRole
from apps.products.models import InsuranceProduct


@pytest.mark.django_db
def test_public_catalog_returns_only_active_products() -> None:
    """Public list should not expose archived products."""
    InsuranceProduct.objects.create(
        title="Auto Protect",
        description="Car insurance product",
        category="auto",
        base_price=Decimal("10000.00"),
        duration_months=12,
        is_active=True,
    )
    InsuranceProduct.objects.create(
        title="Archived Product",
        description="Inactive entry",
        category="home",
        base_price=Decimal("5000.00"),
        duration_months=6,
        is_active=False,
    )

    client = APIClient()
    response = client.get("/api/products/")

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, list)
    assert len(payload) == 1
    assert payload[0]["title"] == "Auto Protect"
    assert payload[0]["is_active"] is True


@pytest.mark.django_db
def test_public_detail_returns_404_for_archived_product() -> None:
    """Public detail should hide archived products."""
    archived = InsuranceProduct.objects.create(
        title="Old Plan",
        description="Old insurance plan",
        category="travel",
        base_price=Decimal("1200.00"),
        duration_months=3,
        is_active=False,
    )

    client = APIClient()
    response = client.get(f"/api/products/{archived.id}/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_admin_can_create_and_archive_product() -> None:
    """Admin can create and archive a product."""
    user_model = get_user_model()
    admin = user_model.objects.create_user(
        email="admin@example.com",
        password="password123",
        full_name="Admin User",
        role=UserRole.ADMIN,
    )
    client = APIClient()
    client.force_authenticate(user=admin)

    create_response = client.post(
        "/api/products/",
        {
            "title": "Medical Plus",
            "description": "Extended health coverage",
            "category": "medical",
            "base_price": "8000.00",
            "duration_months": 12,
            "is_active": True,
        },
        format="json",
    )
    assert create_response.status_code == 201
    created_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/products/{created_id}/")
    assert delete_response.status_code == 204

    product = InsuranceProduct.objects.get(id=created_id)
    assert product.is_active is False


@pytest.mark.django_db
def test_non_admin_cannot_create_product() -> None:
    """User without admin role cannot create products."""
    user_model = get_user_model()
    user = user_model.objects.create_user(
        email="user@example.com",
        password="password123",
        full_name="Regular User",
        role=UserRole.CLIENT,
    )
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        "/api/products/",
        {
            "title": "Travel Basic",
            "description": "Travel insurance",
            "category": "travel",
            "base_price": "3000.00",
            "duration_months": 6,
        },
        format="json",
    )

    assert response.status_code == 403
