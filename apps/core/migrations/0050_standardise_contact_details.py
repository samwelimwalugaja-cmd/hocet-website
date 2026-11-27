from django.core.cache import cache
from django.db import migrations

PHONE = "+255 784 396 560"
EMAIL = "info@hocet.or.tz"


def standardise(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    HomeText = apps.get_model("core", "HomeText")

    site = SiteSettings.objects.filter(pk=1).first()
    if site is not None:
        site.phone = PHONE
        site.email = EMAIL
        site.contact_email = EMAIL
        site.save(update_fields=["phone", "email", "contact_email"])

    values = {
        "contact_phone": PHONE,
        "contact_phone_href": "tel:+255784396560",
        "contact_email": EMAIL,
        "contact_email_href": f"mailto:{EMAIL}",
        "payment_whatsapp_url": "https://wa.me/255784396560",
    }
    for key, value in values.items():
        HomeText.objects.filter(key=key).update(value=value, value_en=value)

    cache.delete_many(["hocet_homepage_content:texts", "hocet_site_settings"])


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0049_seed_contact_form"),
    ]

    operations = [
        migrations.RunPython(standardise, migrations.RunPython.noop),
    ]
