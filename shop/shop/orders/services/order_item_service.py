import shop.orders.models.order_item as order_item_module


def create_order_item(order, product, quantity):
    return order_item_module.OrderItem.objects.create(
        order=order,
        product=product,
        quantity=quantity,
        price=product.price,
    )


def get_order_items(order):
    return order_item_module.OrderItem.objects.filter(
        order=order,
    ).select_related("product")


def delete_order_item(item_id):
    item = order_item_module.OrderItem.objects.get(pk=item_id)
    item.delete()