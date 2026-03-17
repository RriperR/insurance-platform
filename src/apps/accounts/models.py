"""Accounts domain models."""

from __future__ import annotations

from typing import Any

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.accounts.managers import UserManager


class UserRole(models.TextChoices):
    """Supported user roles."""

    CLIENT = "client", "Client"
    MANAGER = "manager", "Manager"
    ADMIN = "admin", "Admin"


class UserStatus(models.TextChoices):
    """Supported user statuses."""

    ACTIVE = "active", "Active"
    BLOCKED = "blocked", "Blocked"


class User(AbstractUser):
    """Custom user model with email authentication."""

    username = None  # type: ignore[assignment]
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=32, blank=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.CLIENT)
    status = models.CharField(max_length=20, choices=UserStatus.choices, default=UserStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    objects = UserManager()  # type: ignore[assignment,misc]

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Keep framework flags in sync with role and status.

        Args:
            *args: Positional arguments for model save.
            **kwargs: Keyword arguments for model save.
        """
        self.is_active = self.status == UserStatus.ACTIVE
        if self.role in {UserRole.MANAGER, UserRole.ADMIN} or self.is_superuser:
            self.is_staff = True
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        """Return a readable user label.

        Returns:
            String representation for the user.
        """
        return f"{self.full_name} <{self.email}>"


class ClientProfile(models.Model):
    """Extended client profile."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    passport_data = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True)
    birth_date = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        """Return a readable profile label.

        Returns:
            String representation for the profile.
        """
        return f"Profile<{self.user_id}>"
