from django.db import migrations


ANA_CONTENT = """Ana was one of the children supported by HOCET during her younger years. Through care, education and steady encouragement, she was able to discover her abilities and build confidence in her own future.

Today, Ana lives in the United States of America. She manages her own life independently and continues to carry the values of determination and self-reliance that were nurtured during her time with HOCET.

Her journey reflects what can happen when a child is given a safe environment, the chance to learn and the support to grow into an independent adult."""


def add_ana_story(apps, schema_editor):
    SuccessStory = apps.get_model("core", "SuccessStory")

    SuccessStory.objects.filter(is_featured=True).update(is_featured=False)
    SuccessStory.objects.update_or_create(
        title="Ana's Journey to Independence",
        defaults={
            "category": "education",
            "summary": (
                "Raised and supported by HOCET, Ana now lives in the United "
                "States and is building an independent life of her own."
            ),
            "content": ANA_CONTENT,
            "status": "published",
            "is_featured": True,
        },
    )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0025_normalise_impact_stats"),
    ]

    operations = [
        migrations.RunPython(add_ana_story, migrations.RunPython.noop),
    ]
