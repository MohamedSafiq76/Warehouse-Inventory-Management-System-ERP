"""
Transaction models for the Warehouse Inventory Management System.

This module defines the InventoryTransaction model which records all stock
movements (stock-in, stock-out, adjustments) as an immutable ledger.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class InventoryTransaction(models.Model):
    """
    Records individual inventory transactions as an immutable audit trail.

    Each transaction represents a stock movement — inbound, outbound, or an
    inventory adjustment. Once created, transactions cannot be modified or
    deleted, ensuring a complete and tamper-proof history of all stock changes.

    The reference_number is auto-generated in the format TXN-YYYYMMDD-NNNNN,
    where NNNNN is a zero-padded sequential counter that resets daily.
    """

    class TransactionType(models.TextChoices):
        """Enumeration of supported transaction types."""
        STOCK_IN = 'STOCK_IN', 'Stock In'
        STOCK_OUT = 'STOCK_OUT', 'Stock Out'
        ADJUSTMENT = 'ADJUSTMENT', 'Adjustment'

    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        verbose_name='transaction type',
        help_text='The type of inventory movement.',
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='product',
        help_text='The product involved in this transaction.',
    )
    warehouse = models.ForeignKey(
        'warehouses.Warehouse',
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='warehouse',
        help_text='The warehouse where this transaction occurred.',
    )
    quantity = models.IntegerField(
        verbose_name='quantity',
        help_text='The quantity of items involved in this transaction.',
    )
    reference_number = models.CharField(
        max_length=50,
        unique=True,
        editable=False,
        verbose_name='reference number',
        help_text='Auto-generated unique reference number (TXN-YYYYMMDD-NNNNN).',
    )
    notes = models.TextField(
        blank=True,
        verbose_name='notes',
        help_text='Optional notes or comments about this transaction.',
    )
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='performed by',
        help_text='The user who performed this transaction.',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name='created at',
        help_text='Timestamp when this transaction was recorded.',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Inventory Transaction'
        verbose_name_plural = 'Inventory Transactions'

    def __str__(self) -> str:
        return f"{self.reference_number} - {self.get_transaction_type_display()}"

    def save(self, *args, **kwargs) -> None:
        """
        Override save to auto-generate reference_number if not already set.

        The format is TXN-YYYYMMDD-NNNNN where NNNNN is a sequential counter
        for the current day, starting at 00001 and incrementing with each new
        transaction created on that date.
        """
        if not self.reference_number:
            today = timezone.now()
            date_str = today.strftime('%Y%m%d')
            prefix = f"TXN-{date_str}-"

            # Count existing transactions for today to determine the next number
            today_count = InventoryTransaction.objects.filter(
                reference_number__startswith=prefix,
            ).count()

            next_number = today_count + 1
            self.reference_number = f"{prefix}{next_number:05d}"

        super().save(*args, **kwargs)
