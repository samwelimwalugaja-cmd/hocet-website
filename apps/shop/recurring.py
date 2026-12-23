import logging

from django.utils import timezone

from . import azampay
from .models import DonationTransaction, Order

logger = logging.getLogger(__name__)


def create_recurring_donation(form):
    """Save a recurring donation and start the first payment where possible."""
    recurring = form.save(commit=False)
    recurring.start_date = timezone.localdate()
    recurring.next_payment_date = None  # filled by RecurringDonation.save()
    recurring.save()

    transaction_record = DonationTransaction.objects.create(
        recurring_donation=recurring,
        amount=recurring.amount,
        payment_method=recurring.payment_method,
        status=DonationTransaction.Status.PENDING,
    )

    if (
        recurring.payment_method == Order.PaymentMethod.MOBILE_MONEY
        and azampay.is_configured()
    ):
        try:
            response = azampay.mno_checkout(
                amount=recurring.amount,
                mobile_number=recurring.donor_phone,
                provider=azampay.provider_for_phone(recurring.donor_phone),
                external_id=recurring.donation_code,
                account_name=recurring.donor_name,
            )
        except azampay.AzamPayError as error:
            logger.warning(
                "Recurring donation checkout failed for %s: %s",
                recurring.donation_code,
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

    return recurring
