"""API views for auth, profile, and user administration."""

from __future__ import annotations

from typing import Any, cast

from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.models import User
from apps.accounts.permissions import IsAdminRole
from apps.accounts.serializers import (
    LoginSerializer,
    ProfileSerializer,
    RegisterSerializer,
    UserSerializer,
    UserStatusSerializer,
)


class RegisterView(generics.CreateAPIView[User]):
    """Register a new client."""

    queryset = User.objects.all().order_by("id")
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes: list[type[Any]] = []


class LoginView(TokenObtainPairView):
    """Return a JWT pair for the supplied credentials."""

    serializer_class = LoginSerializer  # type: ignore[assignment]
    permission_classes = [AllowAny]  # type: ignore[assignment]
    authentication_classes: list[type[Any]] = []  # type: ignore[assignment]


class MeView(APIView):
    """Return the authenticated user."""

    def get(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Handle GET /api/auth/me/.

        Args:
            request: Current API request.
            *args: Unused positional arguments.
            **kwargs: Unused keyword arguments.

        Returns:
            Current user payload.
        """
        serializer = UserSerializer(cast(User, request.user))
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProfileView(APIView):
    """Read and partially update the current profile."""

    def get(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Handle GET /api/profile/.

        Args:
            request: Current API request.
            *args: Unused positional arguments.
            **kwargs: Unused keyword arguments.

        Returns:
            Current profile payload.
        """
        serializer = ProfileSerializer(cast(User, request.user))
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Handle PATCH /api/profile/.

        Args:
            request: Current API request.
            *args: Unused positional arguments.
            **kwargs: Unused keyword arguments.

        Returns:
            Updated profile payload.
        """
        serializer = ProfileSerializer(
            instance=cast(User, request.user),
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(ProfileSerializer(user).data, status=status.HTTP_200_OK)


class UserListView(generics.ListAPIView[User]):
    """List users for admins."""

    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class UserDetailView(generics.RetrieveAPIView[User]):
    """Retrieve one user for admins."""

    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class UserStatusView(generics.GenericAPIView[User]):
    """Update a user's status as an admin."""

    queryset = User.objects.all().order_by("id")
    serializer_class = UserStatusSerializer
    permission_classes = [IsAdminRole]

    def patch(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Handle PATCH /api/users/{id}/status/.

        Args:
            request: Current API request.
            *args: Unused positional arguments.
            **kwargs: Unused keyword arguments.

        Returns:
            Updated user payload.
        """
        user = self.get_object()
        serializer = self.get_serializer(instance=user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)
