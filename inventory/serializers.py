"""
Serializers for the inventory app.

InventoryItemSerializer provides a read-heavy representation that includes
denormalized product and warehouse details alongside the computed
is_low_stock flag. The quantity field is read-only because stock levels
are managed exclusively through the transactions app.
"""

from rest_framework import serializers

from inventory.models import InventoryItem


class InventoryItemSerializer(serializers.ModelSerializer):
    """
    Serializer for InventoryItem with denormalized product/warehouse fields.

    Includes read-only computed fields for product name, SKU, warehouse
    name/code, reorder level, and low-stock status so that consumers
    don't need to make additional API calls for display purposes.
    """

    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    warehouse_code = serializers.CharField(source='warehouse.code', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    reorder_level = serializers.IntegerField(source='product.reorder_level', read_only=True)

    class Meta:
        model = InventoryItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_sku',
            'warehouse',
            'warehouse_name',
            'warehouse_code',
            'quantity',
            'is_low_stock',
            'reorder_level',
            'last_checked',
            'updated_at',
        ]
        read_only_fields = ['id', 'quantity', 'updated_at']
