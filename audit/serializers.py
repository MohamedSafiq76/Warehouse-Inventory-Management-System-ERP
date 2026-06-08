"""
Serializers for the Audit app.

All audit log data is strictly read-only — entries are created exclusively
through the ``audit.utils.log_audit`` helper, never via the API.
"""

from rest_framework import serializers

from audit.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for :model:`audit.AuditLog`.

    Exposes every field on the model plus a convenience
    ``performed_by_email`` field so consumers can display the actor
    without an extra lookup.
    """

    performed_by_email = serializers.EmailField(
        source='performed_by.email',
        read_only=True,
        default=None,
    )

    class Meta:
        model = AuditLog
        fields = [
            'id',
            'action',
            'entity_type',
            'entity_id',
            'entity_name',
            'changes',
            'performed_by',
            'performed_by_email',
            'ip_address',
            'created_at',
        ]
        read_only_fields = fields
