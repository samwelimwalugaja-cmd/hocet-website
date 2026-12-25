import json
import logging
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from urllib.parse import quote

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from apps.core.content import UI
from apps.core.models import PaymentSettings
from apps.core.page_editing import get_page

from . import azampay, card_gateway
from .forms import CardDetailsForm, OrderForm
from .invoice import build_invoice_pdf
from .models import (
    DonationTransaction,
    Order,
    PaymentTransaction,
    Product,
    RecurringDonation,
    ShopCategory,
    Sponsorship,
)
from .notifications import send_payment_confirmation_email
from .receipt import build_receipt_pdf

logger = logging.getLogger(__name__)

INVOICE_DAYS = 2

CATEGORY_KEYS = {
    "shop/farm": Product.Category.FARM,
    "shop/livestock": Product.Category.LIVESTOCK,
    "shop/merchandise": Product.Category.MERCHANDISE,
}


def _search_products(request, queryset):
    query = (request.GET.get("q") or "").strip()
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(title_en__icontains=query)
            | Q(summary__icontains=query)
            | Q(summary_en__icontains=query)
        )
    return queryset, query


def shop_home(request):
    categories = list(ShopCategory.objects.filter(is_active=True))
    selected = (request.GET.get("category") or "").strip()
    products = Product.objects.filter(is_active=True)
    if selected:
        products = products.filter(shop_category__slug=selected)
    products, query = _search_products(request, products)
    products = list(products)

    groups = []
    if not selected and not query:
        category_ids = {category.pk for category in categories}
        for category in categories:
            items = [product for product in products if product.shop_category_id == category.pk]
            if items:
                groups.append({"category": category, "products": items[:4]})
        others = [
            product for product in products if product.shop_category_id not in category_ids
        ]
        if others:
            groups.append({"category": None, "products": others[:8]})
    else:
        groups.append({"category": None, "products": products})

    return render(
        request,
        "shop/home.html",
        {
            "categories": categories,
            "selected_category": selected,
            "query": query,
            "product_groups": groups,
            "total_products": len(products),
        },
    )


def product_list(request):
    products = Product.objects.filter(is_active=True)
    selected = (request.GET.get("category") or "").strip()
    if selected:
        products = products.filter(shop_category__slug=selected)
    products, query = _search_products(request, products)
    page_obj = Paginator(products, 12).get_page(request.GET.get("page"))
    return render(
        request,
        "shop/product_list.html",
        {
            "page": get_page("shop/products") or {},
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "categories": ShopCategory.objects.filter(is_active=True),
            "selected_category": selected,
            "query": query,
        },
    )


def track_order(request):
    number = (request.GET.get("order_number") or "").strip().upper()
    order = None
    if number:
        order = (
            Order.objects.select_related("product")
            .filter(order_number__iexact=number)
            .first()
        )
    return render(
        request,
        "shop/track_order.html",
        {
            "page": get_page("shop/track-order") or {},
            "order": order,
            "order_number": number,
            "not_found": bool(number and order is None),
        },
    )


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


