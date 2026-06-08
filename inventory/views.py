"""
Views for the inventory app.

Provides a read-only API for querying inventory items. Stock levels are
never modified directly through this ViewSet — all mutations happen via
the transactions app. A dedicated ``low-stock`` endpoint surfaces items
that need replenishment.
"""

from django.db.models import F, QuerySet
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from accounts.permissions import IsManager, IsStaff
from inventory.filters import InventoryItemFilter
from inventory.models import InventoryItem
from inventory.serializers import InventoryItemSerializer


class InventoryItemViewSet(ReadOnlyModelViewSet):
    """
    Read-only ViewSet for inventory items.

    Supports filtering by warehouse, product, category, quantity range,
    and low-stock status.  Full-text search is available on product name,
    SKU, warehouse name, and warehouse code.

    **Custom actions:**

    - ``GET /inventory/low-stock/`` — returns all items whose quantity is
      at or below their product's reorder level. Restricted to managers
      and admins.
    """

    queryset: QuerySet[InventoryItem] = (
        InventoryItem.objects
        .select_related('product', 'product__category', 'warehouse')
        .all()
    )
    serializer_class = InventoryItemSerializer
    permission_classes = [IsStaff]
    filterset_class = InventoryItemFilter
    search_fields = [
        'product__name',
        'product__sku',
        'warehouse__name',
        'warehouse__code',
    ]
    ordering_fields = [
        'quantity',
        'product__name',
        'warehouse__code',
        'updated_at',
    ]

    @action(
        detail=False,
        methods=['get'],
        url_path='low-stock',
        permission_classes=[IsManager],
    )
    def low_stock(self, request: Request) -> Response:
        """
        Return inventory items that are at or below their reorder level.

        Uses an F expression to compare each item's quantity against
        its product's reorder_level at the database level.
        """
        queryset = self.get_queryset().filter(
            quantity__lte=F('product__reorder_level'),
        )
        queryset = self.filter_queryset(queryset)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
