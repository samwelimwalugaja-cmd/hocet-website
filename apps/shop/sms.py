import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

SAKURA_SMS_URL = "https://sakurasms.com/api/v1/messages"


def sakura_url(test=None):
    """Return the Sakura endpoint, adding ?test=true when testing."""
    url = getattr(settings, "SAKURA_SMS_URL", SAKURA_SMS_URL) or SAKURA_SMS_URL
    if test is None:
        test = bool(getattr(settings, "SAKURA_SMS_TEST_MODE", False))
    if test:
        url += ("&" if "?" in url else "?") + "test=true"
    return url


def send_sms(phone, message, test=None):
    """Send an SMS through Sakura SMS. Returns True only on HTTP 201."""
    phone = (phone or "").strip()
    if not phone:
        return False
    api_key = getattr(settings, "SAKURA_SMS_API_KEY", "")
    if not api_key:
        logger.info("Sakura SMS is not configured; skipped message to %s", phone)
        return False

    payload = {
        "to": phone,
        "sender": getattr(settings, "SAKURA_SMS_SENDER", "HOCET") or "HOCET",
        "message": message,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    url = sakura_url(test)

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
    except requests.RequestException as error:
        logger.warning("Sakura SMS request failed for %s: %s", phone, error)
        return False

    if response.status_code == 201:
        return True
    if response.status_code == 402:
        logger.warning("Sakura SMS: insufficient credits for %s", phone)
    elif response.status_code == 422:
        logger.warning("Sakura SMS: missing or invalid field - %s", response.text[:300])
    else:
        logger.warning(
            "Sakura SMS failed for %s with HTTP %s - %s",
            phone,
            response.status_code,
            response.text[:300],
        )
    return False