def _record_transaction(order, provider):
    reference, _created = PaymentTransaction.objects.get_or_create(
        external_id=order.order_number,
        defaults={
            "order": order,
            "amount": order.total_price,
            "provider": provider,
        },
    )
    reference.order = order
    reference.amount = order.total_price
    reference.provider = provider
    reference.save(update_fields=["order", "amount", "provider", "updated_at"])
    return reference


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
    card_form = CardDetailsForm(request.POST or None)
    card_requested = request.POST.get("payment_method") == Order.PaymentMethod.CARD
    card_is_valid = (not card_requested) or card_form.is_valid()
    if (
        request.method == "POST"
        and form.is_valid()
        and not invalid_unit
        and card_is_valid
    ):
        order = form.save(commit=False)
        order.product = product
        order.unit_type = selection["unit"]
        order.quantity = selection["quantity"]
        order.unit_price = selection["unit_price"]
        order.total_price = selection["total_price"]
        order.payment_status = Order.PaymentStatus.PENDING
        order.expires_at = timezone.now() + timedelta(days=INVOICE_DAYS)
        order.save()

        provider = azampay.provider_for_phone(order.phone)
        if order.payment_method == Order.PaymentMethod.MOBILE_MONEY:
            _record_transaction(order, provider)

        if order.payment_method == Order.PaymentMethod.MOBILE_MONEY:
            if azampay.is_configured():
                try:
                    response = azampay.mno_checkout(
                        amount=order.total_price,
                        mobile_number=order.phone,
                        provider=provider,
                        external_id=order.order_number,
                        account_name=order.full_name,
                    )
                    order.transactions.filter(external_id=order.order_number).update(
                        status="initiated", payload=response
                    )
                except azampay.AzamPayError as error:
                    logger.warning("Checkout failed for %s: %s", order.order_number, error)
                    order.transactions.filter(external_id=order.order_number).update(
                        status="failed"
                    )
                    messages.error(
                        request,
                        "Payment could not start: "
                        + str(error)
                        + " Your order is safe - try again or use card.",
                    )
            else:
                messages.info(
                    request,
                    "AzamPay is not configured on this system. Your order was saved "
                    "and our team will follow up.",
                )
        elif order.payment_method == Order.PaymentMethod.CARD:
            _card_payment, paid, message = card_gateway.create_card_payment(
                card_form, order=order, amount=order.total_price
            )
            if paid:
                order.payment_status = Order.PaymentStatus.PAID
                order.paid_at = timezone.now()
                order.save(update_fields=["payment_status", "paid_at", "updated_at"])
                messages.success(request, message)
            else:
                messages.info(request, message)

        messages.success(request, str(UI["order_received"]))
        return redirect("shop:order_waiting", pk=order.pk)

    return render(
        request,
        "shop/checkout.html",
        {
            "product": product,
            "form": form,
            "card_form": card_form,
            "card_gateway_ready": card_gateway.is_configured(),
            "selection": selection,
            "payment": PaymentSettings.load(),
        },
    )




def _invoice_remaining(order):
    if not order.expires_at:
        return None
    return order.expires_at - timezone.now()


def order_waiting(request, pk):
    order = get_object_or_404(Order, pk=pk)
    transaction_record = order.latest_transaction
    remaining = _invoice_remaining(order)
    remaining_seconds = max(0, int(remaining.total_seconds())) if remaining else 0
    return render(
        request,
        "shop/order_waiting.html",
        {
            "order": order,
            "transaction": transaction_record,
            "card_payment": order.card_payments.first(),
            "payment": PaymentSettings.load(),
            "expired": order.is_invoice_expired,
            "remaining_seconds": remaining_seconds,
            "remaining_hours": remaining_seconds // 3600,
            "can_notify_paid": _can_notify_paid(order),
            "should_refresh": order.payment_status
            in (Order.PaymentStatus.PENDING, Order.PaymentStatus.PENDING_CONFIRMATION)
            and not order.is_invoice_expired,
        },
    )


def _can_notify_paid(order):
    return not order.is_paid and not order.is_invoice_expired


@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def order_lookup(request):
    if request.method != "POST":
        return render(request, "shop/order_lookup.html", {"page": get_page("shop/order-lookup") or {}})
    number = (request.POST.get("order_number") or "").strip().upper()
    order = None
    if number:
        order = (
            Order.objects.select_related("product")
            .filter(order_number__iexact=number)
            .first()
        )
    if order is None:
        return JsonResponse(
            {"found": False, "error": "Order Number not found. Please check again."},
            status=404,
        )

    expired = order.is_invoice_expired
    return JsonResponse(
        {
            "found": True,
            "order_number": order.order_number,
            "product": order.product.title if order.product_id else "Manual Payment",
            "quantity": order.quantity_display,
            "amount": f"{order.total_price:,}",
            "payment_status": order.payment_status,
            "payment_status_label": order.get_payment_status_display(),
            "payment_method": order.payment_method,
            "payment_method_label": order.get_payment_method_display(),
            "can_notify": _can_notify_paid(order),
            "expires_at": order.expires_at.strftime("%d %b %Y %H:%M")
            if order.expires_at
            else "",
            "expired": expired,
            "message": "Invoice has expired. Please re-order the item."
            if expired
            else "",
            "detail_url": reverse("shop:order_success", kwargs={"pk": order.pk}),
            "reorder_url": reverse("shop:checkout", kwargs={"pk": order.product_id})
            if order.product_id
            else "",
        }
    )


