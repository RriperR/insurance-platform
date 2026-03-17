"""Permission helpers for insurance applications."""

from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from apps.accounts.permissions import IsManagerOrAdmin as _IsManagerOrAdmin
from apps.applications.models import InsuranceApplication


class IsApplicationOwner(BasePermission):
    """Allow access only to the owner of an application."""

    def has_object_permission(
        self,
        request: Request,
        view: Any,
        obj: InsuranceApplication,
    ) -> bool:
        """Check object-level ownership.

        Args:
            request: Current API request.
            view: Current DRF view.
            obj: Application instance.

        Returns:
            Whether the current user owns the application.
        """
        return obj.client_id == request.user.id


class IsManagerOrAdmin(_IsManagerOrAdmin):
    """Compatibility alias for backoffice access checks."""
