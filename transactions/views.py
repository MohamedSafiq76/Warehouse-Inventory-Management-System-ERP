"""
Views for the transactions app.

Provides a TransactionViewSet that supports list, retrieve, and create
operations. Update and delete are intentionally excluded to enforce the
immutable ledger pattern — once a transaction is recorded, it cannot be
modified or removed.
"""

from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.mixins import CreateModelMixin, ListModelMixin, RetrieveModelMixin
from rest_framework.viewsets import GenericViewSet

from django_filters.rest_framework import DjangoFilterBackend

from accounts.permissions import IsStaff
from transactions.filters import TransactionFilter
from transactions.models import InventoryTransaction
from transactions.serializers import TransactionCreateSerializer, TransactionSerializer


class TransactionViewSet(
    CreateModelMixin,
    RetrieveModelMixin,
    ListModelMixin,
    GenericViewSet,
):
    """
    ViewSet for inventory transactions.

    Supports listing, retrieving, and creating transactions. Updating and
    deleting are not permitted — transactions form an immutable audit trail.

    **Permissions**: Any authenticated user (ADMIN, MANAGER, or STAFF).

    **Filtering**: By transaction_type, warehouse, product, performed_by,
    date range (date_from / date_to), and reference_number.

    **Search**: reference_number, product name, product SKU, notes.

    **Ordering**: created_at, transaction_type, quantity.
    """

    queryset = InventoryTransaction.objects.select_related(
        'product',
        'warehouse',
        'performed_by',
    ).all()
    permission_classes = [IsStaff]
    filterset_class = TransactionFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = [
        'reference_number',
        'product__name',
        'product__sku',
        'notes',
    ]
    ordering_fields = [
        'created_at',
        'transaction_type',
        'quantity',
    ]

    def get_serializer_class(self):
        """
        Return the appropriate serializer class based on the current action.

        Uses TransactionCreateSerializer for the 'create' action and
        TransactionSerializer for 'list' and 'retrieve'.
        """
        if self.action == 'create':
            return TransactionCreateSerializer
        return TransactionSerializer