@require_POST
@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def order_notify_paid(request):
    number = (request.POST.get("order_number") or "").strip().upper()
    wants_json = request.headers.get("x-requested-with") == "XMLHttpRequest"
    order = (
        Order.objects.filter(order_number__iexact=number).first() if number else None
    )
    if order is None:
        message = "Order Number not found. Please check again."
        if wants_json:
            return JsonResponse({"ok": False, "error": message}, status=404)
        messages.error(request, message)
        return redirect("shop:list")

    if order.is_invoice_expired:
        message = "Invoice has expired. Please re-order the item."
        if wants_json:
            return JsonResponse({"ok": False, "error": message}, status=400)
        messages.error(request, message)
        return redirect("shop:order_waiting", pk=order.pk)

    if order.is_paid:
        message = "This order is already confirmed as paid."
        if wants_json:
            return JsonResponse(
                {
                    "ok": True,
                    "message": message,
                    "payment_status": order.payment_status,
                    "payment_status_label": order.get_payment_status_display(),
                }
            )
        messages.info(request, message)
        return redirect("shop:order_waiting", pk=order.pk)

    if order.payment_status != Order.PaymentStatus.PENDING_CONFIRMATION:
        order.payment_status = Order.PaymentStatus.PENDING_CONFIRMATION
        order.save(update_fields=["payment_status", "updated_at"])

    message = "Thank you. Our team will confirm your payment shortly."
    if wants_json:
        return JsonResponse(
            {
                "ok": True,
                "message": message,
                "payment_status": order.payment_status,
                "payment_status_label": order.get_payment_status_display(),
            }
        )
    messages.success(request, message)
    return redirect("shop:order_waiting", pk=order.pk)


def _recurring_payload(recurring):
    remaining = recurring.months_remaining
    return {
        "found": True,
        "donation_code": recurring.donation_code,
        "donor_name": recurring.donor_name,
        "amount": f"{recurring.amount:,}",
        "donation_type": recurring.donation_type,
        "donation_type_label": recurring.donation_type_label,
        "child_name": recurring.child.full_name if recurring.child_id else "",
        "duration_label": recurring.duration_label,
        "months_paid": recurring.months_paid,
        "months_remaining": remaining,
        "months_remaining_label": "Ongoing"
        if remaining is None
        else f"{remaining} months left",
        "status": recurring.status,
        "status_label": recurring.get_status_display(),
        "can_extend": recurring.duration_months is not None
        and recurring.status != RecurringDonation.Status.CANCELLED,
        "can_cancel": recurring.status
        in (RecurringDonation.Status.ACTIVE, RecurringDonation.Status.PAUSED),
    }


@require_POST
@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def recurring_donation_lookup(request):
    code = (request.POST.get("donation_code") or "").strip().upper()
    recurring = (
        RecurringDonation.objects.filter(donation_code__iexact=code).first()
        if code
        else None
    )
    if recurring is None:
        return JsonResponse(
            {"found": False, "error": "Donation code not found. Please check again."},
            status=404,
        )
    return JsonResponse(_recurring_payload(recurring))


@require_POST
@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def recurring_donation_action(request):
    code = (request.POST.get("donation_code") or "").strip().upper()
    action = (request.POST.get("action") or "").strip().lower()
    recurring = (
        RecurringDonation.objects.filter(donation_code__iexact=code).first()
        if code
        else None
    )
    if recurring is None:
        return JsonResponse(
            {"found": False, "error": "Donation code not found. Please check again."},
            status=404,
        )
    if action == "extend":
        if not recurring.extend(1):
            return JsonResponse(
                {
                    "found": True,
                    "ok": False,
                    "error": "This donation is ongoing and has no fixed duration to extend.",
                },
                status=400,
            )
        message = "Donation extended by 1 month."
    elif action == "cancel":
        if recurring.status != RecurringDonation.Status.CANCELLED:
            recurring.status = RecurringDonation.Status.CANCELLED
            recurring.save(update_fields=["status"])
        message = "Recurring donation cancelled."
    else:
        return JsonResponse(
            {"found": True, "ok": False, "error": "Unknown action."}, status=400
        )
    payload = _recurring_payload(recurring)
    payload.update({"ok": True, "message": message})
    return JsonResponse(payload)


def _sponsorship_payload(sponsorship):
    return {
        "found": True,
        "donation_code": sponsorship.donation_code,
        "child_name": sponsorship.child.full_name or sponsorship.child.name,
        "amount": f"{sponsorship.amount_per_month:,}",
        "duration_label": sponsorship.duration_label,
        "remaining_label": sponsorship.remaining_label,
        "status": sponsorship.status,
        "status_label": sponsorship.get_status_display(),
        "can_extend": sponsorship.status != Sponsorship.Status.CANCELLED,
        "can_cancel": sponsorship.status
        in (
            Sponsorship.Status.PENDING_APPROVAL,
            Sponsorship.Status.ACTIVE,
            Sponsorship.Status.PAUSED,
        ),
    }


