"""Views for the products app.

Provides ViewSets for Category and Product models with filtering,
searching, ordering, and audit logging capabilities.
"""

from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend

from accounts.permissions import IsManagerOrReadOnly
from audit.utils import log_audit
from products.models import Category, Product
from products.serializers import (
    CategorySerializer,
    ProductCreateUpdateSerializer,
    ProductListSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing product categories.

    Provides full CRUD operations on categories.
    Read access is available to all authenticated users (ADMIN, MANAGER, STAFF).
    Write access (create, update, delete) is restricted to ADMIN and MANAGER roles.

    Supports:
        - Search by name
        - Filter by is_active status
    """

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsManagerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["name"]
    filterset_fields = ["is_active"]

    def perform_create(self, serializer: CategorySerializer) -> None:
        """Create a new category and log the action to the audit trail.

        Args:
            serializer: The validated category serializer.
        """
        instance = serializer.save()
        log_audit(
            action="CREATE",
            entity_type="Category",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": serializer.validated_data},
            user=self.request.user,
            request=self.request,
        )

    def perform_update(self, serializer: CategorySerializer) -> None:
        """Update an existing category and log the action to the audit trail.

        Args:
            serializer: The validated category serializer.
        """
        instance = serializer.save()
        log_audit(
            action="UPDATE",
            entity_type="Category",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": serializer.validated_data},
            user=self.request.user,
            request=self.request,
        )


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet for managing products.

    Provides full CRUD operations on products.
    Read access is available to all authenticated users (ADMIN, MANAGER, STAFF).
    Write access (create, update, delete) is restricted to ADMIN and MANAGER roles.

    Uses separate serializers for read and write operations:
        - ProductListSerializer for list and retrieve (includes nested category name)
        - ProductCreateUpdateSerializer for create, update, and partial_update

    Supports:
        - Search by name and SKU
        - Filter by category, is_active, and unit_of_measure
        - Ordering by name, SKU, unit_price, and created_at
    """

    queryset = Product.objects.select_related("category").all()
    permission_classes = [IsManagerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["name", "sku"]
    filterset_fields = ["category", "is_active", "unit_of_measure"]
    ordering_fields = ["name", "sku", "unit_price", "created_at"]

    def get_serializer_class(self):
        """Return the appropriate serializer class based on the action.

        Returns:
            ProductListSerializer for list and retrieve actions,
            ProductCreateUpdateSerializer for all other actions.
        """
        if self.action in ("list", "retrieve"):
            return ProductListSerializer
        return ProductCreateUpdateSerializer

    def perform_create(self, serializer: ProductCreateUpdateSerializer) -> None:
        """Create a new product and log the action to the audit trail.

        Args:
            serializer: The validated product serializer.
        """
        instance = serializer.save()
        log_audit(
            action="CREATE",
            entity_type="Product",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": serializer.validated_data},
            user=self.request.user,
            request=self.request,
        )

    def perform_update(self, serializer: ProductCreateUpdateSerializer) -> None:
        """Update an existing product and log the action to the audit trail.

        Args:
            serializer: The validated product serializer.
        """
        instance = serializer.save()
        log_audit(
            action="UPDATE",
            entity_type="Product",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={"fields": serializer.validated_data},
            user=self.request.user,
            request=self.request,
        )

    def perform_destroy(self, instance: Product) -> None:
        """Delete a product and log the action to the audit trail.

        Args:
            instance: The product instance to delete.
        """
        log_audit(
            action="DELETE",
            entity_type="Product",
            entity_id=instance.id,
            entity_name=str(instance),
            changes={},
            user=self.request.user,
            request=self.request,
        )
        instance.delete()
