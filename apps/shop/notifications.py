import logging

from django.conf import settings
from django.core.mail import send_mail

from apps.shop.sms import send_sms

logger = logging.getLogger(__name__)


def send_payment_confirmation_email(order):
    """Email the customer that a payment was confirmed. Never raises."""
    if not order.email:
        return False
    subject = f"HOCET: Payment received - {order.order_number}"
    body = (
        f"Hello {order.full_name},\n\n"
        f"Your payment for order {order.order_number} ({order.total_price:,} TZS) "
        f"has been received. Thank you for supporting HOCET.\n"
    )
    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [order.email],
            fail_silently=False,
        )
        return True
    except Exception as error:  # SMTP problems must never break a payment flow
        logger.warning(
            "Order confirmation email failed for %s: %s", order.order_number, error
        )
        return False


def send_order_confirmation_sms(order):
    """Text the customer that a payment was confirmed. Never raises."""
    message = (
        f"Hello {order.full_name}, your order {order.order_number} has been confirmed. "
        f"Thank you for choosing HOCET. Amount: TZS {order.total_price:,}."
    )
    try:
        sent = send_sms(order.phone, message)
    except Exception as error:
        logger.warning("Order SMS failed for %s: %s", order.order_number, error)
        return False
    if sent and not order.sms_sent:
        order.sms_sent = True
        order.save(update_fields=["sms_sent", "updated_at"])
    return bool(sent)


def send_delivery_status_notification(order):
    """Tell the customer about a delivery status change. Never raises."""
    status = order.get_delivery_status_display()
    message = f"Your order {order.order_number} is now {status}."
    sms_sent = False
    email_sent = False

    try:
        sms_sent = bool(send_sms(order.phone, message))
    except Exception as error:
        logger.warning("Delivery SMS failed for %s: %s", order.order_number, error)

    if order.email:
        try:
            send_mail(
                f"HOCET order update - {order.order_number}",
                (
                    f"Hello {order.full_name},\n\n"
                    f"{message}\n\n"
                    f"Order: {order.order_number}\n"
                    f"Product: {order.product.title if order.product_id else 'Manual Payment'}\n"
                    f"Amount: TZS {order.total_price:,}\n\n"
                    "You can follow the progress of your order on the HOCET website.\n\n"
                    "HOCET - Hananasif Orphanage Centre Trust Fund\n"
                ),
                settings.DEFAULT_FROM_EMAIL,
                [order.email],
                fail_silently=False,
            )
            email_sent = True
        except Exception as error:
            logger.warning(
                "Delivery email failed for %s: %s", order.order_number, error
            )
    return sms_sent, email_sent


def send_recurring_reminder(recurring):
    """Remind a monthly donor a few days before the next payment. Never raises."""
    from django.utils import timezone

    target = recurring.donation_target
    due = (
        recurring.next_payment_date.strftime("%d %b %Y")
        if recurring.next_payment_date
        else ""
    )
    amount = f"{recurring.amount:,}"
    message = (
        f"Habari {recurring.donor_name}, mchango wako wa TZS {amount} kwa {target} "
        f"unatarajiwa tarehe {due}. Tafadhali lipia ili kuendelea kusaidia."
    )
    sms_sent = False
    email_sent = False

    try:
        sms_sent = bool(send_sms(recurring.donor_phone, message))
    except Exception as error:
        logger.warning("Recurring reminder SMS failed for %s: %s", recurring.donation_code, error)

    if recurring.donor_email:
        html_message = (
            '<div style="font-family:Inter,Arial,sans-serif;max-width:560px;margin:0 auto;'
            'padding:32px;color:#1f2937">'
            '<div style="background:#0580c7;border-radius:18px;padding:24px 28px;color:#fff">'
            '<p style="margin:0;font-size:11px;letter-spacing:.14em;text-transform:uppercase;'
            'opacity:.8">HOCET Recurring Donation</p>'
            f'<h1 style="margin:8px 0 0;font-size:22px">Habari {recurring.donor_name},</h1>'
            "</div>"
            '<div style="border:1px solid #e5e7eb;border-top:0;border-radius:0 0 18px 18px;'
            'padding:24px 28px">'
            f"<p style=\"margin:0 0 14px;line-height:1.7\">Mchango wako wa kila mwezi "
            f"unatarajiwa hivi karibuni.</p>"
            '<table style="width:100%;border-collapse:collapse;font-size:14px">'
            f'<tr><td style="padding:6px 0;color:#6b7280">Kiasi</td><td style="text-align:right;'
            f'font-weight:700">TZS {amount}</td></tr>'
            f'<tr><td style="padding:6px 0;color:#6b7280">Inasaidia</td><td style="text-align:right;'
            f'font-weight:700">{target}</td></tr>'
            f'<tr><td style="padding:6px 0;color:#6b7280">Tarehe inayotarajiwa</td>'
            f'<td style="text-align:right;font-weight:700">{due}</td></tr>'
            f'<tr><td style="padding:6px 0;color:#6b7280">Donation code</td>'
            f'<td style="text-align:right;font-weight:700">{recurring.donation_code}</td></tr>'
            "</table>"
            '<p style="margin:18px 0 0;line-height:1.7">Tafadhali lipia ili kuendelea kusaidia '
            'watoto wa HOCET. Asante kwa moyo wako wa kutoa.</p>'
            '<p style="margin:18px 0 0;color:#6b7280;font-size:12px">HOCET - Hananasif '
            'Orphanage Centre Trust Fund</p>'
            "</div></div>"
        )
        try:
            send_mail(
                f"HOCET: Kumbuka mchango wako wa kila mwezi - {recurring.donation_code}",
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recurring.donor_email],
                fail_silently=False,
                html_message=html_message,
            )
            email_sent = True
        except Exception as error:
            logger.warning(
                "Recurring reminder email failed for %s: %s",
                recurring.donation_code,
                error,
            )

    if sms_sent or email_sent:
        recurring.last_reminder_at = timezone.now()
        recurring.save(update_fields=["last_reminder_at"])
    return sms_sent, email_sent


