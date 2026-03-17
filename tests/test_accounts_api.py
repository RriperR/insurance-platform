"""Tests for accounts API endpoints."""

from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.accounts.models import UserRole, UserStatus


@pytest.mark.django_db
def test_register_login_me_and_profile_flow() -> None:
    """Client can register, login, inspect itself, and update profile."""
    client = APIClient()

    register_response = client.post(
        "/api/auth/register/",
        {
            "full_name": "Ivan Ivanov",
            "email": "ivan@example.com",
            "phone": "+79990001122",
            "password": "secret123",
        },
        format="json",
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/auth/login/",
        {"email": "ivan@example.com", "password": "secret123"},
        format="json",
    )
    assert login_response.status_code == 200
    access_token = login_response.json()["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
    me_response = client.get("/api/auth/me/")
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "ivan@example.com"
    assert me_response.json()["role"] == UserRole.CLIENT

    profile_response = client.patch(
        "/api/profile/",
        {
            "address": "Moscow",
            "passport_data": "1234 567890",
            "birth_date": "1990-01-01",
        },
        format="json",
    )
    assert profile_response.status_code == 200
    assert profile_response.json()["address"] == "Moscow"
    assert profile_response.json()["passport_data"] == "1234 567890"


@pytest.mark.django_db
def test_admin_can_block_user_and_blocked_user_cannot_login() -> None:
    """Admin can block a user and blocked users cannot login afterwards."""
    user_model = get_user_model()
    admin = user_model.objects.create_user(
        email="admin@example.com",
        password="password123",
        full_name="Admin User",
        role=UserRole.ADMIN,
    )
    user = user_model.objects.create_user(
        email="user@example.com",
        password="password123",
        full_name="Regular User",
        role=UserRole.CLIENT,
    )

    client = APIClient()
    client.force_authenticate(user=admin)
    status_response = client.patch(
        f"/api/users/{user.id}/status/",
        {"status": UserStatus.BLOCKED},
        format="json",
    )
    assert status_response.status_code == 200
    user.refresh_from_db()
    assert user.status == UserStatus.BLOCKED
    assert user.is_active is False

    client = APIClient()
    login_response = client.post(
        "/api/auth/login/",
        {"email": "user@example.com", "password": "password123"},
        format="json",
    )
    assert login_response.status_code == 401
