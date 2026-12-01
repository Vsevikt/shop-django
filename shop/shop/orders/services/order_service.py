from django.db import transaction
import shop.orders.models.order as order_module

from .order_item_service import create_order_item


@transaction.atomic
def create_order(user, products):
    order = order_module.Order.objects.create(user=user)

    total_price = 0

    for product, quantity in products:
        item = create_order_item(order, product, quantity)
        total_price += item.price * item.quantity

    order.total_price = total_price
    order.save(update_fields=["total_price"])

    return order


def get_user_orders(user):
    return order_module.Order.objects.filter(
        user=user,
    ).prefetch_related("items__product")


def get_order(order_id):
    return order_module.Order.objects.get(pk=order_id)


def update_order_status(order_id, status):
    order = order_module.Order.objects.get(pk=order_id)
    order.status = status
    order.save(update_fields=["status"])
    return order


def delete_order(order_id):
    order = order_module.Order.objects.get(pk=order_id)
    order.delete()