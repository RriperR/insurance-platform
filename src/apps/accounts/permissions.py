"""Permission helpers for accounts and backoffice APIs."""

from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from apps.accounts.models import UserRole, UserStatus


class IsAuthenticatedAndActive(BasePermission):
    """Allow only authenticated users with active status."""

    message = "Active authentication is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        """Check authentication and active domain status.

        Args:
            request: Current API request.
            view: Current DRF view.

        Returns:
            Whether access should be granted.
        """
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "status", None) == UserStatus.ACTIVE
            and getattr(user, "is_active", False)
        )


class IsAdminRole(BasePermission):
    """Allow access only to administrators."""

    message = "Admin role is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        """Check whether the current user is an active admin.

        Args:
            request: Current API request.
            view: Current DRF view.

        Returns:
            Whether access should be granted.
        """
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "role", None) == UserRole.ADMIN
            and getattr(user, "status", None) == UserStatus.ACTIVE
        )


class IsManagerOrAdmin(BasePermission):
    """Allow access to managers and administrators."""

    message = "Manager or admin role is required."

    def has_permission(self, request: Request, view: Any) -> bool:
        """Check whether the current user is an active manager/admin.

        Args:
            request: Current API request.
            view: Current DRF view.

        Returns:
            Whether access should be granted.
        """
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "role", None) in {UserRole.MANAGER, UserRole.ADMIN}
            and getattr(user, "status", None) == UserStatus.ACTIVE
        )
