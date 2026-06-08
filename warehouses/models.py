"""
Models for the warehouses app.

Defines the Warehouse model representing physical storage locations
in the inventory management system.
"""

from django.conf import settings
from django.db import models


class Warehouse(models.Model):
    """
    Represents a physical warehouse / storage location.

    Each warehouse has a unique code (e.g. 'WH-001'), an optional manager
    (restricted to users with ADMIN or MANAGER roles), and address details.
    """

    name = models.CharField(
        max_length=200,
        verbose_name="Warehouse Name",
        help_text="Full name of the warehouse.",
    )
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Warehouse Code",
        help_text="Unique short code, e.g. 'WH-001'.",
    )
    address = models.TextField(
        blank=True,
        verbose_name="Address",
        help_text="Street address of the warehouse.",
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="City",
    )
    state = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="State",
    )
    country = models.CharField(
        max_length=100,
        default="India",
        verbose_name="Country",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active",
        help_text="Designates whether this warehouse is currently operational.",
    )
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_warehouses",
        limit_choices_to={"role__in": ["ADMIN", "MANAGER"]},
        verbose_name="Manager",
        help_text="User responsible for this warehouse (must be ADMIN or MANAGER).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        ordering = ["code"]
        verbose_name = "Warehouse"
        verbose_name_plural = "Warehouses"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"
