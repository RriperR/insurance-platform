"""API views for insurance products."""

from __future__ import annotations

from typing import Any

from django.db.models import Q, QuerySet
from rest_framework import permissions, status, viewsets
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminRole
from apps.products.models import InsuranceProduct
from apps.products.serializers import InsuranceProductSerializer


def parse_bool(value: str | None) -> bool | None:
    """Parse query-string boolean values."""
    if value is None:
        return None

    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return None


class InsuranceProductViewSet(viewsets.ModelViewSet[InsuranceProduct]):
    """ViewSet for public catalog and admin CRUD operations."""

    serializer_class = InsuranceProductSerializer
    queryset = InsuranceProduct.objects.all()
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_permissions(self) -> list[permissions.BasePermission]:
        """Resolve permissions by request method."""
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [IsAdminRole()]

    def get_queryset(self) -> QuerySet[InsuranceProduct]:
        """Return products queryset with role-aware filtering."""
        queryset = InsuranceProduct.objects.all().order_by("id")
        request = self.request
        is_admin = IsAdminRole().has_permission(request, self)

        category = request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__iexact=category.strip())

        search = request.query_params.get("search")
        if search:
            term = search.strip()
            if term:
                queryset = queryset.filter(
                    Q(title__icontains=term) | Q(description__icontains=term)
                )

        is_active_raw = request.query_params.get("is_active")
        is_active = parse_bool(is_active_raw)

        if is_admin:
            if is_active is not None:
                queryset = queryset.filter(is_active=is_active)
            return queryset

        return queryset.filter(is_active=True)

    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Archive a product by deactivating it instead of hard delete."""
        instance = self.get_object()
        if instance.is_active:
            instance.is_active = False
            instance.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)