@require_POST
@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def sponsorship_lookup(request):
    code = (request.POST.get("donation_code") or "").strip().upper()
    sponsorship = (
        Sponsorship.objects.select_related("child")
        .filter(donation_code__iexact=code)
        .first()
        if code
        else None
    )
    if sponsorship is None:
        return JsonResponse(
            {"found": False, "error": "Sponsorship code not found. Please check again."},
            status=404,
        )
    return JsonResponse(_sponsorship_payload(sponsorship))


@require_POST
@ratelimit(key="ip", rate="20/m", method="POST", block=True)
def sponsorship_action(request):
    code = (request.POST.get("donation_code") or "").strip().upper()
    action = (request.POST.get("action") or "").strip().lower()
    sponsorship = (
        Sponsorship.objects.select_related("child")
        .filter(donation_code__iexact=code)
        .first()
        if code
        else None
    )
    if sponsorship is None:
        return JsonResponse(
            {"found": False, "error": "Sponsorship code not found. Please check again."},
            status=404,
        )
    if action == "extend":
        sponsorship.extend(1)
        message = "Sponsorship extended by 1 year."
    elif action == "cancel":
        if sponsorship.status != Sponsorship.Status.CANCELLED:
            sponsorship.status = Sponsorship.Status.CANCELLED
            sponsorship.save(update_fields=["status"])
        message = "Sponsorship cancelled."
    else:
        return JsonResponse(
            {"found": True, "ok": False, "error": "Unknown action."}, status=400
        )
    payload = _sponsorship_payload(sponsorship)
    payload.update({"ok": True, "message": message})
    return JsonResponse(payload)


def order_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    payment = PaymentSettings.load()
    item = order.product.title if order.product_id else "Manual Payment"
    receipt = (
        f"Hello, I paid for {item} ({order.quantity_display}) for "
        f"{order.total_price:,} TZS. My order number is {order.order_number or order.pk}."
    )
    whatsapp_url = (
        f"https://wa.me/{payment.whatsapp_link_number}"
        f"?text={quote(receipt)}"
    )
    return render(
        request,
        "shop/order_success.html",
        {
            "order": order,
            "payment": payment,
            "whatsapp_url": whatsapp_url,
            "can_notify_paid": _can_notify_paid(order),
        },
    )


def order_receipt(request, pk):
    order = get_object_or_404(Order.objects.select_related("product"), pk=pk)
    pdf = build_receipt_pdf(order)
    response = HttpResponse(pdf, content_type="application/pdf")
    filename = f"receipt-{order.order_number or order.pk}.pdf"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def order_invoice(request, order_number):
    order = get_object_or_404(
        Order.objects.select_related("product"), order_number__iexact=order_number
    )
    pdf = build_invoice_pdf(order)
    disposition = "attachment" if request.GET.get("download") else "inline"
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'{disposition}; filename="invoice-{order.order_number}.pdf"'
    )
    return response


def _callback_amount(value):
    try:
        return Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, TypeError, ValueError):
        return None


def _handle_sponsorship_callback(sponsorship, data, payload):
    callback_amount = _callback_amount(data["amount"])
    if callback_amount is None or callback_amount != Decimal(
        sponsorship.amount_per_month
    ):
        logger.warning(
            "AzamPay callback amount mismatch for sponsorship %s: callback=%s expected=%s",
            sponsorship.donation_code,
            data["amount"],
            sponsorship.amount_per_month,
        )
        return JsonResponse(
            {"status": "error", "message": "Amount does not match the sponsorship."},
            status=400,
        )
    status = data["status"]
    if status == "success":
        transaction_record = (
            sponsorship.transactions.filter(status=DonationTransaction.Status.INITIATED)
            .order_by("-created_at")
            .first()
        )
        if transaction_record is None:
            return JsonResponse({"status": "ok", "message": "Already processed."})
        transaction_record.status = DonationTransaction.Status.SUCCESS
        transaction_record.transaction_id = data["transaction_id"]
        transaction_record.save(update_fields=["status", "transaction_id"])
    elif status in ("rejected", "failed", "cancelled"):
        sponsorship.transactions.filter(status=DonationTransaction.Status.INITIATED).update(
            status=DonationTransaction.Status.FAILED
        )
    return JsonResponse({"status": "ok"})


