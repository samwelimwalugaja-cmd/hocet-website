from django.db import migrations


HOCET_BLUE = "#0580c7"


def restore_footer_colour(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    SiteSettings.objects.filter(footer_bg_color="#02263c").update(
        footer_bg_color=HOCET_BLUE
    )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0040_default_page_cta"),
    ]

    operations = [
        migrations.RunPython(restore_footer_colour, migrations.RunPython.noop),
    ]
