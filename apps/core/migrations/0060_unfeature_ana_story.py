from django.db import migrations


def unfeature_ana_story(apps, schema_editor):
    SuccessStory = apps.get_model("core", "SuccessStory")
    SuccessStory.objects.filter(
        title="Ana's Journey to Independence"
    ).update(is_featured=False, category="education")


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0059_maps_and_news_highlights"),
    ]

    operations = [
        migrations.RunPython(unfeature_ana_story, migrations.RunPython.noop),
    ]
