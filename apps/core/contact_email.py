import inspect
import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage, get_connection, send_mail

from .forms import CONTACT_CORE_KEYS
from .models import ContactFormField, ContactRecipient, SiteSettings

logger = logging.getLogger(__name__)

SHARE_DOMAIN = "@hocet.or.tz"
REPLY_TO_SUPPORTED = "reply_to" in inspect.signature(send_mail).parameters


def contact_recipients():
    """Return the addresses that should receive a website contact message."""
    site = SiteSettings.load()
    recipients = []
    primary = (site.contact_email or site.email or "").strip()
    if primary:
        recipients.append(primary)

    if site.contact_share_all:
        addresses = list(
            ContactRecipient.objects.filter(is_active=True).values_list(
                "email", flat=True
            )
        )
        user_model = get_user_model()
        addresses += list(
            user_model.objects.filter(
                is_active=True, email__iendswith=SHARE_DOMAIN
            )
            .exclude(email="")
            .values_list("email", flat=True)
        )
        seen = {address.lower() for address in recipients}
        for address in addresses:
            address = (address or "").strip()
            if address and address.lower() not in seen:
                recipients.append(address)
                seen.add(address.lower())
    return recipients


def _field_labels():
    labels = dict(ContactFormField.all_objects.values_list("key", "label"))
    defaults = {
        "name": "Full Name",
        "email": "Email",
        "phone": "Phone Number",
        "subject": "Subject",
        "message": "Message",
    }
    for key, label in defaults.items():
        labels.setdefault(key, label)
    return labels


def _deliver(subject, body, from_email=None, recipient_list=None, reply_to=None):
    from_email = from_email or settings.DEFAULT_FROM_EMAIL
    recipients = list(recipient_list or contact_recipients())
    contact_email = getattr(settings, "CONTACT_EMAIL", "")
    if contact_email and contact_email not in recipients:
        recipients.append(contact_email)
    if not recipients:
        return 0, "No recipient email address has been configured yet."
    try:
        if REPLY_TO_SUPPORTED:
            sent = send_mail(
                subject=subject,
                message=body,
                from_email=from_email,
                recipient_list=recipients,
                reply_to=reply_to or None,
                fail_silently=False,
                auth_user=settings.EMAIL_HOST_USER,
                auth_password=settings.EMAIL_HOST_PASSWORD,
            )
        else:
            connection = get_connection(
                username=settings.EMAIL_HOST_USER,
                password=settings.EMAIL_HOST_PASSWORD,
                fail_silently=False,
            )
            email = EmailMessage(
                subject,
                body,
                from_email,
                recipients,
                reply_to=reply_to or None,
                connection=connection,
            )
            sent = email.send(fail_silently=False)
    except Exception as e:
        print(f"KOSA LA BARUA PEPE: {e}")
        logger.warning("Contact email delivery failed: %s", e)
        return 0, str(e)
    return sent, None


def send_contact_email(message, from_email=None, recipient_list=None, reply_to=None):
    """Email a saved contact message to the configured recipients."""
    labels = _field_labels()
    lines = ["A new message was submitted on the HOCET website.", ""]
    for key in CONTACT_CORE_KEYS:
        value = getattr(message, key, "") or ""
        if value:
            lines.append(f"{labels.get(key, key)}: {value}")
    for key, value in (message.extra or {}).items():
        if value:
            lines.append(f"{labels.get(key, key.replace('_', ' ').title())}: {value}")

    if isinstance(reply_to, (list, tuple)):
        addresses = list(reply_to)
    else:
        addresses = [reply_to or getattr(message, "email", "")]
    addresses = [str(item) for item in addresses if item]
    sent, error = _deliver(
        f"Website contact: {message.subject or 'New message'}",
        "\n".join(lines),
        from_email=from_email,
        recipient_list=recipient_list,
        reply_to=addresses,
    )
    if error:
        logger.warning("Contact message %s was not emailed: %s", message.pk, error)
    return sent


def send_test_email():
    """Send a test message so staff can confirm their email setup works."""
    return _deliver(
        "HOCET website contact form — test message",
        "This is a test message sent from the HOCET staff portal.\n\n"
        "If you received it, contact form delivery is working correctly.",
    )
