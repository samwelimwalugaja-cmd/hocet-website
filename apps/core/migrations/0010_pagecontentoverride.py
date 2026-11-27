from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0009_seed_sitewide_content"),
    ]

    operations = [
        migrations.CreateModel(
            name="PageContentOverride",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("page_key", models.CharField(max_length=120)),
                ("path", models.CharField(max_length=200)),
                (
                    "kind",
                    models.CharField(
                        choices=[("text", "Text"), ("image", "Image")],
                        default="text",
                        max_length=10,
                    ),
                ),
                ("value", models.TextField(blank=True)),
                ("image", models.ImageField(blank=True, upload_to="pages/")),
                ("image_alt", models.CharField(blank=True, max_length=220)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["page_key", "path"],
            },
        ),
        migrations.AlterUniqueTogether(
            name="pagecontentoverride",
            unique_together={("page_key", "path")},
        ),
    ]
