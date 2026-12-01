from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import CheckoutForm
from .models import *
from .services import *
import shop.products.models as product_module


@login_required
def cart_list(request):
    order = (
        Order.objects.filter(user=request.user, status="new")
        .order_by("-created_at")
        .first()
    )

    cart_items = (
        order.items.select_related("product").all()
        if order else []
    )

    cart_total = order.total_price if order else Decimal("0.00")

    return render(request, "main/cart.html", {
        "cart_items": cart_items,
        "cart_total": cart_total,
    })


@login_required
@require_POST
@transaction.atomic
def cart_add(request, product_id):
    product = get_object_or_404(product_module.Product, pk=product_id)

    if not product.available or product.quantity <= 0:
        messages.error(request, "This product is currently unavailable.")
        return redirect("cart")

    order = (
        Order.objects
        .filter(user=request.user, status="new")
        .order_by("-created_at")
        .first()
    )

    if order is None:
        order = Order.objects.create(user=request.user)

    item = OrderItem.objects.filter(
        order=order,
        product=product
    ).first()

    if item:
        if item.quantity >= product.quantity:
            messages.error(request, "Not enough products in stock.")
            return redirect("cart")

        item.quantity += 1
        item.save(update_fields=["quantity"])
    else:
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            price=product.price,
        )

    order.total_price = sum(
        (item.price * item.quantity for item in order.items.all()),
        Decimal("0.00"),
    )
    order.save(update_fields=["total_price"])

    messages.success(request, "Product added to cart.")
    return redirect("cart")


@login_required
def order_list(request):
    orders = get_user_orders(request.user)

    return render(request, "orders/order_list.html", {
        "orders": orders,
    })


@login_required
def order_detail(request, order_id):
    order = get_order(order_id)

    if order.user != request.user:
        return redirect("order_list")

    items = get_order_items(order)

    return render(request, "orders/order_detail.html", {
        "order": order,
        "items": items,
    })


@login_required
def cart_view(request):
    order = (
        Order.objects
        .filter(user=request.user, status="new")
        .order_by("-created_at")
        .first()
    )

    cart_items = []

    if order:
        cart_items = list(
            order.items.select_related(
                "product",
                "product__category",
            ).all()
        )

        for item in cart_items:
            item.total_price = item.price * item.quantity

    cart_total = order.total_price if order else Decimal("0.00")

    return render(request, "main/cart.html", {
        "cart_items": cart_items,
        "cart_total": cart_total,
    })


# CHECKOUT
@login_required
def checkout(request):
    order = (
        Order.objects
        .filter(user=request.user, status="new")
        .order_by("-created_at")
        .first()
    )

    if not order or not order.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    cart_items = list(
        order.items.select_related(
            "product",
            "product__category",
        )
    )

    for item in cart_items:
        item.total_price = item.price * item.quantity

    cart_total = sum(
        (item.total_price for item in cart_items),
        Decimal("0.00"),
    )

    if request.method == "POST":
        form = CheckoutForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.select_for_update().get(
                    pk=order.pk,
                    user=request.user,
                    status="new",
                )

                order_items = list(
                    order.items.select_related("product")
                )

                if not order_items:
                    messages.error(request, "Your cart is empty.")
                    return redirect("cart")

                total = Decimal("0.00")

                for item in order_items:
                    product = (
                        product_module.Product.objects
                        .select_for_update()
                        .get(pk=item.product_id)
                    )

                    if not product.available or product.quantity <= 0:
                        messages.error(
                            request,
                            f"{product.title} is out of stock.",
                        )
                        return redirect("cart")

                    if item.quantity > product.quantity:
                        messages.error(
                            request,
                            f"Only {product.quantity} units of "
                            f"{product.title} are available.",
                        )
                        return redirect("cart")

                    product.quantity -= item.quantity
                    product.sold_quantity += item.quantity

                    if product.quantity == 0:
                        product.available = False

                    product.save(update_fields=[
                        "quantity",
                        "sold_quantity",
                        "available",
                    ])

                    total += item.price * item.quantity

                order.total_price = total
                order.status = "processing"
                order.save(update_fields=["total_price", "status"])

            messages.success(request, "Your order has been placed.")
            return redirect("order_success", order_id=order.id)

    else:
        form = CheckoutForm()

    return render(request, "main/checkout.html", {
        "form": form,
        "order": order,
        "cart_items": cart_items,
        "cart_total": cart_total,
    })


@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        id=order_id,
        user=request.user,
    )

    order_items = list(order.items.all())

    for item in order_items:
        item.total_price = item.price * item.quantity

    return render(request, "main/order_success.html", {
        "order": order,
        "order_items": order_items,
    })


# ORDER SUCCESS
@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        id=order_id,
        user=request.user,
    )

    order_items = list(order.items.all())

    for item in order_items:
        item.total_price = item.price * item.quantity

    return render(request, "main/order_success.html", {
        "order": order,
        "order_items": order_items,
    })