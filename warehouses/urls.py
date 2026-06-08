"""
URL configuration for the warehouses app.

Registers the WarehouseViewSet with a DefaultRouter so that the standard
list / create / retrieve / update / partial_update / destroy endpoints
are available under the ``/api/warehouses/`` prefix (set in config/urls.py).
"""

from rest_framework.routers import DefaultRouter

from warehouses.views import WarehouseViewSet

router = DefaultRouter()
router.register(r"", WarehouseViewSet, basename="warehouse")

urlpatterns = router.urls
