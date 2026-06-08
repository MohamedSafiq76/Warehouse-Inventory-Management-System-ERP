"""
Serializers for the transactions app.

Provides a read-only TransactionSerializer for list/retrieve operations,
and a TransactionCreateSerializer for creating new transactions with
atomic inventory updates and audit logging.
"""

from django.db import transaction

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from audit.utils import log_audit
from inventory.models import InventoryItem
from transactions.models import InventoryTransaction


class TransactionSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for InventoryTransaction instances.

    Includes denormalized fields for product, warehouse, and user details
    so API consumers don't need to make additional requests.
    """

    product_name = serializers.CharField(
        source='product.name',
        read_only=True,
    )
    product_sku = serializers.CharField(
        source='product.sku',
        read_only=True,
    )
    warehouse_name = serializers.CharField(
        source='warehouse.name',
        read_only=True,
    )
    warehouse_code = serializers.CharField(
        source='warehouse.code',
        read_only=True,
    )
    performed_by_name = serializers.CharField(
        source='performed_by.get_full_name',
        read_only=True,
    )

    class Meta:
        model = InventoryTransaction
        fields = [
            'id',
            'transaction_type',
            'product',
            'product_name',
            'product_sku',
            'warehouse',
            'warehouse_name',
            'warehouse_code',
            'quantity',
            'reference_number',
            'notes',
            'performed_by',
            'performed_by_name',
            'created_at',
        ]
        read_only_fields = fields


class TransactionCreateSerializer(serializers.ModelSerializer):
    """
    Write serializer for creating new InventoryTransaction records.

    Handles validation of the incoming data, atomic inventory updates
    (with row-level locking for concurrency safety), and audit logging.

    Validation rules:
    - quantity must be greater than 0 for all transaction types
    - product must be active
    - warehouse must be active
    - STOCK_OUT requires sufficient inventory
    """

    class Meta:
        model = InventoryTransaction
        fields = [
            'transaction_type',
            'product',
            'warehouse',
            'quantity',
            'notes',
        ]

    def validate_quantity(self, value: int) -> int:
        """Ensure quantity is a positive integer for all transaction types."""
        if value <= 0:
            raise ValidationError('Quantity must be greater than 0.')
        return value

    def validate(self, attrs: dict) -> dict:
        """
        Cross-field validation to ensure the product and warehouse are active.
        """
        product = attrs.get('product')
        warehouse = attrs.get('warehouse')

        if product and not product.is_active:
            raise ValidationError({
                'product': 'Cannot create a transaction for an inactive product.',
            })

        if warehouse and not warehouse.is_active:
            raise ValidationError({
                'warehouse': 'Cannot create a transaction for an inactive warehouse.',
            })

        return attrs

    def create(self, validated_data: dict) -> InventoryTransaction:
        """
        Create a new transaction with atomic inventory update and audit log.

        Uses select_for_update() on the InventoryItem row to prevent race
        conditions when multiple concurrent requests modify the same
        product/warehouse combination.

        For STOCK_IN: increments the inventory quantity.
        For STOCK_OUT: decrements the inventory quantity (fails if insufficient).
        For ADJUSTMENT: sets the inventory to the absolute quantity value.
        """
        transaction_type = validated_data['transaction_type']
        product = validated_data['product']
        warehouse = validated_data['warehouse']
        quantity = validated_data['quantity']
        notes = validated_data.get('notes', '')
        user = self.context['request'].user

        with transaction.atomic():
            # Get or create the InventoryItem with a row-level lock
            inventory_item, created = InventoryItem.objects.select_for_update().get_or_create(
                product=product,
                warehouse=warehouse,
                defaults={'quantity': 0},
            )

            if transaction_type == InventoryTransaction.TransactionType.STOCK_IN:
                inventory_item.quantity += quantity
            elif transaction_type == InventoryTransaction.TransactionType.STOCK_OUT:
                if inventory_item.quantity < quantity:
                    raise ValidationError({
                        'quantity': (
                            f'Insufficient stock. Available: {inventory_item.quantity}'
                        ),
                    })
                inventory_item.quantity -= quantity
            elif transaction_type == InventoryTransaction.TransactionType.ADJUSTMENT:
                inventory_item.quantity = quantity

            inventory_item.save()

            # Create the immutable transaction record
            txn = InventoryTransaction.objects.create(
                transaction_type=transaction_type,
                product=product,
                warehouse=warehouse,
                quantity=quantity,
                notes=notes,
                performed_by=user,
            )

            # Write an audit log entry for traceability
            log_audit(
                action=transaction_type,
                entity_type='InventoryTransaction',
                entity_id=txn.id,
                entity_name=str(txn),
                changes={
                    'product': product.name,
                    'warehouse': warehouse.code,
                    'quantity': quantity,
                    'type': transaction_type,
                },
                user=user,
                request=self.context.get('request'),
            )

            return txn
