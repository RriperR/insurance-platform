"""Managers for the custom accounts models."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib.auth.base_user import BaseUserManager

if TYPE_CHECKING:
    from apps.accounts.models import User


class UserManager(BaseUserManager["User"]):
    """Manager for the email-based user model."""

    use_in_migrations = True

    def create_user(self, email: str, password: str | None = None, **extra_fields: Any) -> User:
        """Create a regular user.

        Args:
            email: User email used as the login identifier.
            password: Raw password value.
            **extra_fields: Additional model fields.

        Returns:
            The created user instance.

        Raises:
            ValueError: If email is missing.
        """
        if not email:
            raise ValueError("Email is required.")

        extra_fields.pop("username", None)
        email = self.normalize_email(email)
        extra_fields.setdefault("role", "client")
        extra_fields.setdefault("status", "active")
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> User:
        """Create a superuser with the admin role.

        Args:
            email: Superuser email.
            password: Raw password value.
            **extra_fields: Additional model fields.

        Returns:
            The created superuser instance.

        Raises:
            ValueError: If mandatory superuser flags are missing.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")
        extra_fields.setdefault("status", "active")

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)
