from django.db import migrations

SEED = [
    ("Watoto wa HOCET wakiwa pamoja", "HOCET children together"),
    ("Watoto wakicheza nje ya shule", "Children playing outside the school"),
    ("Wanafunzi katika shughuli za kituo", "Students taking part in centre activities"),
    ("Mwalimu na wanafunzi darasani", "A teacher with students in class"),
]


def seed_hero_slides(apps, schema_editor):
    HeroSlide = apps.get_model("core", "HeroSlide")
    for index, (sw, en) in enumerate(SEED, start=1):
        HeroSlide.objects.get_or_create(
            order=index,
            defaults={
                "image": f"img/hero/hero-{index}.jpg",
                "alt_text": f"{sw} / {en}",
                "is_active": True,
            },
        )


def unseed_hero_slides(apps, schema_editor):
    HeroSlide = apps.get_model("core", "HeroSlide")
    HeroSlide.objects.filter(image__startswith="img/hero/hero-").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0004_heroslide"),
    ]

    operations = [
        migrations.RunPython(seed_hero_slides, unseed_hero_slides),
    ]
