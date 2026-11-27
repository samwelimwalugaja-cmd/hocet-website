from django.core.cache import cache
from django.db import migrations

HERO_UPDATES = {
    "hero_heading_top": "Empowering Vulnerable Children.",
    "hero_heading_highlight": "",
    "hero_heading_bottom": "",
    "hero_intro": (
        "At HOCET, we believe every child deserves to learn, grow, and build a "
        "brighter future through education, care, and community support."
    ),
}


def update_hero_copy(apps, schema_editor):
    HomeText = apps.get_model("core", "HomeText")
    for key, value in HERO_UPDATES.items():
        HomeText.objects.filter(key=key).update(value=value, value_en=value)
    for suffix in ("texts",):
        try:
            cache.delete("hocet_homepage_content:" + suffix)
        except Exception:
            pass


def reverse_hero_copy(apps, schema_editor):
    HomeText = apps.get_model("core", "HomeText")
    for key, value in {
        "hero_heading_top": "Empowering Vulnerable Children Through",
        "hero_heading_highlight": "Education, Care and Opportunity.",
        "hero_heading_bottom": "",
        "hero_intro": (
            "At Hananasif Orphanage Centre Trust Fund (HOCET), we believe every "
            "child deserves an opportunity to learn, grow, and build a brighter "
            "future. Through education, care, and community support, we are "
            "committed to helping orphaned and vulnerable children become "
            "confident, responsible, and productive members of society."
        ),
    }.items():
        HomeText.objects.filter(key=key).update(value=value, value_en=value)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0028_seed_program_pages"),
    ]

    operations = [
        migrations.RunPython(update_hero_copy, reverse_hero_copy),
    ]
