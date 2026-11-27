from django.db import migrations


PLACEHOLDER_LABELS = (
    "Children Supported",
    "Years of Service",
    "Education Initiatives",
    "Community Initiatives",
)

ORIGINAL_STATS = {
    "Watoto Waliosaidiwa": "Children Supported",
    "Wanafunzi Walioelimishwa": "Years of Service",
    "Miradi Imekamilika": "Education Initiatives",
}

ICONS = {
    "Children Supported": "users",
    "Years of Service": "calendar",
    "Education Initiatives": "graduation",
}


def normalise_impact_stats(apps, schema_editor):
    ImpactStat = apps.get_model("core", "ImpactStat")

    ImpactStat.objects.filter(label__in=PLACEHOLDER_LABELS).delete()

    for old_label, english_label in ORIGINAL_STATS.items():
        ImpactStat.objects.filter(label=old_label).update(
            label_en=english_label,
            value="—",
            description="Figure to be confirmed by HOCET staff.",
            description_en="Figure to be confirmed by HOCET staff.",
            icon=ICONS[english_label],
            is_active=True,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0024_seed_institutional_pages"),
    ]

    operations = [
        migrations.RunPython(normalise_impact_stats, migrations.RunPython.noop),
    ]
