"""
URL configuration for the transactions app.

Registers the TransactionViewSet at the root path, providing:
- GET  /           — list all transactions
- POST /           — create a new transaction
- GET  /{id}/      — retrieve a single transaction
"""

from rest_framework.routers import DefaultRouter

from transactions.views import TransactionViewSet

router = DefaultRouter()
router.register('', TransactionViewSet, basename='transaction')

urlpatterns = router.urls
