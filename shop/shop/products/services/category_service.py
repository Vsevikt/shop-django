import shop.products.models.category as category_module


def create_category(**data):
    return category_module.Category.objects.create(**data)


def update_category(category_id, **data):
    category = category_module.Category.objects.get(pk=category_id)

    for field, value in data.items():
        setattr(category, field, value)

    category.save(update_fields=data.keys())

    return category


def delete_category(category_id):
    category = category_module.Category.objects.get(pk=category_id)
    category.delete()


def get_categories():
    return category_module.Category.objects.filter(
        is_active=True,
        parent__isnull=True,
    ).prefetch_related("children")