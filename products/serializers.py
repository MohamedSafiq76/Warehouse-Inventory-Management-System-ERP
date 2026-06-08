"""Serializers for the products app.

Provides serializers for Category and Product models with separate
read (list/retrieve) and write (create/update) serializers for Product.
"""

from rest_framework import serializers

from products.models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for the Category model.

    Used for all CRUD operations on categories.
    """

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ProductListSerializer(serializers.ModelSerializer):
    """Read-only serializer for Product list and detail views.

    Includes a nested category_name field for convenient display
    without requiring a separate API call for category details.
    """

    category_name = serializers.CharField(
        source="category.name",
        read_only=True,
        help_text="Name of the product's category.",
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "description",
            "category",
            "category_name",
            "unit_price",
            "unit_of_measure",
            "reorder_level",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """Write serializer for creating and updating products.

    Accepts category as a primary key and validates SKU uniqueness,
    excluding the current instance on update to allow keeping the same SKU.
    """

    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        help_text="Primary key of the category this product belongs to.",
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "description",
            "category",
            "unit_price",
            "unit_of_measure",
            "reorder_level",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_sku(self, value: str) -> str:
        """Validate that the SKU is unique, excluding the current instance on update.

        Args:
            value: The SKU value to validate.

        Returns:
            The validated SKU value.

        Raises:
            serializers.ValidationError: If a product with this SKU already exists.
        """
        queryset = Product.objects.filter(sku=value)

        # On update, exclude the current instance from the uniqueness check
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "A product with this SKU already exists."
            )
        return value
