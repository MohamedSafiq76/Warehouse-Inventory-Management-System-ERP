"""
Django admin configuration for the inventory app.

Registers the InventoryItem model with a customised ModelAdmin that
includes a computed low-stock indicator column, filtering by warehouse
and product category, and search across product and warehouse fields.
"""

from django.contrib import admin

from inventory.models import InventoryItem


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    """Admin interface for InventoryItem with low-stock visual indicator."""

    list_display = (
        'product',
        'warehouse',
        'quantity',
        'is_low_stock_display',
        'last_checked',
        'updated_at',
    )
    list_filter = (
        'warehouse',
        'product__category',
    )
    search_fields = (
        'product__name',
        'product__sku',
        'warehouse__name',
        'warehouse__code',
    )
    list_select_related = (
        'product',
        'warehouse',
    )

    @admin.display(boolean=True, description='Low Stock', ordering='quantity')
    def is_low_stock_display(self, obj: InventoryItem) -> bool:
        """Return True when the item's quantity is at or below reorder level."""
        return obj.is_low_stock
