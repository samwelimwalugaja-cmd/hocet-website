from django.db import migrations


def seed_program_pages(apps, schema_editor):
    for model_name in (
        "ChildWelfarePage",
        "EducationSupportPage",
        "HealthNutritionPage",
        "CommunityOutreachPage",
    ):
        model = apps.get_model("core", model_name)
        model.objects.get_or_create(pk=1)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0027_childwelfarepage_communityoutreachpage_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_program_pages, migrations.RunPython.noop),
    ]
