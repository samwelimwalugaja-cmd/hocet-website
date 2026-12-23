from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.shop.models import RecurringDonation
from apps.shop.notifications import send_recurring_reminder


class Command(BaseCommand):
    help = (
        "Send SMS and email reminders to monthly donors whose next payment is "
        "due within 5 days. Run daily with cron, for example: 0 8 * * *"
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=5,
            help="How many days before the payment date to send the reminder.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show who would be reminded without sending anything.",
        )

    def handle(self, *args, **options):
        days = options["days"]
        dry_run = options["dry_run"]
        today = timezone.localdate()
        cutoff = today + timedelta(days=days)
        recently_reminded = timezone.now() - timedelta(days=days)

        donations = (
            RecurringDonation.objects.filter(
                status=RecurringDonation.Status.ACTIVE,
                next_payment_date__gte=today,
                next_payment_date__lte=cutoff,
            )
            .exclude(last_reminder_at__gte=recently_reminded)
            .select_related("child")
            .order_by("next_payment_date", "pk")
        )

        if dry_run:
            self.stdout.write(
                f"{donations.count()} recurring donation(s) due within {days} days."
            )
            for donation in donations:
                self.stdout.write(
                    f" - {donation.donation_code} | {donation.donor_name} | "
                    f"{donation.next_payment_date} | {donation.donation_target}"
                )
            return

        sent = 0
        skipped = 0
        for donation in donations:
            sms_sent, email_sent = send_recurring_reminder(donation)
            if sms_sent or email_sent:
                sent += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Reminder sent for {donation.donation_code} "
                        f"(SMS: {'yes' if sms_sent else 'no'}, "
                        f"email: {'yes' if email_sent else 'no'})"
                    )
                )
            else:
                skipped += 1
                self.stdout.write(
                    self.style.WARNING(
                        f"No reminder delivered for {donation.donation_code} "
                        "(check SMS and email settings)."
                    )
                )
        self.stdout.write(
            self.style.SUCCESS(f"Done. Sent: {sent}, not delivered: {skipped}.")
        )
