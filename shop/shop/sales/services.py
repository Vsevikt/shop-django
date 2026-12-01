import shop.products.models.product as product_module
import shop.sales.models.sale as sale_module
import shop.users.models.user as user_module

from django.core.exceptions import ValidationError
from django.db import transaction


@transaction.atomic
def create_sale(customer_id, seller, product_id, quantity):

    if seller.role != user_module.User.Role.SELLER:
        raise ValidationError("Only sellers can create sales.")

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValidationError("Invalid quantity.")

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    try:
        customer = user_module.User.objects.get(
            id=customer_id,
            role=user_module.User.Role.CUSTOMER,
        )
    except user_module.User.DoesNotExist:
        raise ValidationError("Customer does not exist.")

    try:
        product = product_module.Product.objects.select_for_update().get(
            id=product_id,
            seller=seller,
        )
    except product_module.Product.DoesNotExist:
        raise ValidationError("Product does not exist or does not belong to you.")

    if not product.available:
        raise ValidationError("Product is unavailable.")

    if product.quantity < quantity:
        raise ValidationError("Not enough products in stock.")

    amount = product.price * quantity

    sale = sale_module.Sale.objects.create(
        customer=customer,
        seller=seller,
        product=product,
        quantity=quantity,
        amount=amount,
    )

    product.quantity -= quantity

    if product.quantity == 0:
        product.available = False

    product.save(update_fields=["quantity", "available"])

    return sale