"""Admin configuration for the products app.

Registers Category and Product models with the Django admin site,
providing search, filtering, and display customization.
"""

from django.contrib import admin

from products.models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for the Category model."""

    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for the Product model."""

    list_display = (
        "sku",
        "name",
        "category",
        "unit_price",
        "reorder_level",
        "is_active",
    )
    list_filter = ("category", "is_active", "unit_of_measure")
    search_fields = ("name", "sku")
    list_select_related = ("category",)
