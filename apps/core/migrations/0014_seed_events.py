from django.db import migrations

from apps.core.events import EVENT_TYPES


def seed_events(apps, schema_editor):
    EventType = apps.get_model("core", "EventType")
    EventAlbum = apps.get_model("core", "EventAlbum")
    EventPhoto = apps.get_model("core", "EventPhoto")

    if EventType.objects.exists():
        return

    for type_index, source in enumerate(EVENT_TYPES):
        event_type = EventType.objects.create(
            slug=source["slug"],
            name=source["name"].sw,
            name_en=source["name"].en,
            description=source["description"].sw,
            description_en=source["description"].en,
            icon=source["icon"],
            cover_image=source["cover_image"],
            order=type_index,
        )
        for album_index, year in enumerate(source["years"]):
            album = EventAlbum.objects.create(
                event_type=event_type,
                year=year,
                order=album_index,
            )
            for photo_index, photo in enumerate(source["photos"]):
                EventPhoto.objects.create(
                    album=album,
                    image=photo["image"],
                    title=photo["title"].sw,
                    title_en=photo["title"].en,
                    caption=photo["caption"].sw,
                    caption_en=photo["caption"].en,
                    order=photo_index,
                )


def unseed_events(apps, schema_editor):
    EventType = apps.get_model("core", "EventType")
    slugs = [source["slug"] for source in EVENT_TYPES]
    EventType.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0013_eventalbum_eventtype_eventphoto_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_events, unseed_events),
    ]
