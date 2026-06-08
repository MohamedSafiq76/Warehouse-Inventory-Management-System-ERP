"""Models for the products app.

Defines Category and Product models for warehouse inventory management.
"""

from django.db import models


class Category(models.Model):
    """Product category for organizing inventory items.

    Categories provide a hierarchical grouping mechanism for products,
    allowing logical organization and filtering of inventory.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="category name",
        help_text="Unique name for the product category.",
    )
    description = models.TextField(
        blank=True,
        verbose_name="description",
        help_text="Optional description of the category.",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="active",
        help_text="Designates whether this category is active.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="created at",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="updated at",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "category"
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    """Product model representing an inventory item in the warehouse.

    Each product belongs to a category and tracks pricing, unit of measure,
    and reorder thresholds for inventory management.
    """

    class UnitOfMeasure(models.TextChoices):
        PIECE = "PIECE", "Piece"
        KG = "KG", "Kilogram"
        LITER = "LITER", "Liter"
        METER = "METER", "Meter"
        BOX = "BOX", "Box"
        PACK = "PACK", "Pack"
        SET = "SET", "Set"

    name = models.CharField(
        max_length=200,
        verbose_name="product name",
        help_text="Name of the product.",
    )
    sku = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="SKU",
        help_text="Stock Keeping Unit – unique identifier for the product.",
    )
    description = models.TextField(
        blank=True,
        verbose_name="description",
        help_text="Optional detailed description of the product.",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="category",
        help_text="Category this product belongs to.",
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="unit price",
        help_text="Price per unit of the product.",
    )
    unit_of_measure = models.CharField(
        max_length=20,
        choices=UnitOfMeasure.choices,
        default=UnitOfMeasure.PIECE,
        verbose_name="unit of measure",
        help_text="Measurement unit for the product.",
    )
    reorder_level = models.PositiveIntegerField(
        default=10,
        verbose_name="reorder level",
        help_text="Minimum stock level before reorder is triggered.",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="active",
        help_text="Designates whether this product is active.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="created at",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="updated at",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "product"
        verbose_name_plural = "products"

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"
