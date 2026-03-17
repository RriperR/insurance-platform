"""DRF views for insurance application workflows."""

from django.db.models import QuerySet
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.serializers import BaseSerializer

from apps.applications.models import ApplicationStatus, InsuranceApplication
from apps.applications.permissions import IsManagerOrAdmin
from apps.applications.serializers import (
    ApplicationCalculateSerializer,
    ApplicationRejectionSerializer,
    ApplicationSerializer,
)
from apps.applications.services import (
    approve_application,
    calculate_application_price,
    reject_application,
    submit_application,
)


class ApplicationViewSet(viewsets.ModelViewSet[InsuranceApplication]):
    """Expose client endpoints for insurance applications."""

    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self) -> QuerySet[InsuranceApplication]:
        """Return applications available to the authenticated client."""
        return (
            InsuranceApplication.objects.select_related("product", "client", "reviewed_by")
            .filter(client_id=getattr(self.request.user, "id", None))
            .order_by("-created_at")
        )

    def perform_create(self, serializer: BaseSerializer[InsuranceApplication]) -> None:
        """Create an application for the current user."""
        serializer.save(client=self.request.user)

    def partial_update(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Restrict edits to draft applications."""
        instance = self.get_object()
        if instance.status != ApplicationStatus.DRAFT:
            return Response(
                {
                    "error": {
                        "code": "invalid_status",
                        "detail": "Only draft applications can be edited.",
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().partial_update(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def calculate(self, request: Request, pk: str | None = None) -> Response:
        """Calculate and persist a provisional price for an application."""
        application = self.get_object()
        total_price = calculate_application_price(application)
        serializer = ApplicationCalculateSerializer({"total_price": total_price})
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def submit(self, request: Request, pk: str | None = None) -> Response:
        """Submit a draft application for review."""
        serializer = self.get_serializer(submit_application(self.get_object()))
        return Response(serializer.data)


class AdminApplicationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet[InsuranceApplication],
):
    """Expose manager/admin review endpoints for insurance applications."""

    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated, IsManagerOrAdmin]

    def get_queryset(self) -> QuerySet[InsuranceApplication]:
        """Return all applications for backoffice review."""
        return InsuranceApplication.objects.select_related("product", "client", "reviewed_by")

    @action(detail=True, methods=["patch"])
    def approve(self, request: Request, pk: str | None = None) -> Response:
        """Approve an application."""
        serializer = self.get_serializer(approve_application(self.get_object(), request.user))
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def reject(self, request: Request, pk: str | None = None) -> Response:
        """Reject an application with a reason."""
        input_serializer = ApplicationRejectionSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        serializer = self.get_serializer(
            reject_application(
                application=self.get_object(),
                reviewer=request.user,
                reason=input_serializer.validated_data["reason"],
            )
        )
        return Response(serializer.data)