def _handle_recurring_callback(recurring, data, payload):
    callback_amount = _callback_amount(data["amount"])
    if callback_amount is None or callback_amount != Decimal(recurring.amount):
        logger.warning(
            "AzamPay callback amount mismatch for donation %s: callback=%s expected=%s",
            recurring.donation_code,
            data["amount"],
            recurring.amount,
        )
        return JsonResponse(
            {"status": "error", "message": "Amount does not match the donation."},
            status=400,
        )
    status = data["status"]
    if status == "success":
        transaction_record = (
            recurring.transactions.filter(status=DonationTransaction.Status.INITIATED)
            .order_by("-created_at")
            .first()
        )
        if transaction_record is None:
            return JsonResponse({"status": "ok", "message": "Already processed."})
        recurring.confirm_transaction(transaction_record, data["transaction_id"])
    elif status in ("rejected", "failed", "cancelled"):
        recurring.transactions.filter(status=DonationTransaction.Status.INITIATED).update(
            status=DonationTransaction.Status.FAILED
        )
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_POST
def azampay_callback(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"status": "error", "message": "Invalid JSON."}, status=400)

    data = azampay.parse_callback(payload)
    order_number = data["utility_ref"]
    status = data["status"]
    if not order_number:
        return JsonResponse({"status": "error", "message": "Missing utilityref."}, status=400)

    with transaction.atomic():
        order = (
            Order.objects.select_for_update()
            .filter(order_number=order_number)
            .first()
        )
        if order is None:
            recurring = (
                RecurringDonation.objects.select_for_update()
                .filter(donation_code=order_number)
                .first()
            )
            if recurring is None:
                sponsorship = (
                    Sponsorship.objects.select_for_update()
                    .filter(donation_code=order_number)
                    .first()
                )
                if sponsorship is not None:
                    return _handle_sponsorship_callback(sponsorship, data, payload)
                return JsonResponse(
                    {"status": "error", "message": "Order not found."}, status=404
                )
            return _handle_recurring_callback(recurring, data, payload)

        if order.payment_status == Order.PaymentStatus.PAID:
            return JsonResponse({"status": "ok", "message": "Already processed."})

        callback_amount = _callback_amount(data["amount"])
        if callback_amount is None or callback_amount != Decimal(order.total_price):
            logger.warning(
                "AzamPay callback amount mismatch for %s: callback=%s order=%s",
                order_number,
                data["amount"],
                order.total_price,
            )
            order.transactions.filter(external_id=order_number).update(
                status="amount-mismatch", payload=payload
            )
            return JsonResponse(
                {"status": "error", "message": "Amount does not match the order."},
                status=400,
            )

        transaction_record = order.transactions.filter(external_id=order_number).first()
        if status == "success" and order.is_invoice_expired:
            order.payment_status = Order.PaymentStatus.FAILED
            order.save(update_fields=["payment_status", "updated_at"])
            order.transactions.filter(external_id=order_number).update(
                status="expired", payload=payload
            )
            logger.warning("AzamPay callback for %s rejected: invoice expired.", order_number)
            return JsonResponse(
                {"status": "error", "message": "Invoice imeexpire"}, status=400
            )
        if (
            status == "success"
            and order.payment_method == Order.PaymentMethod.MOBILE_MONEY
            and (transaction_record is None or transaction_record.status != "initiated")
        ):
            logger.warning(
                "AzamPay callback for %s ignored: no initiated payment.", order_number
            )
            return JsonResponse(
                {"status": "error", "message": "No payment was initiated for this order."},
                status=400,
            )
        if transaction_record is None:
            transaction_record = PaymentTransaction.objects.create(
                order=order,
                external_id=order_number,
                amount=order.total_price,
                provider=data["provider"],
            )
        transaction_record.status = status or "unknown"
        transaction_record.reference = data["transaction_id"]
        transaction_record.payload = payload
        transaction_record.save(update_fields=["status", "reference", "payload", "updated_at"])

        if status == "success":
            order.payment_status = Order.PaymentStatus.PAID
            order.azampay_transaction_id = data["transaction_id"]
            order.paid_at = timezone.now()
            order.save(
                update_fields=[
                    "payment_status",
                    "azampay_transaction_id",
                    "paid_at",
                    "updated_at",
                ]
            )
            transaction.on_commit(lambda: send_payment_confirmation_email(order))
        elif status in ("rejected", "failed", "cancelled"):
            order.payment_status = Order.PaymentStatus.FAILED
            order.save(update_fields=["payment_status", "updated_at"])

    return JsonResponse({"status": "ok"})
