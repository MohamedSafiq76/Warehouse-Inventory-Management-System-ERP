"""
Views for the warehouses app.

Provides a full ModelViewSet for Warehouse CRUD with role-based permissions,
filtering, searching, ordering, and audit-trail logging.
"""

from typing import Type

from rest_framework import serializers as drf_serializers, viewsets
from rest_framework.request import Request

from accounts.permissions import IsAdminOrReadOnly
from audit.utils import log_audit
from warehouses.models import Warehouse
from warehouses.serializers import (
    WarehouseCreateUpdateSerializer,
    WarehouseListSerializer,
)


class WarehouseViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for warehouses.

    **Permissions**:
    - *Read* (list / retrieve): any authenticated user.
    - *Write* (create / update / delete): ADMIN only.

    **Filtering**: ``is_active``, ``city``, ``state``
    **Search**: ``name``, ``code``, ``city``
    **Ordering**: ``name``, ``code``, ``created_at``
    """

    queryset = Warehouse.objects.select_related("manager").all()
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name", "code", "city"]
    filterset_fields = ["is_active", "city", "state"]
    ordering_fields = ["name", "code", "created_at"]

    def get_serializer_class(self) -> Type[drf_serializers.Serializer]:
        """Return the appropriate serializer based on the current action."""
        if self.action in ("create", "update", "partial_update"):
            return WarehouseCreateUpdateSerializer
        return WarehouseListSerializer

    # ------------------------------------------------------------------
    # Audit-logged lifecycle hooks
    # ------------------------------------------------------------------

    def perform_create(self, serializer: WarehouseCreateUpdateSerializer) -> None:
        """Save the new warehouse and record an audit log entry."""
        instance: Warehouse = serializer.save()
        log_audit(
            action="CREATE",
            entity_type="Warehouse",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": serializer.validated_data_snapshot()
                      if hasattr(serializer, "validated_data_snapshot")
                      else dict(serializer.validated_data)},
            user=self.request.user,
            request=self.request,
        )

    def perform_update(self, serializer: WarehouseCreateUpdateSerializer) -> None:
        """Save warehouse changes and record an audit log entry."""
        # Capture the old values for fields that are about to change.
        old_values = {
            field: getattr(serializer.instance, field)
            for field in serializer.validated_data
        }
        instance: Warehouse = serializer.save()

        changes: dict = {}
        for field, old_val in old_values.items():
            new_val = getattr(instance, field)
            if str(old_val) != str(new_val):
                changes[field] = {"old": str(old_val), "new": str(new_val)}

        log_audit(
            action="UPDATE",
            entity_type="Warehouse",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": changes},
            user=self.request.user,
            request=self.request,
        )

    def perform_destroy(self, instance: Warehouse) -> None:
        """Delete the warehouse and record an audit log entry."""
        entity_id = instance.id
        entity_name = str(instance)
        instance.delete()
        log_audit(
            action="DELETE",
            entity_type="Warehouse",
            entity_id=entity_id,
            entity_name=entity_name,
            changes={"fields": {}},
            user=self.request.user,
            request=self.request,
        )
