from django.db import models
from django.conf import settings
import shop.core.models as time_stamped_model_module


class Product(time_stamped_model_module.TimeStampedModel):
    title = models.CharField(
        max_length=150,
        verbose_name="Title",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Price",
    )

    quantity = models.PositiveIntegerField(default=0)
    sold_quantity = models.PositiveIntegerField(default=0)

    available = models.BooleanField(
        default=True,
        verbose_name="Available",
    )
    category = models.ForeignKey(
        "products.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="products",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def is_available(self):
        return self.available and self.quantity > 0