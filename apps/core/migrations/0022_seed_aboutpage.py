from django.db import migrations


CORE_VALUES = [
    (
        "Empathy & Care",
        "We listen, understand and respond to each child with compassion and "
        "genuine concern for their well-being.",
        "heart",
    ),
    (
        "Integrity",
        "We act honestly and transparently, keeping the trust placed in us by "
        "children, families and supporters.",
        "shield",
    ),
    (
        "Independent Thinking",
        "We encourage children to question, explore and form their own informed "
        "judgments.",
        "lightbulb",
    ),
    (
        "Respect & Humility",
        "We value every child's dignity and approach our work with patience and "
        "respect.",
        "users",
    ),
    (
        "Responsibility",
        "We take ownership of our actions and help young people grow into "
        "responsible, self-reliant adults.",
        "hands",
    ),
]

APPROACHES = [
    (
        "Education",
        "Quality learning is at the heart of our work, giving children the "
        "knowledge and skills to shape their future.",
        "graduation",
    ),
    (
        "Guidance & Development",
        "Consistent mentoring and encouragement help each child discover and "
        "develop their abilities.",
        "lightbulb",
    ),
    (
        "Character Building",
        "We nurture honesty, discipline and respect so young people grow into "
        "responsible members of society.",
        "shield",
    ),
    (
        "Opportunity & Support",
        "We connect children and young people with the care and opportunities "
        "they need to thrive.",
        "hands",
    ),
]


def seed_about_page(apps, schema_editor):
    AboutPage = apps.get_model("core", "AboutPage")
    AboutCoreValue = apps.get_model("core", "AboutCoreValue")
    AboutApproach = apps.get_model("core", "AboutApproach")

    page, _created = AboutPage.objects.get_or_create(pk=1)

    for index, (title, body, icon) in enumerate(CORE_VALUES):
        AboutCoreValue.objects.get_or_create(
            page=page,
            title=title,
            defaults={"body": body, "icon": icon, "order": index},
        )

    for index, (title, body, icon) in enumerate(APPROACHES):
        AboutApproach.objects.get_or_create(
            page=page,
            title=title,
            defaults={"body": body, "icon": icon, "order": index},
        )


def unseed_about_page(apps, schema_editor):
    AboutPage = apps.get_model("core", "AboutPage")
    AboutPage.objects.filter(pk=1).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0021_aboutpage_aboutcorevalue_aboutapproach"),
    ]

    operations = [
        migrations.RunPython(seed_about_page, unseed_about_page),
    ]
