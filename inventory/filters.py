"""
Django-filter FilterSet classes for the inventory app.

InventoryItemFilter supports filtering by warehouse, product, product
category, quantity range, and a computed is_low_stock flag that uses
an F expression to compare quantity against the product's reorder level.
"""

import django_filters
from django.db.models import F, QuerySet

from inventory.models import InventoryItem


class InventoryItemFilter(django_filters.FilterSet):
    """
    FilterSet for InventoryItem with support for low-stock detection.

    Filters:
        warehouse: exact match on warehouse ID.
        product: exact match on product ID.
        product_category: exact match on the product's category ID.
        is_low_stock: boolean — when True, returns items whose quantity
            is at or below their product's reorder level.
        min_quantity: items with quantity >= this value.
        max_quantity: items with quantity <= this value.
    """

    warehouse = django_filters.NumberFilter(field_name='warehouse')
    product = django_filters.NumberFilter(field_name='product')
    product_category = django_filters.NumberFilter(field_name='product__category')
    is_low_stock = django_filters.BooleanFilter(method='filter_low_stock')
    min_quantity = django_filters.NumberFilter(field_name='quantity', lookup_expr='gte')
    max_quantity = django_filters.NumberFilter(field_name='quantity', lookup_expr='lte')

    class Meta:
        model = InventoryItem
        fields = [
            'warehouse',
            'product',
            'product_category',
            'is_low_stock',
            'min_quantity',
            'max_quantity',
        ]

    def filter_low_stock(
        self, queryset: QuerySet, name: str, value: bool
    ) -> QuerySet:
        """
        Filter inventory items by low-stock status.

        When *value* is True, return items where the current quantity is
        at or below the associated product's reorder level.  When False,
        return items that are above the reorder level.
        """
        if value:
            return queryset.filter(quantity__lte=F('product__reorder_level'))
        return queryset.filter(quantity__gt=F('product__reorder_level'))
