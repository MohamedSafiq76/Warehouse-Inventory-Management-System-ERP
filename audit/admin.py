"""
Django admin configuration for the Audit app.

Audit log entries are **immutable** — they cannot be created, edited, or
deleted through the admin interface.  The admin registration exists solely
to provide a convenient read-only browser for administrators.
"""

from django.contrib import admin
from django.http import HttpRequest

from audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read-only admin view for :model:`audit.AuditLog`."""

    # ── Display ──────────────────────────────────────────────────────
    list_display = (
        'action',
        'entity_type',
        'entity_id',
        'entity_name',
        'performed_by',
        'created_at',
    )
    list_filter = ('action', 'entity_type', 'created_at')
    search_fields = ('entity_name', 'entity_type')
    list_select_related = ('performed_by',)

    # ── Make every field read-only ───────────────────────────────────
    readonly_fields = (
        'action',
        'entity_type',
        'entity_id',
        'entity_name',
        'changes',
        'performed_by',
        'ip_address',
        'created_at',
    )

    # ── Prevent all mutations ────────────────────────────────────────
    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(
        self, request: HttpRequest, obj: AuditLog | None = None
    ) -> bool:
        return False

    def has_delete_permission(
        self, request: HttpRequest, obj: AuditLog | None = None
    ) -> bool:
        return False
