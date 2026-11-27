from django.db import migrations

ORDER_UPDATES = {
    "poultry-production": 0,
    "dairy-cattle-project": 1,
    "construction-of-new-orphanage": 2,
    "ujenzi-wa-madarasa-mipya": 10,
    "ukarabati-wa-mabweni-ya-watoto": 11,
    "bima-za-afya-kwa-watoto-50": 12,
}


def reorder_projects(apps, schema_editor):
    Project = apps.get_model("projects", "Project")
    for slug, order in ORDER_UPDATES.items():
        Project.objects.filter(slug=slug).update(order=order)


class Migration(migrations.Migration):
    dependencies = [
        ("projects", "0004_seed_named_projects"),
    ]

    operations = [
        migrations.RunPython(reorder_projects, migrations.RunPython.noop),
    ]
