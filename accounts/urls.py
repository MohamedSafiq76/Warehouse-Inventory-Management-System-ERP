"""
URL configuration for the accounts app.

All paths are prefixed with ``/api/auth/`` by the project-level URL config.
"""

from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from accounts.views import (
    ChangePasswordView,
    RegisterView,
    UserListView,
    UserProfileView,
)

app_name = "accounts"

urlpatterns = [
    # Registration (Admin only)
    path("register/", RegisterView.as_view(), name="register"),
    # JWT Authentication
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    # Profile
    path("profile/", UserProfileView.as_view(), name="profile"),
    # User management
    path("users/", UserListView.as_view(), name="user-list"),
    # Password
    path(
        "change-password/",
        ChangePasswordView.as_view(),
        name="change-password",
    ),
]
