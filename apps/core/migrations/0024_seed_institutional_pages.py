from django.db import migrations


LEADERS = [
    ("Leader Name Placeholder", "Role Placeholder", 0),
    ("Leader Name Placeholder", "Role Placeholder", 1),
    ("Leader Name Placeholder", "Role Placeholder", 2),
    ("Leader Name Placeholder", "Role Placeholder", 3),
]

TRUSTEES = [
    ("Trustee Name Placeholder", "Role Placeholder", 0),
    ("Trustee Name Placeholder", "Role Placeholder", 1),
    ("Trustee Name Placeholder", "Role Placeholder", 2),
    ("Trustee Name Placeholder", "Role Placeholder", 3),
]

LEGAL_DOCUMENTS = [
    ("Trusteeship Registration", 0),
    ("TIN Certificate", 1),
    ("School Registration", 2),
    ("NECTA Centre Record", 3),
]

IMPACT_STATS = [
    ("Children Supported", "users", 10),
    ("Years of Service", "calendar", 11),
    ("Education Initiatives", "graduation", 12),
    ("Community Initiatives", "hands", 13),
]

STORIES = [
    (
        "A Journey Through Education",
        "education",
        "A HOCET learner discovers new possibilities through education and steady support.",
        True,
    ),
    (
        "Leading by Example",
        "leadership",
        "A young person grows into a confident leader within the HOCET community.",
        False,
    ),
    (
        "Skills for Life",
        "skills",
        "Practical skills open the door to greater independence and opportunity.",
        False,
    ),
    (
        "A Community Comes Together",
        "community",
        "Families and neighbours work together to support children at HOCET.",
        False,
    ),
]


def seed_content(apps, schema_editor):
    PurposePage = apps.get_model("core", "PurposePage")
    Leader = apps.get_model("core", "Leader")
    Trustee = apps.get_model("core", "Trustee")
    LegalDocument = apps.get_model("core", "LegalDocument")
    SafeguardingPolicy = apps.get_model("core", "SafeguardingPolicy")
    ImpactStat = apps.get_model("core", "ImpactStat")
    SuccessStory = apps.get_model("core", "SuccessStory")

    PurposePage.objects.get_or_create(pk=1)

    if not Leader.objects.exists():
        for index, (name, role, order) in enumerate(LEADERS):
            Leader.objects.create(
                name=f"{name} {index + 1}",
                role=role,
                bio="Placeholder profile. Replace with verified details through the dashboard.",
                order=order,
            )

    if not Trustee.objects.exists():
        for index, (name, role, order) in enumerate(TRUSTEES):
            Trustee.objects.create(
                name=f"{name} {index + 1}",
                role=role,
                bio="Placeholder profile. Replace with verified details through the dashboard.",
                order=order,
            )

    for name, order in LEGAL_DOCUMENTS:
        LegalDocument.objects.get_or_create(name=name, defaults={"order": order})

    SafeguardingPolicy.objects.get_or_create(
        title="HOCET Safeguarding Policy", defaults={"is_active": True}
    )

    for label, icon, order in IMPACT_STATS:
        ImpactStat.objects.get_or_create(
            label=label,
            defaults={
                "label_en": label,
                "value": "—",
                "description": "Figure to be confirmed by HOCET staff.",
                "description_en": "Figure to be confirmed by HOCET staff.",
                "icon": icon,
                "order": order,
                "is_active": True,
            },
        )

    for title, category, summary, featured in STORIES:
        SuccessStory.objects.get_or_create(
            title=title,
            defaults={
                "category": category,
                "summary": summary,
                "content": (
                    "Sample story content. Replace with the verified story through "
                    "the dashboard before publication."
                ),
                "status": "published",
                "is_featured": featured,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0023_leader_legaldocument_partnershipinquiry_purposepage_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_content, migrations.RunPython.noop),
    ]
