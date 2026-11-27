from django.db import migrations

PROJECTS = [
    {
        "slug": "poultry-production",
        "title": "Poultry Production",
        "title_en": "Poultry Production",
        "summary": "Production of chickens using modern incubators to support school meals and generate income.",
        "summary_en": "Production of chickens using modern incubators to support school meals and generate income.",
        "description": (
            "Our students and staff manage incubator machines and raise chickens for food and sale. "
            "The project supplies eggs and meat for school meals, and surplus birds are sold to generate "
            "income that supports the school."
        ),
        "description_en": (
            "Our students and staff manage incubator machines and raise chickens for food and sale. "
            "The project supplies eggs and meat for school meals, and surplus birds are sold to generate "
            "income that supports the school."
        ),
        "status": "active",
        "target_amount": 12000000,
        "raised_amount": 4500000,
        "cover_image": "img/shop/livestock.jpg",
        "is_featured": True,
        "order": 0,
    },
    {
        "slug": "dairy-cattle-project",
        "title": "Dairy Cattle Project",
        "title_en": "Dairy Cattle Project",
        "summary": "We have 15 cows providing fresh milk for the students and local community.",
        "summary_en": "We have 15 cows providing fresh milk for the students and local community.",
        "description": (
            "HOCET currently cares for 15 dairy cows. They provide fresh milk for our students and the "
            "local community, while the project generates income that helps keep the school running."
        ),
        "description_en": (
            "HOCET currently cares for 15 dairy cows. They provide fresh milk for our students and the "
            "local community, while the project generates income that helps keep the school running."
        ),
        "status": "active",
        "target_amount": 25000000,
        "raised_amount": 11000000,
        "cover_image": "img/shop/farm.jpg",
        "is_featured": True,
        "order": 1,
    },
    {
        "slug": "construction-of-new-orphanage",
        "title": "Construction of New Orphanage",
        "title_en": "Construction of New Orphanage",
        "summary": "Building a new home for our children at Bonyokwa - Kimara, Dar es Salaam.",
        "summary_en": "Building a new home for our children at Bonyokwa - Kimara, Dar es Salaam.",
        "description": (
            "We are building a new home for our children at Bonyokwa - Kimara, Dar es Salaam. The new "
            "centre will provide safe accommodation, learning spaces and care facilities for more "
            "orphaned and vulnerable children."
        ),
        "description_en": (
            "We are building a new home for our children at Bonyokwa - Kimara, Dar es Salaam. The new "
            "centre will provide safe accommodation, learning spaces and care facilities for more "
            "orphaned and vulnerable children."
        ),
        "status": "active",
        "target_amount": 120000000,
        "raised_amount": 38000000,
        "cover_image": "img/news/sample-classrooms.jpg",
        "is_featured": True,
        "order": 2,
    },
]


def seed_named_projects(apps, schema_editor):
    Project = apps.get_model("projects", "Project")
    for data in PROJECTS:
        slug = data["slug"]
        defaults = {key: value for key, value in data.items() if key != "slug"}
        Project.objects.update_or_create(slug=slug, defaults=defaults)


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0003_donationpledge_cancelled_at_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_named_projects, migrations.RunPython.noop),
    ]
