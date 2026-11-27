from django.db import migrations


def backfill_publish_date(apps, schema_editor):
    Post = apps.get_model("news", "Post")
    for post in Post.objects.all():
        Post.objects.filter(pk=post.pk).update(publish_date=post.created_at)


class Migration(migrations.Migration):
    dependencies = [
        ("news", "0004_alter_post_options_post_category_post_publish_date"),
    ]

    operations = [
        migrations.RunPython(backfill_publish_date, migrations.RunPython.noop),
    ]
