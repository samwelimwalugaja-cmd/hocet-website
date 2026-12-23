from datetime import timedelta

from django.core.cache import cache
from django.utils import timezone

from .content import UI, PAGES
from .home_content import get_core_values, get_images, get_texts, image_alt, text_value
from .models import (
    CustomPage,
    EventAlbum,
    EventPhoto,
    NavDropdown,
    NavItem,
    PaymentMethod,
    SiteSettings,
    SocialMediaLink,
    Video,
)
from .site_content import DONATION_DETAILS, HOME_VALUES


def navigation(request):
    path = request.path
    section = ""

    if path.startswith("/about/"):
        section = "about"
    elif path.startswith("/programs/"):
        section = "programs"
    elif path.startswith("/gallery/"):
        section = "gallery"
    elif path.startswith("/get-involved/") or path.startswith("/projects/") or path.startswith("/dashboard/"):
        section = "involved"
    elif path.startswith("/news/"):
        section = "news"
    elif path.startswith("/shop/"):
        section = "shop"
    elif path.startswith("/contact/"):
        section = "contact"

    return {
        "active_section": section,
        "is_home": path == "/",
    }


def ui_labels(request):
    return {"ui": UI, "pages": PAGES}


def site_settings(request):
    settings_obj = cache.get("hocet_site_settings")
    if settings_obj is None:
        settings_obj = SiteSettings.load()
        cache.set("hocet_site_settings", settings_obj, 300)
    return {"site_settings": settings_obj, "legal_settings": settings_obj}


def donation_payments(request):
    """Active payment channels for the Donate pages, grouped by category."""
    labels = dict(PaymentMethod.Category.choices)
    ordered = [PaymentMethod.Category.HEAD_OFFICE, PaymentMethod.Category.SCHOOL]
    ordered += [category for category in labels if category not in ordered]
    groups = []
    for category in ordered:
        methods = list(PaymentMethod.objects.filter(is_active=True, category=category))
        if methods:
            groups.append({"label": labels[category], "methods": methods})
    return {"payment_methods": groups}


def news_highlights(request):
    from apps.news.models import Post

    since = timezone.now() - timedelta(days=7)
    return {
        "has_new_news": Post.has_active_highlights(),
        "has_new_events": EventAlbum.objects.filter(created_at__gte=since).exists(),
        "has_new_gallery": EventPhoto.objects.filter(created_at__gte=since).exists(),
        "has_new_videos": Video.objects.filter(created_at__gte=since).exists(),
    }


def social_links(request):
    return {"social_links": list(SocialMediaLink.objects.filter(is_active=True))}


def dynamic_navigation(request):
    grouped = {}
    for item in NavItem.objects.filter(is_active=True, is_deleted=False):
        link = item.link
        if not link:
            continue
        grouped.setdefault(item.menu, []).append(
            {
                "name": item.name,
                "label": item.label,
                "icon": item.icon,
                "link": link,
                "order": item.order,
            }
        )

    for page in CustomPage.objects.filter(status=CustomPage.Status.PUBLISHED, show_in_nav=True):
        if page.nav_menu == "none":
            continue
        grouped.setdefault(page.nav_menu, []).append(
            {
                "name": page.nav_label or page.title,
                "label": page.nav_label or page.title,
                "icon": "",
                "link": page.get_absolute_url(),
                "order": page.order,
            }
        )

    for key in grouped:
        grouped[key].sort(key=lambda item: (item["order"], item["label"]))
    return {"dynamic_nav": grouped}


def navbar_menus(request):
    """Staff-managed dropdowns, columns and links for the public header."""
    menus = {}
    dropdowns = (
        NavDropdown.objects.filter(is_active=True)
        .prefetch_related("columns__links", "links")
        .order_by("order", "pk")
    )
    for dropdown in dropdowns:
        columns = []
        if dropdown.layout_type == NavDropdown.Layout.COLUMNS:
            for column in dropdown.columns.filter(is_active=True):
                columns.append(
                    {
                        "title": column.title,
                        "links": list(column.links.filter(is_active=True)),
                    }
                )
        menus[dropdown.slug] = {
            "slug": dropdown.slug,
            "title": dropdown.title,
            "layout_type": dropdown.layout_type,
            "columns": columns,
            "links": list(dropdown.links.filter(is_active=True)),
        }
    built_in = {"about", "programs", "news", "involved", "gallery", "projects"}
    extra = [menu for slug, menu in menus.items() if slug not in built_in]
    return {"navbar_menus": menus, "extra_nav_dropdowns": extra}


def site_copy(request):
    details = {
        "why_heading": text_value("donate_why_heading", DONATION_DETAILS["why_heading"]),
        "why_paragraphs": [
            text_value(f"donate_why{index}", value)
            for index, value in enumerate(DONATION_DETAILS["why_paragraphs"], start=1)
        ],
        "supports_heading": text_value(
            "donate_supports_heading", DONATION_DETAILS["supports_heading"]
        ),
        "supports": [
            text_value(f"donate_support{index}", value)
            for index, value in enumerate(DONATION_DETAILS["supports"], start=1)
        ],
        "methods_heading": text_value(
            "donate_methods_heading", DONATION_DETAILS["methods_heading"]
        ),
        "methods": [
            text_value(f"donate_method{index}", value)
            for index, value in enumerate(DONATION_DETAILS["methods"], start=1)
        ],
        "accounting_heading": text_value(
            "donate_accounting_heading", DONATION_DETAILS["accounting_heading"]
        ),
        "accounting_paragraphs": [
            text_value(f"donate_accounting{index}", value)
            for index, value in enumerate(DONATION_DETAILS["accounting_paragraphs"], start=1)
        ],
    }
    values = [
        {
            "title": text_value(f"homevalue{index}_title", item["title"]),
            "body": text_value(f"homevalue{index}_body", item["body"]),
        }
        for index, item in enumerate(HOME_VALUES, start=1)
    ]
    return {
        "home_values": values,
        "donation_details": details,
    }


def homepage_content(request):
    texts = get_texts()
    images = get_images()
    return {
        "home_text": {key: text_value(key) for key in texts},
        "home_image": {key: value["url"] for key, value in images.items()},
        "home_image_alt": {key: image_alt(key) for key in images},
        "core_values": get_core_values(),
    }
