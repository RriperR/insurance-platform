"""DRF views for insurance policies."""

from django.db.models import QuerySet
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminRole
from apps.policies.models import InsurancePolicy
from apps.policies.serializers import InsurancePolicySerializer


class PolicyViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet[InsurancePolicy],
):
    """Expose client endpoints for issued policies."""

    serializer_class = InsurancePolicySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet[InsurancePolicy]:
        """Return policies available to the current user."""
        queryset = InsurancePolicy.objects.select_related("application", "application__client")
        if IsAdminRole().has_permission(self.request, self):
            return queryset
        return queryset.filter(application__client_id=getattr(self.request.user, "id", None))

    @action(detail=True, methods=["get"])
    def download(self, request: Request, pk: str | None = None) -> Response:
        """Return the generated policy document link."""
        policy = self.get_object()
        return Response({"policy_number": policy.policy_number, "pdf_url": policy.pdf_url})


class AdminPolicyViewSet(mixins.ListModelMixin, viewsets.GenericViewSet[InsurancePolicy]):
    """Expose admin-only list access to all policies."""

    serializer_class = InsurancePolicySerializer
    permission_classes = [IsAuthenticated, IsAdminRole]
    queryset = (
        InsurancePolicy.objects.select_related("application", "application__client")
        .order_by("-created_at")
    )
