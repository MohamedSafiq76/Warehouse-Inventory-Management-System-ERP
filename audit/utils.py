"""
Audit logging utilities for the Warehouse Inventory Management System.

Provides a convenient ``log_audit`` helper that every other app calls to
record significant actions (create, update, delete, stock movements, etc.)
into the :model:`audit.AuditLog` table.

Usage::

    from audit.utils import log_audit

    log_audit(
        action='CREATE',
        entity_type='Product',
        entity_id=product.pk,
        entity_name=product.name,
        changes={'name': {'old': None, 'new': 'Widget'}},
        user=request.user,
        request=request,
    )
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from django.db import models


def _make_serializable(obj: Any) -> Any:
    """
    Recursively convert non-JSON-serializable types to their string
    representations so the value can be stored in a ``JSONField``.

    Supported conversions:
    - ``Decimal``  → ``str``
    - ``datetime`` → ISO-8601 string
    - ``date``     → ISO-8601 string
    - ``uuid.UUID``→ ``str``
    - ``bytes``    → decoded UTF-8 string (lossy if not valid UTF-8)
    - ``set``      → ``list``
    - ``dict``     → recursively processed dict
    - ``list`` / ``tuple`` → recursively processed list

    Everything else is returned as-is and left for the JSON encoder to
    handle (it will raise on truly unserialisable objects).
    """
    if obj is None:
        return obj

    if isinstance(obj, dict):
        return {key: _make_serializable(value) for key, value in obj.items()}

    if isinstance(obj, (list, tuple)):
        return [_make_serializable(item) for item in obj]

    if isinstance(obj, set):
        return [_make_serializable(item) for item in obj]

    if isinstance(obj, Decimal):
        return str(obj)

    if isinstance(obj, datetime):
        return obj.isoformat()

    if isinstance(obj, date):
        return obj.isoformat()

    if isinstance(obj, uuid.UUID):
        return str(obj)

    if isinstance(obj, bytes):
        return obj.decode('utf-8', errors='replace')

    if isinstance(obj, models.Model):
        return str(obj)

    return obj


def log_audit(
    action: str,
    entity_type: str,
    entity_id: int,
    entity_name: str,
    changes: dict | None = None,
    user: Any | None = None,
    request: Any | None = None,
) -> None:
    """
    Create an audit log entry.

    This is the **single entry-point** that all other apps use to record
    actions in the audit trail.  It extracts the client IP address from the
    request (respecting ``X-Forwarded-For`` when behind a reverse proxy)
    and ensures the ``changes`` payload is JSON-serializable before
    persisting.

    Args:
        action:      One of the ``AuditLog.ACTION_CHOICES`` values
                     (``CREATE``, ``UPDATE``, ``DELETE``, ``STOCK_IN``,
                     ``STOCK_OUT``, ``ADJUSTMENT``).
        entity_type: The model name, e.g. ``'Product'``, ``'Warehouse'``.
        entity_id:   The primary key of the affected entity.
        entity_name: A human-readable label for the entity.
        changes:     Optional dict of ``{'field': {'old': …, 'new': …}}``
                     describing what changed.
        user:        The :model:`accounts.User` who performed the action.
                     May be ``None`` for system-initiated actions.
        request:     The current ``HttpRequest``, used to extract the
                     client IP address.  May be ``None``.
    """
    from audit.models import AuditLog  # noqa: avoid circular imports

    # ── Extract client IP address ────────────────────────────────────
    ip_address = None
    if request:
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0].strip()
        else:
            ip_address = request.META.get('REMOTE_ADDR')

    # ── Ensure changes are JSON-safe ─────────────────────────────────
    serializable_changes = _make_serializable(changes) if changes else {}

    AuditLog.objects.create(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        entity_name=str(entity_name),
        changes=serializable_changes,
        performed_by=user,
        ip_address=ip_address,
    )