def send_full_sponsorship_approval(full_request):
    """Tell a guardian that their Full Sponsorship request was approved."""
    child_name = full_request.child_name
    message = (
        f"Ombi lako la Full Sponsorship limekubaliwa. Asante kwa kumsaidia {child_name}."
    )
    sms_sent = False
    email_sent = False

    try:
        sms_sent = bool(send_sms(full_request.sponsor_phone, message))
    except Exception as error:
        logger.warning("Full sponsorship SMS failed for %s: %s", full_request.pk, error)

    if full_request.sponsor_email:
        try:
            send_mail(
                f"HOCET: Full Sponsorship approved - {child_name}",
                (
                    f"Hello {full_request.sponsor_name},\n\n"
                    f"{message}\n\n"
                    f"Child: {child_name}\n"
                    f"Duration: {full_request.duration_label}\n"
                    f"Monthly amount: TZS {full_request.amount_per_month:,}\n\n"
                    "HOCET - Hananasif Orphanage Centre Trust Fund\n"
                ),
                settings.DEFAULT_FROM_EMAIL,
                [full_request.sponsor_email],
                fail_silently=False,
            )
            email_sent = True
        except Exception as error:
            logger.warning(
                "Full sponsorship email failed for %s: %s", full_request.pk, error
            )
    return sms_sent, email_sent


def send_sponsorship_approval_email(sponsorship):
    """Email the sponsor that Head Office approved the sponsorship."""
    if not sponsorship.sponsor_email:
        return False
    child = sponsorship.child.full_name or sponsorship.child.name
    subject = f"HOCET: Sponsorship approved - {sponsorship.donation_code}"
    body = (
        f"Hello {sponsorship.sponsor_name},\n\n"
        f"Your sponsorship request has been approved. Thank you for helping {child}.\n"
        f"Donation code: {sponsorship.donation_code}\n"
        f"Monthly amount: TZS {sponsorship.amount_per_month:,}\n\n"
        f"HOCET - Hananasif Orphanage Centre Trust Fund\n"
    )
    try:
        send_mail(
            subject, body, settings.DEFAULT_FROM_EMAIL, [sponsorship.sponsor_email], fail_silently=False
        )
        return True
    except Exception as error:
        logger.warning(
            "Sponsorship approval email failed for %s: %s",
            sponsorship.donation_code,
            error,
        )
        return False


def send_sponsorship_approval_sms(sponsorship):
    child = sponsorship.child.full_name or sponsorship.child.name
    message = (
        f"Hello {sponsorship.sponsor_name}, your sponsorship request has been approved. "
        f"Thank you for helping {child}."
    )
    try:
        return bool(send_sms(sponsorship.sponsor_phone, message))
    except Exception as error:
        logger.warning(
            "Sponsorship approval SMS failed for %s: %s",
            sponsorship.donation_code,
            error,
        )
        return False
