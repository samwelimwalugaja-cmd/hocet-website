from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0043_site_text"),
    ]

    operations = [
        migrations.CreateModel(
            name="PageSectionOrder",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("page_key", models.CharField(max_length=120)),
                ("section_key", models.CharField(max_length=200)),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("is_visible", models.BooleanField(default=True)),
            ],
            options={
                "ordering": ["page_key", "order", "section_key"],
                "unique_together": {("page_key", "section_key")},
            },
        ),
    ]
