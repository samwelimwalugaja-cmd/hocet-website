import json
import logging
import os
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def send_sms(phone, message):
    """Send an SMS through the configured HTTP gateway.

    Returns True when the provider accepts the message. If no gateway is
    configured the message is skipped and logged instead of failing the
    dashboard action.
    """
    phone = (phone or "").strip()
    if not phone:
        return False

    url = os.getenv("SMS_API_URL", "").strip()
    if not url:
        logger.info("SMS gateway not configured; skipped message to %s", phone)
        return False

    token = os.getenv("SMS_API_TOKEN", "").strip()
    username = os.getenv("SMS_API_USERNAME", "").strip()
    payload = {"to": phone, "message": message}
    if username:
        payload["username"] = username

    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer {}".format(token)

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            return 200 <= response.status < 300
    except Exception:
        logger.exception("Failed to send SMS to %s", phone)
        return False
