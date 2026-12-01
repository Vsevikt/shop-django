from django.db.models import query
from django.shortcuts import render

import shop.products.models as model_module


# html
def home(request):
    categories = model_module.Category.objects.all()

    featured_products = model_module.Product.objects.filter(
        available=True,
        quantity__gt=0,
    ).order_by("-created_at")[:8]

    return render(request, "main/index.html", {
        "categories": categories,
        "featured_products": featured_products,
    })

def login(request):
    return render(request, 'main/login.html')

def register(request):
    return render(request, 'main/register.html')

def product(request):
    return render(request, 'main/product.html')

def products(request):
    products = model_module.Product.objects.filter(
        available=True,
        quantity__gt=0,
    ).select_related("category").order_by("-created_at")

    return render(request, "main/products.html", {
        "products": products,
        "query": query,
    })

def sales(request):
    return render(request, 'main/sales.html')

def user(request):
    return render(request, 'main/user.html')


