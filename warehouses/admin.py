"""
Django admin configuration for the warehouses app.
"""

from django.contrib import admin

from warehouses.models import Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    """Admin interface configuration for the Warehouse model."""

    list_display = ("code", "name", "city", "state", "manager", "is_active")
    list_filter = ("is_active", "state", "city")
    search_fields = ("name", "code", "city")
    list_select_related = ("manager",)
