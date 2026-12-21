from django.db import migrations

SOCIAL_LINKS = [
    {
        "platform": "youtube",
        "url": "https://www.youtube.com/@HananasifOrphanageCentre",
        "icon_class": "youtube",
        "order": 1,
    },
    {
        "platform": "facebook",
        "url": "https://www.facebook.com/profile.php?id=100010038127166",
        "icon_class": "facebook",
        "order": 2,
    },
    {
        "platform": "instagram",
        "url": "https://www.instagram.com/hocet_tanzania?knvt=ZGFna24zZmhsYmJl",
        "icon_class": "instagram",
        "order": 3,
    },
    {
        "platform": "tiktok",
        "url": "https://www.tiktok.com/@hocet_tanzania2?_r=1&_t=ZS-9CPxAhfyCy0",
        "icon_class": "tiktok",
        "order": 4,
    },
]


def seed_social_links(apps, schema_editor):
    SocialMediaLink = apps.get_model("core", "SocialMediaLink")
    for link in SOCIAL_LINKS:
        SocialMediaLink.objects.update_or_create(
            platform=link["platform"],
            defaults={**link, "is_active": True},
        )


def unseed_social_links(apps, schema_editor):
    SocialMediaLink = apps.get_model("core", "SocialMediaLink")
    SocialMediaLink.objects.filter(
        platform__in=[link["platform"] for link in SOCIAL_LINKS]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0064_social_media_link"),
    ]

    operations = [
        migrations.RunPython(seed_social_links, unseed_social_links),
    ]
