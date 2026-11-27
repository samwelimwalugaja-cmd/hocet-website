from django.db import migrations

SEED = [
    ("payment.visa", "VISA", "Payments", "Card network label"),
    ("payment.amex", "AMEX", "Payments", "Card network label"),
    ("payment.paypal", "PayPal", "Payments", "Payment provider heading"),
    ("payment.card_placeholder", "0000 0000 0000 0000", "Payments", "Card number placeholder"),
    ("payment.year_placeholder", "YYYY", "Payments", "Card expiry year placeholder"),
    ("payment.cvv_label", "CVV", "Payments", "Card security code label"),
    ("payment.cvv_placeholder", "123", "Payments", "Card security code placeholder"),
    ("payment.email_placeholder", "name@example.com", "Payments", "PayPal email placeholder"),
]


def seed(apps, schema_editor):
    SiteText = apps.get_model("core", "SiteText")
    for key, value, group, note in SEED:
        SiteText.objects.get_or_create(
            key=key,
            defaults={"sw": value, "en": value, "group": group, "note": note},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0045_seed_site_text"),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
