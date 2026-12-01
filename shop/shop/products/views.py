from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm
from .models import *
from .services import *

import shop.users.models as user_module


@login_required
def product_create(request):
    if request.user.role != user_module.User.Role.SELLER:
        return redirect("home")

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()

            return redirect(
                "user_profile",
                user_id=request.user.id,
            )
    else:
        form = ProductForm()

    return render(
        request,
        "main/product_create.html",
        {
            "form": form,
        },
    )


def product_update(request, product_id):
    if request.method == "POST":
        data = {
            "title": request.POST.get("title"),
            "description": request.POST.get("description"),
            "price": request.POST.get("price"),
            "quantity": request.POST.get("quantity"),
            "available": request.POST.get("available") == "on",
        }

        update_product(product_id, **data)

        return redirect("product_list")

    return redirect("product_list")


def product_list(request):
    query = request.GET.get("q", "").strip()

    products = Product.objects.filter(
        available=True,
        quantity__gt=0,
    )

    if query:
        products = products.filter(
            Q(title__icontains=query)
        )

    return render(request, "main/products.html", {
        "products": products,
        "query": query,
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)

    return render(request, "main/product.html", {
        "product": product,
    })

def category_list(request):
    categories = Category.objects.all()

    return render(request, "main/categories.html", {
        "categories": categories,
    })


def category_create(request):
    if request.method == "POST":
        data = {
            "name": request.POST.get("name"),
            "parent_id": request.POST.get("parent") or None,
            "is_active": True,
        }

        create_category(**data)

        return redirect("category_list")

    return render(request, "main/category_create.html")


def category_products(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
    )

    products = Product.objects.filter(
        category=category,
        available=True,
        quantity__gt=0,
    )

    return render(request, "main/products.html", {
        "products": products,
        "category": category,
        "categories": Category.objects.all(),
    })


def category_update(request, category_id):
    category = get_object_or_404(
        Category,
        pk=category_id,
    )

    if request.method == "POST":
        data = {
            "name": request.POST.get("name"),
            "parent_id": request.POST.get("parent") or None,
            "is_active": request.POST.get("is_active") == "on",
        }

        update_category(category_id, **data)

        return redirect("category_list")

    return render(request, "main/category_update.html", {
        "category": category,
    })


def category_delete(request, category_id):
    category = get_object_or_404(
        Category,
        pk=category_id,
    )

    if request.method == "POST":
        delete_category(category_id)

    return redirect("category_list")


@login_required
def favorite_list(request):
    favorites = get_user_favorites(request.user)

    return render(request, "main/favorites.html", {
        "favorites": favorites,
    })


@login_required
def favorite_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    add_to_favorites(request.user, product)
    return redirect("favorites")


@login_required
def favorite_remove(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    remove_from_favorites(request.user, product)
    return redirect("favorites")
