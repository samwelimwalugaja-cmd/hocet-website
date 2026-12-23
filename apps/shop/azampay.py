import logging
from decimal import Decimal, InvalidOperation

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class AzamPayError(Exception):
    """Raised when AzamPay cannot be reached or rejects a request."""


def is_configured():
    return bool(
        settings.AZAMPAY_APP_NAME
        and settings.AZAMPAY_CLIENT_ID
        and settings.AZAMPAY_CLIENT_SECRET
    )


def normalize_phone(phone):
    """Turn local numbers (07xx / +2557xx) into the 2557xxxxxxxx form AzamPay expects."""
    digits = "".join(char for char in str(phone or "") if char.isdigit())
    if digits.startswith("0"):
        digits = "255" + digits[1:]
    elif not digits.startswith("255") and len(digits) == 9:
        digits = "255" + digits
    return digits


# Tanzanian mobile prefixes grouped by the network that owns them.
# Update this map if the regulator re-assigns a range.
PROVIDER_PREFIXES = {
    "Airtel": ("068", "069", "078", "079"),
    "Mpesa": ("074", "075", "076"),
    "Tigo": ("065", "067", "071", "073", "077"),
    "Halopesa": ("061", "062"),
    "TTCL": ("063", "066"),
}

PROVIDER_LABELS = {
    "Airtel": "Airtel Money",
    "Mpesa": "M-Pesa",
    "Tigo": "Mixx by Yas (Tigo Pesa)",
    "Halopesa": "HaloPesa",
    "TTCL": "TTCL Pesa",
}


def phone_prefix(phone):
    digits = normalize_phone(phone)
    if len(digits) != 12 or not digits.startswith("255"):
        return ""
    return "0" + digits[3:5]


def provider_for_phone(phone):
    """Return the AzamPay provider code for a Tanzanian phone number."""
    prefix = phone_prefix(phone)
    if not prefix:
        return ""
    for provider, prefixes in PROVIDER_PREFIXES.items():
        if prefix in prefixes:
            return provider
    return ""


def provider_label(provider):
    return PROVIDER_LABELS.get(provider, provider)


def get_access_token():
    if not is_configured():
        raise AzamPayError("AzamPay is not configured on this server.")
    try:
        response = requests.post(
            settings.AZAMPAY_AUTH_URL,
            json={
                "appName": settings.AZAMPAY_APP_NAME,
                "clientId": settings.AZAMPAY_CLIENT_ID,
                "clientSecret": settings.AZAMPAY_CLIENT_SECRET,
            },
            timeout=settings.AZAMPAY_REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        logger.warning("AzamPay authentication failed: %s", exc)
        raise AzamPayError("Could not reach AzamPay authentication.") from exc
    except ValueError as exc:
        raise AzamPayError("AzamPay returned an invalid authentication response.") from exc

    token = data.get("accessToken") or data.get("access_token") or data.get("data", {}).get("accessToken")
    if not token:
        raise AzamPayError("AzamPay did not return an access token.")
    return token


def _amount_string(amount):
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise AzamPayError("The order amount is not valid.") from exc
    if value <= 0:
        raise AzamPayError("The order amount must be greater than zero.")
    return str(int(value))


def mno_checkout(*, amount, mobile_number, provider, external_id, account_name=""):
    """Start a mobile-money USSD push for an order. Returns the AzamPay response."""
    token = get_access_token()
    payload = {
        "accountNumber": normalize_phone(mobile_number),
        "amount": _amount_string(amount),
        "currency": settings.AZAMPAY_CURRENCY,
        "externalId": external_id,
        "provider": provider,
        "additionalProperties": {"accountName": account_name},
    }
    try:
        response = requests.post(
            settings.AZAMPAY_CHECKOUT_URL,
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
            timeout=settings.AZAMPAY_REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        logger.warning("AzamPay checkout failed for %s: %s", external_id, exc)
        raise AzamPayError("Could not reach AzamPay checkout.") from exc

    try:
        data = response.json()
    except ValueError:
        data = {"raw": response.text[:500]}

    if response.status_code >= 400 or str(data.get("success", "")).lower() == "false":
        message = (
            data.get("message")
            or data.get("error")
            or data.get("errorCode")
            or f"AzamPay returned HTTP {response.status_code}."
        )
        logger.warning("AzamPay rejected checkout for %s: %s", external_id, message)
        raise AzamPayError(str(message))

    return data


def parse_callback(payload):
    """Extract the fields we rely on from an AzamPay callback payload."""
    payload = payload or {}
    nested = payload.get("data") if isinstance(payload.get("data"), dict) else {}
    sources = (payload, nested)

    def pick(*keys):
        for key in keys:
            for source in sources:
                value = source.get(key)
                if value not in (None, ""):
                    return value
        return ""

    return {
        "utility_ref": str(pick("utilityref", "utilityRef", "externalId", "external_id")).strip(),
        "status": str(pick("transactionstatus", "transactionStatus", "status")).strip().lower(),
        "transaction_id": str(pick("transactionid", "transactionId", "reference")).strip(),
        "amount": pick("amount"),
        "provider": pick("operator", "provider"),
        "payload": payload,
    }
