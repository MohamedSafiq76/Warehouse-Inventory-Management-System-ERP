"""
Filters for the transactions app.

Provides a TransactionFilter for fine-grained querying of inventory
transactions by type, warehouse, product, performer, date range,
and reference number.
"""

import django_filters

from transactions.models import InventoryTransaction


class TransactionFilter(django_filters.FilterSet):
    """
    FilterSet for InventoryTransaction queries.

    Supports filtering by:
    - transaction_type: exact match (e.g., STOCK_IN, STOCK_OUT, ADJUSTMENT)
    - warehouse: filter by warehouse ID
    - product: filter by product ID
    - performed_by: filter by user ID
    - date_from / date_to: filter by created_at date range
    - reference_number: case-insensitive partial match
    """

    transaction_type = django_filters.CharFilter(
        field_name='transaction_type',
        lookup_expr='exact',
    )
    warehouse = django_filters.NumberFilter(
        field_name='warehouse',
        lookup_expr='exact',
    )
    product = django_filters.NumberFilter(
        field_name='product',
        lookup_expr='exact',
    )
    performed_by = django_filters.NumberFilter(
        field_name='performed_by',
        lookup_expr='exact',
    )
    date_from = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='gte',
    )
    date_to = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='lte',
    )
    reference_number = django_filters.CharFilter(
        field_name='reference_number',
        lookup_expr='icontains',
    )

    class Meta:
        model = InventoryTransaction
        fields = [
            'transaction_type',
            'warehouse',
            'product',
            'performed_by',
            'date_from',
            'date_to',
            'reference_number',
        ]
