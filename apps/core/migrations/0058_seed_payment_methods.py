from django.db import migrations

PAYMENT_METHODS = [
    {
        "name": "Airtel Money",
        "account_number": "13626580",
        "account_name": "HOCET Secondary School",
        "category": "school",
        "logo_static": "images/payments/airtel.svg",
        "order": 1,
    },
    {
        "name": "NMB Bank",
        "account_number": "22810045930",
        "account_name": "HOCET Secondary School",
        "category": "school",
        "logo_static": "images/payments/nmb.png",
        "order": 2,
    },
    {
        "name": "CRDB Bank",
        "account_number": "01J1021421501",
        "account_name": "HANANASIF ORPHANAGE CENTRE TRUST FUND",
        "category": "head_office",
        "logo_static": "images/payments/crdb.png",
        "order": 1,
    },
    {
        "name": "YAS (Mix by YAS)",
        "account_number": "0673292994",
        "account_name": "HANANASIF ORPHANAGE CENTRE TRUST FUND",
        "category": "head_office",
        "logo_static": "images/payments/mixx-by-yas.png",
        "order": 2,
    },
    {
        "name": "Vodacom (M-Pesa)",
        "account_number": "0762292994",
        "account_name": "HANANASIF ORPHANAGE CENTRE TRUST FUND",
        "category": "head_office",
        "logo_static": "images/payments/mpesa.svg",
        "order": 3,
    },
]


def seed_payment_methods(apps, schema_editor):
    PaymentMethod = apps.get_model("core", "PaymentMethod")
    for method in PAYMENT_METHODS:
        PaymentMethod.objects.update_or_create(
            account_number=method["account_number"],
            defaults={**method, "is_active": True},
        )


def unseed_payment_methods(apps, schema_editor):
    PaymentMethod = apps.get_model("core", "PaymentMethod")
    PaymentMethod.objects.filter(
        account_number__in=[method["account_number"] for method in PAYMENT_METHODS]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0057_payment_method"),
    ]

    operations = [
        migrations.RunPython(seed_payment_methods, unseed_payment_methods),
    ]
