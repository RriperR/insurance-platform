"""DRF views for payment workflows."""

from __future__ import annotations

from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminRole
from apps.applications.models import InsuranceApplication
from apps.payments.models import Payment
from apps.payments.serializers import PaymentCreateSerializer, PaymentSerializer
from apps.payments.services import confirm_payment, create_payment_for_application


class PaymentViewSet(viewsets.ReadOnlyModelViewSet[Payment]):
    """Expose read and confirmation endpoints for payments."""

    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet[Payment]:
        """Return payments available to the current user."""
        queryset = Payment.objects.select_related("application", "application__client")
        if IsAdminRole().has_permission(self.request, self):
            return queryset
        return queryset.filter(application__client_id=getattr(self.request.user, "id", None))

    @action(detail=True, methods=["post"])
    def confirm(self, request: Request, pk: str | None = None) -> Response:
        """Confirm a pending payment."""
        payment = self.get_object()
        if payment.application.client_id != request.user.id and not IsAdminRole().has_permission(
            request, self
        ):
            return Response(
                {
                    "error": {
                        "code": "forbidden",
                        "detail": "You cannot confirm another user's payment.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = self.get_serializer(confirm_payment(payment))
        return Response(serializer.data)


class PaymentCreateView(APIView):
    """Create a payment for an approved insurance application."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """Create or return an existing payment for an approved application."""
        input_serializer = PaymentCreateSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        application = get_object_or_404(
            InsuranceApplication.objects.select_related("client"),
            pk=input_serializer.validated_data["application_id"],
        )
        if application.client_id != request.user.id:
            return Response(
                {
                    "error": {
                        "code": "forbidden",
                        "detail": "You cannot pay for another user's application.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        payment = create_payment_for_application(application)
        output_serializer = PaymentSerializer(payment)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
