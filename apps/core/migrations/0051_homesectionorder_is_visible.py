from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0050_standardise_contact_details"),
    ]

    operations = [
        migrations.AddField(
            model_name="homesectionorder",
            name="is_visible",
            field=models.BooleanField(default=True),
        ),
    ]
