"""
Inventory models for tracking product quantities across warehouses.

The InventoryItem model maintains the current stock level for each
product-warehouse combination. Quantities are not modified directly —
they are updated exclusively through inventory transactions.
"""

from django.db import models


class InventoryItem(models.Model):
    """
    Tracks the current quantity of a specific product in a specific warehouse.

    Each product-warehouse pair is unique. The quantity field is managed
    through the transactions app and should not be edited directly.
    The is_low_stock property compares current quantity against the
    product's reorder_level to flag items needing replenishment.
    """

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='inventory_items',
        verbose_name='product',
        help_text='The product being tracked.',
    )
    warehouse = models.ForeignKey(
        'warehouses.Warehouse',
        on_delete=models.CASCADE,
        related_name='inventory_items',
        verbose_name='warehouse',
        help_text='The warehouse where this product is stored.',
    )
    quantity = models.PositiveIntegerField(
        default=0,
        verbose_name='quantity',
        help_text='Current stock quantity. Updated via transactions only.',
    )
    last_checked = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='last checked',
        help_text='Date/time of the last physical inventory count.',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='updated at',
    )

    class Meta:
        unique_together = [('product', 'warehouse')]
        ordering = ['product__name', 'warehouse__code']
        verbose_name = 'Inventory Item'
        verbose_name_plural = 'Inventory Items'

    def __str__(self) -> str:
        return f"{self.product.name} @ {self.warehouse.code}: {self.quantity}"

    @property
    def is_low_stock(self) -> bool:
        """Return True if the current quantity is at or below the product's reorder level."""
        return self.quantity <= self.product.reorder_level
