"""
Views for the Audit app.

Provides a read-only API for browsing audit log entries.  Only users with
the Manager role (or higher) may access these records.
"""

from rest_framework.viewsets import ReadOnlyModelViewSet

from accounts.permissions import IsManager
from audit.models import AuditLog
from audit.serializers import AuditLogSerializer


class AuditLogViewSet(ReadOnlyModelViewSet):
    """
    Read-only viewset for :model:`audit.AuditLog`.

    **Permissions**: ``IsManager`` — only Admins and Managers may view
    the audit trail.

    **Filtering** (via ``django-filter``):
    - ``action`` — exact match on action type
    - ``entity_type`` — exact match on entity model name
    - ``performed_by`` — exact match on the user's PK

    **Search** (``?search=``):
    - ``entity_name``
    - ``entity_type``

    **Ordering** (``?ordering=``):
    - ``created_at`` (default, descending)
    - ``action``
    - ``entity_type``
    """

    queryset = AuditLog.objects.select_related('performed_by').all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsManager]
    filterset_fields = ['action', 'entity_type', 'performed_by']
    search_fields = ['entity_name', 'entity_type']
    ordering_fields = ['created_at', 'action', 'entity_type']
