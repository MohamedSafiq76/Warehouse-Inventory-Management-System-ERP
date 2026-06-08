"""
Role-based permission classes for the Warehouse IMS.

Provides granular access control based on the user's role:
    - IsAdmin:   Only ADMIN users.
    - IsManager: ADMIN and MANAGER users.
    - IsStaff:   Any authenticated user (ADMIN, MANAGER, or STAFF).

Also includes *OrReadOnly variants that allow safe HTTP methods
(GET, HEAD, OPTIONS) for any authenticated user while restricting
write operations to the specified role tier.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.request import Request
from rest_framework.views import APIView


class IsAdmin(BasePermission):
    """Allow access only to users with the ADMIN role."""

    message = "Only administrators can perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "ADMIN"
        )


class IsManager(BasePermission):
    """Allow access to users with the ADMIN or MANAGER role."""

    message = "Only managers and administrators can perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("ADMIN", "MANAGER")
        )


class IsStaff(BasePermission):
    """Allow access to any authenticated user (ADMIN, MANAGER, or STAFF)."""

    message = "Authentication is required to perform this action."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)


class IsAdminOrReadOnly(BasePermission):
    """
    Allow full access to ADMIN users.

    Authenticated users with other roles may only use safe HTTP methods
    (GET, HEAD, OPTIONS).
    """

    message = "Only administrators can modify this resource."

    def has_permission(self, request: Request, view: APIView) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role == "ADMIN"


class IsManagerOrReadOnly(BasePermission):
    """
    Allow full access to ADMIN and MANAGER users.

    Authenticated STAFF users may only use safe HTTP methods
    (GET, HEAD, OPTIONS).
    """

    message = "Only managers and administrators can modify this resource."

    def has_permission(self, request: Request, view: APIView) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in ("ADMIN", "MANAGER")
