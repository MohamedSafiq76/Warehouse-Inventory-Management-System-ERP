"""
API views for the accounts app.

Provides endpoints for user registration, profile management,
user listing, and password changes.
"""

from rest_framework import generics, status
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsAdmin
from accounts.serializers import (
    ChangePasswordSerializer,
    UserRegistrationSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class RegisterView(generics.CreateAPIView):
    """
    Register a new user account.

    Only administrators can create new user accounts.
    Accepts email, username, password, first_name, last_name, and role.
    """

    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [IsAdmin]


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated user's profile.

    GET  — Returns the current user's profile (UserSerializer).
    PATCH/PUT — Updates allowed profile fields (UserUpdateSerializer).
    """

    permission_classes = [IsAuthenticated]

    def get_object(self) -> User:
        """Return the currently authenticated user."""
        return self.request.user

    def get_serializer_class(self):
        """Use the update serializer for write operations."""
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer


class UserListView(generics.ListAPIView):
    """
    List all user accounts.

    Only administrators can view the full user list.
    Supports searching by email, username, first_name, and last_name.
    Results can be ordered by email, username, role, date_joined, or is_active.
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["email", "username", "first_name", "last_name"]
    ordering_fields = [
        "email",
        "username",
        "role",
        "date_joined",
        "is_active",
    ]
    ordering = ["-date_joined"]


class ChangePasswordView(generics.UpdateAPIView):
    """
    Change the authenticated user's password.

    Requires the current (old) password for verification and a new
    password that meets Django's password validation rules.
    Uses PUT method.
    """

    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self) -> User:
        """Return the currently authenticated user."""
        return self.request.user

    def update(self, request, *args, **kwargs) -> Response:
        """Validate and set the new password."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = self.get_object()
        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response(
            {"detail": "Password updated successfully."},
            status=status.HTTP_200_OK,
        )
