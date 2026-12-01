from django.urls import path
from . import views

urlpatterns = [
    # Products
    path("", views.product_list, name="product_list"),
    path("create/", views.product_create, name="product_create"),
    path("<int:product_id>/", views.product_detail, name="product_detail"),
    path("<int:product_id>/update/", views.product_update, name="product_update"),

    # Categories
    path("categories/", views.category_list, name="categories"),
    path("categories/create/", views.category_create, name="category_create"),
    path(
        "categories/<slug:category_slug>/",
        views.category_products,
        name="category_products",
    ),
    path(
        "categories/<int:category_id>/update/",
        views.category_update,
        name="category_update",
    ),
    path(
        "categories/<int:category_id>/delete/",
        views.category_delete,
        name="category_delete",
    ),

    # Favorites
    path("favorites/", views.favorite_list, name="favorites"),
    path(
        "favorites/add/<int:product_id>/",
        views.favorite_add,
        name="favorite_add",
    ),
    path(
        "favorites/remove/<int:product_id>/",
        views.favorite_remove,
        name="favorite_remove",
    ),
]