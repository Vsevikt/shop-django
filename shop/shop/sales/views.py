
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.shortcuts import render, redirect

from shop.sales.models import Sale
from shop.users.models import User


@login_required
def sales_overview(request):
    if request.user.role != User.Role.SELLER:
        return redirect("home")

    sales = (
        Sale.objects
        .filter(seller=request.user)
        .select_related("customer", "seller", "product")
        .order_by("-sale_date")
    )

    summary = sales.aggregate(
        total_revenue=Sum("amount"),
        total_sales=Count("id"),
        products_sold=Sum("quantity"),
        total_customers=Count("customer", distinct=True),
    )

    context = {
        "sales": sales,
        "total_revenue": summary["total_revenue"] or 0,
        "total_sales": summary["total_sales"] or 0,
        "products_sold": summary["products_sold"] or 0,
        "total_customers": summary["total_customers"] or 0,
    }

    return render(request, "main/sales.html", context)
