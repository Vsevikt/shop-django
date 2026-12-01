import shop.products.models.product as product_module


def create_product(**data):
    return product_module.Product.objects.create(**data)


def update_product(product_id, **data):
    product = product_module.Product.objects.get(pk=product_id)

    for field, value in data.items():
        setattr(product, field, value)

    product.save(update_fields=data.keys())

    return product


def delete_product(product_id):
    product = product_module.Product.objects.get(pk=product_id)
    product.delete()