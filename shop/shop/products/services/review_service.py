import shop.products.models.review as review_module



def create_review(user, product, rating, text=""):
    return review_module.Review.objects.create(
        user=user,
        product=product,
        rating=rating,
        text=text,
    )


def update_review(review, rating=None, text=None):
    if rating is not None:
        review.rating = rating

    if text is not None:
        review.text = text

    review.save()

    return review


def delete_review(review):
    return review_module.review.delete()


def get_product_reviews(product):
    return review_module.Review.objects.filter(
        product=product,
    ).select_related("user")