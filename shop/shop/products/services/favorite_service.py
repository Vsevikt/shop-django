import shop.products.models.favorite as favorite_module


def add_to_favorites(user, product):
    favorite, created = favorite_module.Favorite.objects.get_or_create(
        user=user,
        product=product,
    )
    return favorite, created


def remove_from_favorites(user, product):
    return favorite_module.Favorite.objects.filter(
        user=user,
        product=product,
    ).delete()


def get_user_favorites(user):
    return favorite_module.Favorite.objects.filter(
        user=user,
    ).select_related("product")