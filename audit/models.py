"""
Audit trail models for the Warehouse Inventory Management System.

Provides immutable audit log records that track all significant actions
performed across the system, including entity changes, stock movements,
and administrative operations.
"""

from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """
    Immutable record of a significant action performed in the system.

    Each entry captures what action was taken, on which entity, by whom,
    from what IP address, and what data changed. Audit logs are append-only
    and should never be modified or deleted through the application.
    """

    # ── Action choices ───────────────────────────────────────────────
    CREATE = 'CREATE'
    UPDATE = 'UPDATE'
    DELETE = 'DELETE'
    STOCK_IN = 'STOCK_IN'
    STOCK_OUT = 'STOCK_OUT'
    ADJUSTMENT = 'ADJUSTMENT'

    ACTION_CHOICES = [
        (CREATE, 'Create'),
        (UPDATE, 'Update'),
        (DELETE, 'Delete'),
        (STOCK_IN, 'Stock In'),
        (STOCK_OUT, 'Stock Out'),
        (ADJUSTMENT, 'Adjustment'),
    ]

    # ── Fields ───────────────────────────────────────────────────────
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        help_text='The type of action that was performed.',
    )
    entity_type = models.CharField(
        max_length=50,
        help_text='The model/entity type (e.g. Product, Warehouse, InventoryTransaction).',
    )
    entity_id = models.PositiveIntegerField(
        help_text='The primary key of the affected entity.',
    )
    entity_name = models.CharField(
        max_length=255,
        help_text='A human-readable name or description of the affected entity.',
    )
    changes = models.JSONField(
        default=dict,
        blank=True,
        help_text='A JSON object storing old and new values for changed fields.',
    )
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs',
        help_text='The user who performed the action.',
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text='The IP address from which the action was performed.',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text='Timestamp when the audit log entry was created.',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'

    def __str__(self) -> str:
        return f"{self.action} - {self.entity_type} #{self.entity_id} by {self.performed_by}"
