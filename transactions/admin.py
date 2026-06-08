"""
Django admin configuration for the transactions app.

The InventoryTransaction admin is configured as fully read-only to reflect
the immutable ledger pattern. No records can be added, modified, or deleted
through the admin interface.
"""

from django.contrib import admin
from django.http import HttpRequest

from transactions.models import InventoryTransaction


@admin.register(InventoryTransaction)
class TransactionAdmin(admin.ModelAdmin):
    """
    Read-only admin interface for InventoryTransaction records.

    All fields are marked as readonly, and add/change/delete permissions
    are disabled to preserve the immutable transaction ledger.
    """

    list_display = (
        'reference_number',
        'transaction_type',
        'product',
        'warehouse',
        'quantity',
        'performed_by',
        'created_at',
    )
    list_filter = (
        'transaction_type',
        'warehouse',
        'created_at',
    )
    search_fields = (
        'reference_number',
        'product__name',
        'notes',
    )
    list_select_related = (
        'product',
        'warehouse',
        'performed_by',
    )
    readonly_fields = (
        'reference_number',
        'transaction_type',
        'product',
        'warehouse',
        'quantity',
        'notes',
        'performed_by',
        'created_at',
    )

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Prevent adding transactions via admin."""
        return False

    def has_change_permission(self, request: HttpRequest, obj=None) -> bool:
        """Prevent editing transactions via admin."""
        return False

    def has_delete_permission(self, request: HttpRequest, obj=None) -> bool:
        """Prevent deleting transactions via admin."""
        return False
