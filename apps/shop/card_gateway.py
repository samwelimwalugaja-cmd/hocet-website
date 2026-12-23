import logging

import requests
from django.conf import settings

from .models import CardPayment

logger = logging.getLogger(__name__)


class CardGatewayError(Exception):
    """Raised when the card gateway is missing or rejects a payment."""


def is_configured():
    return bool(getattr(settings, "CRDB_PAYMENT_API_URL", ""))


def charge_card(*, amount, card_number, expiry_month, expiry_year, cvv, holder, reference):
    """Send a card charge to the configured gateway.

    The card number is only kept in memory for this request - it is never
    logged or stored.
    """
    url = getattr(settings, "CRDB_PAYMENT_API_URL", "")
    if not url:
        raise CardGatewayError(
            "Card payment is coming soon. Please use Mobile Money or Bank Transfer for now."
        )
    payload = {
        "amount": str(int(amount)),
        "currency": "TZS",
        "reference": reference,
        "card": {
            "number": card_number,
            "expiry_month": f"{expiry_month:02d}",
            "expiry_year": expiry_year,
            "cvv": cvv,
            "holder": holder,
        },
    }
    headers = {"Content-Type": "application/json"}
    api_key = getattr(settings, "CRDB_PAYMENT_API_KEY", "")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
    except requests.RequestException as error:
        logger.warning("Card gateway request failed for %s: %s", reference, error)
        raise CardGatewayError("Could not reach the card payment gateway.") from error

    try:
        data = response.json()
    except ValueError:
        data = {}
    if response.status_code >= 400 or str(data.get("status", "")).lower() in ("failed", "error"):
        message = data.get("message") or f"Card gateway returned HTTP {response.status_code}."
        logger.warning("Card gateway rejected %s: %s", reference, message)
        raise CardGatewayError(str(message))
    return data


def process_card_payment(card_payment, card_form):
    """Try to charge a CardPayment. Returns (success, message)."""
    if not is_configured():
        return (
            False,
            "Card payment is coming soon. Please use Mobile Money or Bank Transfer for now.",
        )
    reference = (
        card_payment.order.order_number
        if card_payment.order_id
        else f"DONATION-{card_payment.donation_id}"
    )
    try:
        data = charge_card(
            amount=card_payment.amount,
            card_number=card_form.cleaned_data["card_number"],
            expiry_month=card_form.expiry_month,
            expiry_year=card_form.expiry_year,
            cvv=card_form.cleaned_data["cvv"],
            holder=card_payment.card_holder_name,
            reference=reference,
        )
    except CardGatewayError as error:
        card_payment.status = "failed"
        card_payment.save(update_fields=["status"])
        return False, str(error)

    card_payment.status = "success"
    card_payment.transaction_id = str(
        data.get("transaction_id") or data.get("reference") or ""
    )
    card_payment.save(update_fields=["status", "transaction_id"])
    return True, "Card payment received."


def create_card_payment(card_form, *, order=None, donation=None, amount=0):
    """Store the safe card details (last 4 only) and try to charge them."""
    card_payment = CardPayment.objects.create(
        order=order,
        donation=donation,
        last4=card_form.last4,
        card_holder_name=card_form.cleaned_data["card_holder_name"],
        expiry_month=card_form.expiry_month,
        expiry_year=card_form.expiry_year,
        amount=amount,
        status=CardPayment.Status.PENDING,
    )
    paid, message = process_card_payment(card_payment, card_form)
    return card_payment, paid, message
