"""
Serializers for the warehouses app.

Provides separate read (list/retrieve) and write (create/update) serializers
to keep API responses rich while accepting minimal input on writes.
"""

from rest_framework import serializers

from accounts.models import User
from warehouses.models import Warehouse


class WarehouseListSerializer(serializers.ModelSerializer):
    """
    Read-only serializer used for list / retrieve responses.

    Includes a human-readable ``manager_name`` derived from the related
    User's ``get_full_name()`` method.
    """

    manager_name = serializers.CharField(
        source="manager.get_full_name",
        read_only=True,
        default="Unassigned",
    )

    class Meta:
        model = Warehouse
        fields = [
            "id",
            "name",
            "code",
            "address",
            "city",
            "state",
            "country",
            "is_active",
            "manager",
            "manager_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class WarehouseCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Write serializer used for create / update operations.

    Accepts ``manager`` as a primary-key (user ID) and validates that the
    warehouse code is unique (case-insensitive) across existing warehouses.
    """

    manager = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role__in=["ADMIN", "MANAGER"]),
        allow_null=True,
        required=False,
        help_text="ID of the user to assign as warehouse manager.",
    )

    class Meta:
        model = Warehouse
        fields = [
            "id",
            "name",
            "code",
            "address",
            "city",
            "state",
            "country",
            "is_active",
            "manager",
        ]

    def validate_code(self, value: str) -> str:
        """Ensure the warehouse code is unique (case-insensitive)."""
        qs = Warehouse.objects.filter(code__iexact=value)

        # When updating, exclude the current instance from the check.
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise serializers.ValidationError(
                "A warehouse with this code already exists."
            )
        return value
