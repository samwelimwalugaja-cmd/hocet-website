from django.db import migrations

from apps.core.home_content import IMAGE_SEED, TEXT_SEED, VALUE_SEED


def seed_missing_content(apps, schema_editor):
    HomeText = apps.get_model("core", "HomeText")
    HomeImage = apps.get_model("core", "HomeImage")
    HomeValue = apps.get_model("core", "HomeValue")

    for key, section, label, sw, en, _kind in TEXT_SEED:
        HomeText.objects.get_or_create(
            key=key,
            defaults={"section": section, "label": label, "value": sw, "value_en": en},
        )

    for key, section, label, default, alt_sw, alt_en in IMAGE_SEED:
        HomeImage.objects.get_or_create(
            key=key,
            defaults={
                "section": section,
                "label": label,
                "alt": alt_sw,
                "alt_en": alt_en,
            },
        )

    for index, item in enumerate(VALUE_SEED, start=1):
        HomeValue.objects.get_or_create(
            pk=index,
            defaults={
                "icon": item["icon"],
                "title": item["title"],
                "title_en": item["title"],
                "body": item["body"],
                "body_en": item["body"],
                "order": index,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("core", "0008_seed_homepage_content")]

    operations = [migrations.RunPython(seed_missing_content, migrations.RunPython.noop)]
