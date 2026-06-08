"""
Views for the dashboard app.

Provides aggregated metrics and summaries for the Warehouse IMS,
including inventory value, low stock alerts, warehouse summaries,
and recent transaction activity.
"""

from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum, Count, F, Q
from django.utils import timezone

from products.models import Product, Category
from warehouses.models import Warehouse
from inventory.models import InventoryItem
from transactions.models import InventoryTransaction
from accounts.permissions import IsManager


class DashboardView(APIView):
    """
    Dashboard endpoint providing aggregated warehouse metrics.

    Returns a comprehensive overview including total counts, inventory value,
    low stock alerts, warehouse summaries, and recent transactions.

    Accessible only to users with ADMIN or MANAGER roles.
    """

    permission_classes = [IsManager]

    def get(self, request) -> Response:
        """
        Return aggregated dashboard metrics.

        Response includes:
        - total_products: Count of active products.
        - total_categories: Count of active categories.
        - total_warehouses: Count of active warehouses.
        - total_inventory_value: Sum of (quantity * unit_price) across all items.
        - low_stock_items_count: Number of items at or below reorder level.
        - low_stock_items: Details of up to 10 low-stock items.
        - warehouse_summary: Per-warehouse item counts and total quantities.
        - recent_transactions: Last 10 inventory transactions.
        - transaction_summary: Transaction counts grouped by type.
        """
        # Total counts
        total_products = Product.objects.filter(is_active=True).count()
        total_categories = Category.objects.filter(is_active=True).count()
        total_warehouses = Warehouse.objects.filter(is_active=True).count()

        # Total inventory value
        total_inventory_value = InventoryItem.objects.aggregate(
            total=Sum(F('quantity') * F('product__unit_price'))
        )['total'] or 0

        # Low stock items (quantity <= reorder_level)
        low_stock_qs = InventoryItem.objects.select_related(
            'product', 'warehouse'
        ).filter(
            quantity__lte=F('product__reorder_level'),
            product__is_active=True,
        )
        low_stock_count = low_stock_qs.count()
        low_stock_items = [
            {
                'id': item.id,
                'product': item.product.name,
                'product_sku': item.product.sku,
                'warehouse': item.warehouse.code,
                'quantity': item.quantity,
                'reorder_level': item.product.reorder_level,
            }
            for item in low_stock_qs[:10]  # limit to top 10
        ]

        # Warehouse-wise summary
        warehouse_summary = (
            InventoryItem.objects
            .values('warehouse__code', 'warehouse__name')
            .annotate(
                total_items=Count('id'),
                total_quantity=Sum('quantity'),
            )
            .order_by('warehouse__code')
        )

        # Recent transactions (last 10)
        recent_txns = InventoryTransaction.objects.select_related(
            'product', 'warehouse', 'performed_by'
        ).order_by('-created_at')[:10]
        recent_transactions = [
            {
                'id': txn.id,
                'reference_number': txn.reference_number,
                'transaction_type': txn.transaction_type,
                'product': txn.product.name,
                'product_sku': txn.product.sku,
                'warehouse': txn.warehouse.code,
                'quantity': txn.quantity,
                'performed_by': txn.performed_by.email,
                'created_at': txn.created_at.isoformat(),
            }
            for txn in recent_txns
        ]

        # Transaction summary (counts by type)
        transaction_summary = (
            InventoryTransaction.objects
            .values('transaction_type')
            .annotate(count=Count('id'))
            .order_by('transaction_type')
        )

        data = {
            'total_products': total_products,
            'total_categories': total_categories,
            'total_warehouses': total_warehouses,
            'total_inventory_value': float(total_inventory_value),
            'low_stock_items_count': low_stock_count,
            'low_stock_items': low_stock_items,
            'warehouse_summary': list(warehouse_summary),
            'recent_transactions': recent_transactions,
            'transaction_summary': list(transaction_summary),
        }

        return Response(data)
