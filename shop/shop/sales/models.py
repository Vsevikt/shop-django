from django.conf import settings
from django.db import models

from shop.products.models import Product


class Sale(models.Model):

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="purchases",
        limit_choices_to={"role": "customer"},
        verbose_name="Customer",
    )

    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sales",
        limit_choices_to={"role": "seller"},
        verbose_name="Seller",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="sales",
        verbose_name="Product",
    )

    sale_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Sale Date",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Sale Amount",
    )

    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="Quantity Sold",
    )

    def __str__(self):
        return f"Sale #{self.pk} - {self.product.title}"