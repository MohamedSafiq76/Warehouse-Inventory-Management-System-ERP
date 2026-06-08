"""
URL configuration for the inventory app.

Routes are generated automatically by the DefaultRouter for the
InventoryItemViewSet, including the custom ``low-stock`` action.
"""

from rest_framework.routers import DefaultRouter

from inventory.views import InventoryItemViewSet

router = DefaultRouter()
router.register('', InventoryItemViewSet, basename='inventoryitem')

urlpatterns = router.urls
