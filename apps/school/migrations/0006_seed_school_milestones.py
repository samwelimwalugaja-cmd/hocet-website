from django.db import migrations

MILESTONES = [
    (
        "2007",
        "HOCET Secondary School is founded",
        "HOCET Secondary School was co-founded by HOCET and Kujali International, opening its doors to orphaned and vulnerable children in Shungubweni.",
        "img/news/sample-history.jpg",
        0,
    ),
    (
        "2010",
        "First classrooms and boarding",
        "The school expanded with its first permanent classrooms and boarding facilities, giving students a safe place to live and learn.",
        "img/news/sample-classrooms.jpg",
        1,
    ),
    (
        "2015",
        "Science laboratory opens",
        "A science laboratory was introduced to strengthen practical learning in biology, chemistry and physics.",
        "img/hero/hero-2.jpg",
        2,
    ),
    (
        "2020",
        "First Form Four graduation",
        "The school celebrated its first Form Four graduation, marking a major step for its students and the HOCET community.",
        "img/news/sample-graduation.jpg",
        3,
    ),
]


def seed(apps, schema_editor):
    SchoolMilestone = apps.get_model("school", "SchoolMilestone")
    for year, title, description, image, order in MILESTONES:
        if SchoolMilestone.objects.filter(year=year, title=title).exists():
            continue
        SchoolMilestone.objects.create(
            year=year,
            title=title,
            description=description,
            image=image,
            order=order,
            is_active=True,
        )


def unseed(apps, schema_editor):
    SchoolMilestone = apps.get_model("school", "SchoolMilestone")
    for year, title, _description, _image, _order in MILESTONES:
        SchoolMilestone.objects.filter(year=year, title=title).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("school", "0005_schoolmilestone"),
    ]

    operations = [migrations.RunPython(seed, unseed)]
