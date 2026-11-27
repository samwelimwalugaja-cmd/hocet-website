from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0046_seed_payment_text"),
    ]

    operations = [
        migrations.CreateModel(
            name="PageExtraSection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("page_key", models.CharField(max_length=120)),
                ("heading", models.CharField(max_length=200)),
                ("paragraphs", models.TextField(blank=True)),
                ("image", models.CharField(blank=True, max_length=300)),
                ("image_alt", models.CharField(blank=True, max_length=220)),
                ("order", models.PositiveSmallIntegerField(default=0)),
                ("is_visible", models.BooleanField(default=True)),
            ],
            options={
                "verbose_name": "page section",
                "verbose_name_plural": "page sections",
                "ordering": ["page_key", "order", "pk"],
            },
        ),
        migrations.CreateModel(
            name="PageVisibility",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("page_key", models.CharField(max_length=120, unique=True)),
            ],
            options={
                "verbose_name": "page visibility",
                "verbose_name_plural": "page visibility",
            },
        ),
        migrations.AddField(
            model_name="sitetext",
            name="deleted_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="sitetext",
            name="is_deleted",
            field=models.BooleanField(db_index=True, default=False),
        ),
    ]
