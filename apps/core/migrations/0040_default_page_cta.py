from django.db import migrations


DEFAULT_CTA = {
    "title": "Be Part of a Child's Brighter Future.",
    "body": (
        "Your support, partnership, and commitment can help create opportunities "
        "for children who need them most. Join HOCET in making education and a "
        "better future more accessible to orphaned and vulnerable children."
    ),
    "background_color": "#0580c7",
    "text_color": "#ffffff",
    "title_color": "#ffffff",
    "gradient_enabled": False,
    "gradient_color_2": "#046ea9",
    "gradient_direction": "right",
    "button_count": 2,
    "button1_label": "Donate Now",
    "button1_url": "/get-involved/donate/",
    "button1_color": "#ffffff",
    "button1_text_color": "#0580c7",
    "button2_label": "Contact Us",
    "button2_url": "/contact/",
    "button2_color": "#ffffff",
    "button2_text_color": "#ffffff",
    "order": 0,
    "is_active": True,
}


def add_default_cta(apps, schema_editor):
    CustomPage = apps.get_model("core", "CustomPage")
    CustomPageCta = apps.get_model("core", "CustomPageCta")
    for page in CustomPage.objects.filter(is_deleted=False):
        if not CustomPageCta.objects.filter(page=page).exists():
            CustomPageCta.objects.create(page=page, **DEFAULT_CTA)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0039_section_spacing_cards"),
    ]

    operations = [
        migrations.RunPython(add_default_cta, migrations.RunPython.noop),
    ]
