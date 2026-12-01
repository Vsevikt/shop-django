from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count

from shop.users.forms import (
    LoginForm,
    CustomerRegistrationForm,
    SellerRegistrationForm,
)

import shop.products.models as product_module
import shop.users.models as user_module
import shop.sales.models as sale_module


def login_view(request):
    form = LoginForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data["email"].lower(),
            password=form.cleaned_data["password"],
        )

        if user is not None:
            login(request, user)

            if user.role == user_module.User.Role.SELLER:
                return redirect("seller_dashboard", user_id=user.id)

            return redirect("home")

        form.add_error(None, "Invalid email or password.")

    return render(request, "main/login.html", {
        "form": form,
    })


def register_view(request):
    form = CustomerRegistrationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("home")

    return render(request, "main/register.html", {
        "form": form,
    })


def logout_view(request):
    if request.method == "POST":
        logout(request)

    return redirect("home")



@login_required
def customer_detail(request, user_id):
    customer = get_object_or_404(
        user_module.User,
        id=user_id,
        role=user_module.User.Role.CUSTOMER,
    )

    return render(request, "users/customer_detail.html", {
        "customer": customer,
    })



def seller_register(request):
    if request.method == "POST":
        form = SellerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect(
                "seller_dashboard",
                user_id=user.id,
            )
    else:
        form = SellerRegistrationForm()

    return render(
        request,
        "main/seller_register.html",
        {"form": form},
    )

@login_required
def seller_dashboard(request, user_id):
    if request.user.role != user_module.User.Role.SELLER:
        return redirect("home")

    if request.user.id != user_id:
        return redirect("home")

    return redirect(
        "user_profile",
        user_id=request.user.id,
    )

@login_required
def user_profile(request, user_id):
    profile_user = get_object_or_404(
        user_module.User,
        id=user_id,
    )

    if request.user.id != profile_user.id:
        return redirect("home")

    section = request.GET.get("section", "dashboard")

    allowed_sections = ["dashboard", "profile", "products", "sales"]

    if section not in allowed_sections:
        section = "dashboard"


    if profile_user.role != user_module.User.Role.SELLER:
        if section in ["dashboard", "products", "sales"]:
            section = "profile"

    products = product_module.Product.objects.filter(
        seller=profile_user
    )

    sales = (
        sale_module.Sale.objects
        .filter(seller=profile_user)
        .select_related("customer", "product")
        .order_by("-sale_date")
    )

    summary = sales.aggregate(
        total_revenue=Sum("amount"),
        total_sales=Count("id"),
        products_sold=Sum("quantity"),
    )

    context = {
        "profile_user": profile_user,
        "section": section,
        "products": products,
        "sales": sales,
        "sales_count": summary["total_sales"] or 0,
        "products_sold": summary["products_sold"] or 0,
        "total_revenue": summary["total_revenue"] or 0,
    }

    return render(request, "main/user.html", context)
