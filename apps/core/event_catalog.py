"""Database-backed catalogue for the gallery events pages."""

from django.http import Http404
from django.urls import reverse

from .content import t
from .models import EventAlbum, EventPhoto, EventType

START_YEAR = 2010
CURRENT_YEAR = 2026


def _search_text(*parts):
    return " ".join(str(part) for part in parts if part).lower()


def _album_photos(album):
    photos = []
    for index, photo in enumerate(album.photos):
        photos.append(
            {
                "image": photo.image_url,
                "title": t(photo.title, photo.title_en or photo.title),
                "caption": t(photo.caption, photo.caption_en or photo.caption),
                "download_name": photo.download_name,
            }
        )
    return photos


def _build_event(album):
    event_type = album.event_type
    photos = _album_photos(album)
    title = album.display_title
    summary = album.display_summary
    if not summary.sw:
        summary = t(
            f"Kumbukumbu za {event_type.name.lower()} ya mwaka {album.year}: wanafunzi, "
            "walimu, familia na jamii ya HOCET wakishiriki tukio hili.",
            f"Memories from {event_type.display_name} {album.year}: students, teachers, "
            "families and the HOCET community taking part.",
        )
    return {
        "slug": event_type.slug,
        "kind_slug": event_type.slug,
        "kind": event_type.display_name,
        "year": album.year,
        "title": title,
        "summary": summary,
        "thumbnail": album.card_url,
        "header_image": album.cover_url,
        "photos": photos,
        "photo_count": len(photos),
    }


def _type_summary(event_type):
    albums = list(event_type.albums.all())
    years = [album.year for album in albums]
    photo_count = sum(album.photos.count() for album in albums)
    return {
        "slug": event_type.slug,
        "name": event_type.display_name,
        "description": event_type.display_description,
        "icon": event_type.icon,
        "cover_image": event_type.cover_url,
        "years": years,
        "preview_years": years[:4],
        "year_count": len(years),
        "album_count": len(years),
        "photo_count": photo_count,
        "latest_year": years[0] if years else None,
        "earliest_year": years[-1] if years else None,
    }


def get_event_types():
    return [_type_summary(item) for item in EventType.objects.all()]


def get_event_type(kind_slug):
    event_type = EventType.objects.filter(slug=kind_slug).first()
    if event_type is None:
        raise Http404("Event type not found")
    return _type_summary(event_type)


def get_events_for_type(kind_slug):
    event_type = EventType.objects.filter(slug=kind_slug).first()
    if event_type is None:
        raise Http404("Event type not found")
    events = [_build_event(album) for album in event_type.albums.all()]
    return sorted(events, key=lambda event: event["year"])


def get_event(kind_slug, year):
    album = EventAlbum.objects.filter(
        event_type__slug=kind_slug, year=year
    ).select_related("event_type").first()
    if album is None:
        raise Http404("Event not found")
    return _build_event(album)


def get_event_neighbors(kind_slug, year):
    events = get_events_for_type(kind_slug)
    years = [event["year"] for event in events]
    if year not in years:
        raise Http404("Event not found")
    index = years.index(year)
    older_year = years[index - 1] if index > 0 else None
    newer_year = years[index + 1] if index + 1 < len(years) else None
    return older_year, newer_year


def get_event_search_data():
    search_types = []
    search_albums = []

    for event_type in EventType.objects.all():
        summary = _type_summary(event_type)
        name = event_type.display_name
        description = event_type.display_description
        search_types.append(
            {
                "name": str(name),
                "description": str(description),
                "icon": event_type.icon,
                "url": reverse(
                    "core:gallery_event_type",
                    kwargs={"kind_slug": event_type.slug},
                ),
                "album_count": summary["album_count"],
                "latest_year": summary["latest_year"],
                "earliest_year": summary["earliest_year"],
                "search_text": _search_text(
                    event_type.name,
                    event_type.name_en,
                    event_type.description,
                    event_type.description_en,
                    "tukio event aina type",
                ),
            }
        )

        for event in get_events_for_type(event_type.slug):
            search_albums.append(
                {
                    "title": str(event["title"]),
                    "kind": str(event["kind"]),
                    "kind_slug": event_type.slug,
                    "year": event["year"],
                    "url": reverse(
                        "core:gallery_event_detail",
                        kwargs={"kind_slug": event_type.slug, "year": event["year"]},
                    ),
                    "thumbnail": event["thumbnail"],
                    "photo_count": event["photo_count"],
                    "search_text": _search_text(
                        event_type.name,
                        event_type.name_en,
                        event["year"],
                        f"{event_type.name} {event['year']}",
                        f"{event_type.name_en} {event['year']}",
                        "album albamu picha photos",
                    ),
                }
            )

    return search_types, search_albums
