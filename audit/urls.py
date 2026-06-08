"""
URL configuration for the Audit app.

Registers the :class:`AuditLogViewSet` at the router root so the
resulting endpoints are:

- ``GET /``  → list audit log entries (paginated)
- ``GET /<pk>/`` → retrieve a single audit log entry
"""

from rest_framework.routers import DefaultRouter

from audit.views import AuditLogViewSet

router = DefaultRouter()
router.register('', AuditLogViewSet, basename='auditlog')

urlpatterns = router.urls
