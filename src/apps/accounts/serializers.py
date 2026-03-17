"""Serializers for accounts APIs."""

from __future__ import annotations

from typing import Any, cast

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import Token

from apps.accounts.models import ClientProfile, User, UserStatus


class UserSerializer(serializers.ModelSerializer[User]):
    """Public representation of a user."""

    class Meta:
        model = User
        fields = ("id", "full_name", "email", "phone", "role", "status", "created_at", "updated_at")
        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer[User]):
    """Register a new client account."""

    password = serializers.CharField(min_length=8, write_only=True)

    class Meta:
        model = User
        fields = ("id", "full_name", "email", "phone", "password")
        read_only_fields = ("id",)

    def create(self, validated_data: dict[str, Any]) -> User:
        """Create a client user and an empty profile.

        Args:
            validated_data: Serializer-validated registration payload.

        Returns:
            The created user instance.
        """
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        ClientProfile.objects.get_or_create(user=user)
        return user


class LoginSerializer(TokenObtainPairSerializer):
    """Issue a JWT pair for an email/password login."""

    @classmethod
    def get_token(cls, user: Any) -> Token:
        """Add domain fields to the token payload.

        Args:
            user: Authenticated user.

        Returns:
            A refresh token enriched with domain claims.
        """
        token = super().get_token(user)
        account = cast(User, user)
        token["role"] = account.role
        token["status"] = account.status
        return token

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Return the token pair and user payload.

        Args:
            attrs: Raw credentials payload.

        Returns:
            Serialized JWT login response.
        """
        validated = super().validate(attrs)
        data: dict[str, Any] = dict(validated)
        data["user"] = UserSerializer(cast(User, self.user)).data
        return data


class ProfileSerializer(serializers.Serializer[User]):
    """Aggregate user and client profile fields."""

    full_name = serializers.CharField(required=False, max_length=255)
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=32)
    passport_data = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=255,
    )
    address = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=255,
    )
    birth_date = serializers.DateField(required=False, allow_null=True)

    def to_representation(self, instance: User) -> dict[str, Any]:
        """Build a combined payload from user and profile.

        Args:
            instance: User instance being serialized.

        Returns:
            Aggregated profile payload.
        """
        profile = ClientProfile.objects.filter(user=instance).first()
        return {
            "full_name": instance.full_name,
            "email": instance.email,
            "phone": instance.phone,
            "passport_data": profile.passport_data if profile else "",
            "address": profile.address if profile else "",
            "birth_date": profile.birth_date if profile else None,
        }

    def validate_email(self, value: str) -> str:
        """Ensure the updated email remains unique.

        Args:
            value: Candidate email.

        Returns:
            The validated email value.

        Raises:
            ValidationError: If the email is already used by another user.
        """
        queryset = User.objects.filter(email__iexact=value)
        instance = self.instance
        if isinstance(instance, User):
            queryset = queryset.exclude(pk=instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value

    def update(self, instance: User, validated_data: dict[str, Any]) -> User:
        """Update user fields and the related client profile.

        Args:
            instance: User being updated.
            validated_data: Serializer-validated payload.

        Returns:
            Updated user instance.
        """
        profile, _ = ClientProfile.objects.get_or_create(user=instance)

        if "full_name" in validated_data:
            instance.full_name = str(validated_data["full_name"])
        if "email" in validated_data:
            instance.email = str(validated_data["email"])
        if "phone" in validated_data:
            instance.phone = str(validated_data["phone"])
        instance.save()

        if "passport_data" in validated_data:
            profile.passport_data = str(validated_data["passport_data"] or "")
        if "address" in validated_data:
            profile.address = str(validated_data["address"] or "")
        if "birth_date" in validated_data:
            profile.birth_date = validated_data["birth_date"]
        profile.save()

        return instance

    def create(self, validated_data: dict[str, Any]) -> User:
        """This serializer is update-only.

        Args:
            validated_data: Unused payload.

        Raises:
            NotImplementedError: Always raised because create is unsupported.
        """
        raise NotImplementedError("ProfileSerializer does not support create().")


class UserStatusSerializer(serializers.Serializer[User]):
    """Serializer for admin-driven user status changes."""

    status = serializers.ChoiceField(choices=UserStatus.choices)

    def update(self, instance: User, validated_data: dict[str, Any]) -> User:
        """Update the user status and framework active flag.

        Args:
            instance: User being updated.
            validated_data: Serializer-validated payload.

        Returns:
            Updated user instance.
        """
        status_value = str(validated_data["status"])
        instance.status = status_value
        instance.is_active = status_value == UserStatus.ACTIVE
        instance.save(update_fields=["status", "is_active", "updated_at"])
        return instance

    def create(self, validated_data: dict[str, Any]) -> User:
        """This serializer is update-only.

        Args:
            validated_data: Unused payload.

        Raises:
            NotImplementedError: Always raised because create is unsupported.
        """
        raise NotImplementedError("UserStatusSerializer does not support create().")
