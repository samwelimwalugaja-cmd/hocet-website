from urllib.parse import quote

from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.content import UI
from apps.core.models import PaymentSettings
from apps.core.page_editing import get_page

from .forms import OrderForm
from .models import Order, Product

CATEGORY_KEYS = {
    "shop/farm": Product.Category.FARM,
    "shop/livestock": Product.Category.LIVESTOCK,
    "shop/merchandise": Product.Category.MERCHANDISE,
}


def shop_page(request, page_key):
    page = get_page(page_key)
    if page is None:
        raise Http404("Shop page not found")

    category = CATEGORY_KEYS.get(page_key)
    products = Product.objects.filter(is_active=True, category=category) if category else None
    page_obj = None
    if products is not None:
        page_obj = Paginator(products, 6).get_page(request.GET.get("page"))
        products = page_obj.object_list
    return render(
        request,
        "shop/page.html",
        {"page": page, "products": products, "page_obj": page_obj},
    )


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    unit_options = product.unit_options
    unit_choices = unit_options and product.unit_choices or Product.Unit.choices
    default_unit = product.default_unit or Product.Unit.PIECE

    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "unit_options": unit_options,
            "unit_choices": unit_choices,
            "default_unit": default_unit,
        },
    )


def _checkout_selection(product, data):
    options = product.unit_options
    default_unit = product.default_unit or Product.Unit.PIECE
    unit = data.get("unit", default_unit)
    if unit not in {option["value"] for option in options}:
        unit = default_unit

    try:
        quantity = int(data.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, quantity)

    price = product.price_for(unit)
    return {
        "unit": unit,
        "unit_label": dict(Product.Unit.choices).get(unit, unit),
        "quantity": quantity,
        "unit_price": price,
        "total_price": price * quantity,
        "options": options,
    }


def checkout(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    data = request.POST if request.method == "POST" else request.GET
    selection = _checkout_selection(product, data)
    invalid_unit = bool(
        data.get("unit") and data.get("unit") != selection["unit"]
    )
    if invalid_unit:
        messages.error(request, str(UI["choose_unit_help"]))

    form = OrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid() and not invalid_unit:
        order = form.save(commit=False)
        order.product = product
        order.unit_type = selection["unit"]
        order.quantity = selection["quantity"]
        order.unit_price = selection["unit_price"]
        order.total_price = selection["total_price"]
        order.save()
        messages.success(request, str(UI["order_received"]))
        return redirect("shop:order_success", pk=order.pk)

    return render(
        request,
        "shop/checkout.html",
        {
            "product": product,
            "form": form,
            "selection": selection,
        },
    )


def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    payment = PaymentSettings.load()
    receipt = (
        f"Habari, nimenunua {order.product.title} ({order.quantity_display}) kwa "
        f"{order.total_price:,} TZS. Namba yangu ya oda ni #{order.pk}."
    )
    whatsapp_url = (
        f"https://wa.me/{payment.whatsapp_link_number}"
        f"?text={quote(receipt)}"
    )
    return render(
        request,
        "shop/order_success.html",
        {"order": order, "payment": payment, "whatsapp_url": whatsapp_url},
    )
