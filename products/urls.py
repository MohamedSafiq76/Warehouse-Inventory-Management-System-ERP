"""URL configuration for the products app.

Registers CategoryViewSet and ProductViewSet with the DefaultRouter
to provide standard REST API endpoints.
"""

from rest_framework.routers import DefaultRouter

from products.views import CategoryViewSet, ProductViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")

urlpatterns = router.urls
