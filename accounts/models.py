"""
Custom User model for the Warehouse Inventory Management System.

Extends Django's AbstractUser to add email-based authentication
and role-based access control with three tiers: ADMIN, MANAGER, STAFF.
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Custom manager for User model with email as the unique identifier."""

    def create_user(
        self,
        email: str,
        username: str,
        password: str | None = None,
        **extra_fields,
    ) -> "User":
        """
        Create and return a regular user with the given email and password.

        Args:
            email: The user's email address (required, used as login).
            username: The user's username.
            password: The user's password.
            **extra_fields: Additional fields to set on the user.

        Returns:
            The newly created User instance.

        Raises:
            ValueError: If email is not provided.
        """
        if not email:
            raise ValueError("The Email field must be set.")
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        username: str,
        password: str | None = None,
        **extra_fields,
    ) -> "User":
        """
        Create and return a superuser with the given email and password.

        Superusers are automatically assigned the ADMIN role and have
        is_staff and is_superuser set to True.

        Args:
            email: The superuser's email address.
            username: The superuser's username.
            password: The superuser's password.
            **extra_fields: Additional fields to set on the user.

        Returns:
            The newly created superuser User instance.

        Raises:
            ValueError: If is_staff or is_superuser is not True.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, username, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model for the Warehouse IMS.

    Uses email as the primary authentication field instead of username.
    Each user is assigned a role that determines their access level
    throughout the system.

    Roles:
        ADMIN   – Full system access, can manage users and all resources.
        MANAGER – Can manage products, warehouses, and inventory.
        STAFF   – Basic access for day-to-day operations.
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        STAFF = "STAFF", "Staff"

    email = models.EmailField(
        "email address",
        unique=True,
        error_messages={
            "unique": "A user with that email already exists.",
        },
    )
    role = models.CharField(
        "role",
        max_length=10,
        choices=Role.choices,
        default=Role.STAFF,
        help_text="Determines the user's access level in the system.",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        ordering = ["-date_joined"]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return f"{self.email} ({self.get_role_display()})"
