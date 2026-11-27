from django.db import migrations

FIELDS = [
    ("name", "Full Name", "Your name", "text", True, 0),
    ("email", "Email", "you@example.com", "email", True, 1),
    ("phone", "Phone Number (optional)", "+255 700 000 000", "tel", False, 2),
    ("subject", "Subject", "I have a question about...", "text", True, 3),
    ("message", "Message", "Write your message here...", "textarea", True, 4),
]


def seed(apps, schema_editor):
    ContactFormField = apps.get_model("core", "ContactFormField")
    ContactRecipient = apps.get_model("core", "ContactRecipient")
    SiteSettings = apps.get_model("core", "SiteSettings")

    for key, label, placeholder, kind, required, order in FIELDS:
        ContactFormField.objects.get_or_create(
            key=key,
            defaults={
                "label": label,
                "placeholder": placeholder,
                "field_type": kind,
                "is_required": required,
                "order": order,
                "is_active": True,
            },
        )

    ContactRecipient.objects.get_or_create(
        email="info@hocet.or.tz", defaults={"is_active": True}
    )
    site, _created = SiteSettings.objects.get_or_create(pk=1)
    if not site.contact_email:
        site.contact_email = "info@hocet.or.tz"
        site.save(update_fields=["contact_email"])


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0048_contactformfield_contactrecipient_and_more"),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
