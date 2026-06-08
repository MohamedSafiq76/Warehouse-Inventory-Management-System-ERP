"""
Serializers for the accounts app.

Handles user registration, profile display, profile updates,
and password changes with appropriate validation logic.
"""

from django.contrib.auth import password_validation
from rest_framework import serializers

from accounts.models import User


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new user accounts.

    Only ADMIN users should have access to the registration endpoint.
    The password is write-only and must be at least 8 characters.
    """

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
        help_text="Must be at least 8 characters.",
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "password",
            "first_name",
            "last_name",
            "role",
        ]
        extra_kwargs = {
            "email": {"required": True},
            "username": {"required": True},
        }

    def validate_email(self, value: str) -> str:
        """Ensure the email address is unique (case-insensitive)."""
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value.lower()

    def validate_password(self, value: str) -> str:
        """Run Django's built-in password validators."""
        password_validation.validate_password(value)
        return value

    def create(self, validated_data: dict) -> User:
        """Create a new user with a properly hashed password."""
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for displaying user information.

    Used in profile views and user listings.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "date_joined",
        ]
        read_only_fields = fields


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating user profile information.

    Allows updating first_name, last_name, and username.
    Validates that the new username is unique (excluding the current user).
    """

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
        ]

    def validate_username(self, value: str) -> str:
        """Ensure the username is unique, excluding the current user."""
        user = self.context["request"].user
        if (
            User.objects.filter(username__iexact=value)
            .exclude(pk=user.pk)
            .exists()
        ):
            raise serializers.ValidationError(
                "A user with this username already exists."
            )
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing the authenticated user's password.

    Validates the old password against the current hash and runs
    Django's password validators on the new password.
    """

    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
    )

    def validate_old_password(self, value: str) -> str:
        """Verify that the old password matches the current password."""
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError(
                "The current password is incorrect."
            )
        return value

    def validate_new_password(self, value: str) -> str:
        """Run Django's built-in password validators on the new password."""
        password_validation.validate_password(
            value, self.context["request"].user
        )
        return value
