import logging

from . import azampay
from .models import DonationTransaction, Order, Sponsorship

logger = logging.getLogger(__name__)


def create_sponsorship(form, child):
    """Create a sponsorship request and start its first payment when possible."""
    data = form.cleaned_data
    sponsorship = Sponsorship.objects.create(
        child=child,
        sponsor_name=data["sponsor_name"],
        sponsor_email=data["sponsor_email"],
        sponsor_phone=data["sponsor_phone"],
        sponsor_address=data.get("sponsor_address", ""),
        sponsor_relationship=data["sponsor_relationship"],
        sponsorship_type=data["sponsorship_type"],
        duration=data["duration"],
        duration_years=data.get("duration_years"),
        amount_per_month=data["amount_per_month"],
        payment_method=data["payment_method"],
        status=Sponsorship.Status.PENDING_APPROVAL,
    )

    transaction_record = DonationTransaction.objects.create(
        sponsorship=sponsorship,
        amount=sponsorship.amount_per_month,
        payment_method=sponsorship.payment_method,
        status=DonationTransaction.Status.PENDING,
    )

    if (
        sponsorship.payment_method == Order.PaymentMethod.MOBILE_MONEY
        and azampay.is_configured()
    ):
        try:
            response = azampay.mno_checkout(
                amount=sponsorship.amount_per_month,
                mobile_number=sponsorship.sponsor_phone,
                provider=azampay.provider_for_phone(sponsorship.sponsor_phone),
                external_id=sponsorship.donation_code,
                account_name=sponsorship.sponsor_name,
            )
        except azampay.AzamPayError as error:
            logger.warning(
                "Sponsorship checkout failed for %s: %s",
                sponsorship.donation_code,
                error,
            )
            transaction_record.status = DonationTransaction.Status.FAILED
            transaction_record.save(update_fields=["status"])
        else:
            transaction_record.status = DonationTransaction.Status.INITIATED
            transaction_record.transaction_id = str(
                response.get("transactionId") or response.get("reference") or ""
            )
            transaction_record.save(update_fields=["status", "transaction_id"])

    return sponsorship
