"""Shared helpers for the staff page editors.

Public pages are defined as bilingual dictionaries in ``apps.core.content``.
Staff overrides are stored in the database as one row per edited field and are
applied to a deep copy of a page dictionary before it reaches a template.
"""

import copy

from django.urls import NoReverseMatch, reverse

from apps.core.content import Localized, PAGES

from .models import (
    CustomPage,
    PageContentOverride,
    PageExtraSection,
    PageSectionOrder,
    PageVisibility,
    SiteSettings,
)

PUBLIC_PAGES = [
    ("about", "About HOCET", "About"),
    ("about/historia", "Our History", "About"),
    ("about/dhamira-na-maono", "Mission & Vision", "About"),
    ("about/takwimu", "Our Statistics", "About"),
    ("about/school-history", "School History", "About"),
    ("programs", "Programs", "Programs"),
    ("programs/elimu-bure", "Free Education", "Programs"),
    ("programs/malezi-na-hifadhi", "Care & Protection", "Programs"),
    ("programs/afya-na-lishe", "Health & Nutrition", "Programs"),
    ("programs/ujuzi-na-uwezeshaji", "Skills & Empowerment", "Programs"),
    ("gallery", "Gallery", "Gallery"),
    ("gallery/picha-za-shule", "School Photos", "Gallery"),
    ("gallery/maisha-ya-wanafunzi", "Student Life", "Gallery"),
    ("gallery/matukio", "Events", "Gallery"),
    ("involved", "Get Involved", "Get Involved"),
    ("donate", "Donate", "Get Involved"),
    ("get-involved/our-school", "Our School", "Get Involved"),
    ("get-involved/our-school/projects", "School Projects", "Get Involved"),
    ("get-involved/our-school/staff", "School Staffs", "Get Involved"),
    ("get-involved/sponsor-a-child", "Sponsor a Child", "Get Involved"),
    ("get-involved/volunteer", "Volunteer", "Get Involved"),
    ("contact", "Contact", "Contact"),
    ("news", "News", "News & Shop"),
    ("shop", "Shop", "Shop"),
    ("shop/products", "Shop Products", "Shop"),
    ("shop/order-lookup", "Order Lookup", "Shop"),
    ("shop/track-order", "Track Order", "Shop"),
    ("shop/farm", "Farm Products", "Shop"),
    ("shop/livestock", "Livestock", "Shop"),
    ("shop/merchandise", "Merchandise", "Shop"),
    ("our-team", "Our Team", "Team"),
    ("our-teachers", "Our Teachers", "Team"),
    ("about/who-we-are", "Who We Are", "About"),
    ("about/leadership", "Our Leadership", "About"),
    ("about/board", "Board of Trustees", "About"),
    ("about/legal", "Legal & Registration", "About"),
    ("our-school/academic-programs", "Academic Programs", "Get Involved"),
    ("our-school/teaching-learning", "Teaching & Learning", "Get Involved"),
    ("our-school/student-life", "Student Life", "Get Involved"),
    ("our-school/admissions", "Admissions", "Get Involved"),
    ("our-school/calendar", "Academic Calendar", "Get Involved"),
    ("get-involved/partner", "Become a Partner", "Get Involved"),
    ("get-involved/fundraising", "Fundraising", "Get Involved"),
    ("news/announcements", "Announcements", "News & Events"),
    ("news/success-stories", "Success Stories", "News & Events"),
    ("news/photo-gallery", "Photo Gallery", "News & Events"),
    ("news/video-gallery", "Video Gallery", "News & Events"),
    ("our-work", "Our Work", "Programs"),
    ("impact", "Our Impact", "About"),
    ("transparency", "Transparency & Accountability", "About"),
    ("safeguarding", "Child Protection & Safeguarding", "About"),
]

PAGE_LABELS = {key: label for key, label, _group in PUBLIC_PAGES}
PAGE_GROUPS = {key: group for key, _label, group in PUBLIC_PAGES}
HEADER_FIELDS = {"title", "eyebrow", "subtitle", "image", "image_alt"}

PAGE_URLS = {
    "about": "core:about",
    "about/historia": "core:about_history",
    "about/dhamira-na-maono": "core:about_mission",
    "about/takwimu": "core:about_stats",
    "about/school-history": "core:school_history",
    "programs": "core:programs",
    "programs/elimu-bure": "core:program_education",
    "programs/malezi-na-hifadhi": "core:program_care",
    "programs/afya-na-lishe": "core:program_health",
    "programs/ujuzi-na-uwezeshaji": "core:program_skills",
    "gallery": "core:gallery",
    "gallery/picha-za-shule": "core:gallery_school",
    "gallery/maisha-ya-wanafunzi": "core:gallery_student_life",
    "gallery/matukio": "core:gallery_events",
    "involved": "core:involved",
    "donate": "core:donate",
    "get-involved/our-school": "core:our_school",
    "get-involved/our-school/projects": "school:projects",
    "get-involved/our-school/staff": "school:staff",
    "get-involved/sponsor-a-child": "core:sponsor_child",
    "get-involved/volunteer": "core:volunteer",
    "contact": "core:contact",
    "news": "news:list",
    "shop": "shop:list",
    "shop/products": "shop:products",
    "shop/order-lookup": "shop:order_lookup",
    "shop/track-order": "shop:track_order",
    "shop/farm": "shop:farm",
    "shop/livestock": "shop:livestock",
    "shop/merchandise": "shop:merchandise",
    "our-team": "team:list",
    "our-teachers": "team:teachers",
    "about/who-we-are": "core:about_who",
    "about/leadership": "core:about_leadership",
    "about/board": "core:about_board",
    "about/legal": "core:about_legal",
    "our-school/academic-programs": "core:school_academics",
    "our-school/teaching-learning": "core:school_teaching",
    "our-school/student-life": "core:school_student_life",
    "our-school/admissions": "core:school_admissions",
    "our-school/calendar": "core:school_calendar",
    "get-involved/partner": "core:partner",
    "get-involved/fundraising": "core:fundraising",
    "news/announcements": "core:announcements",
    "news/success-stories": "core:success_stories",
    "news/photo-gallery": "core:photo_gallery",
    "news/video-gallery": "core:video_gallery",
    "our-work": "core:work",
    "impact": "core:impact",
    "transparency": "core:transparency",
    "safeguarding": "core:safeguarding",
}


def page_label(key):
    return PAGE_LABELS.get(key, key.replace("/", " / ").replace("-", " ").title())


def page_link_choices():
    """URLs staff can pick from when creating a navigation link.

    Includes the built-in public pages and every published custom page so the
    dropdown always has real options, even when no custom page exists yet.
    """
    choices = [("", "---------")]
    for key, label, _group in PUBLIC_PAGES:
        url_name = PAGE_URLS.get(key)
        if not url_name:
            continue
        try:
            url = reverse(url_name)
        except NoReverseMatch:
            continue
        choices.append((url, f"{label} — {url}"))

    for page in CustomPage.objects.filter(status=CustomPage.Status.PUBLISHED):
        choices.append((page.get_absolute_url(), f"{page.title} — custom page"))
    return choices


IMAGE_PREFIXES = ("img/", "images/", "/media/", "http://", "https://")
IMAGE_LEAVES = {"image", "cover_image", "photo", "thumbnail"}


def _is_image(value, key=""):
    if not isinstance(value, str) or not value:
        return False
    if value.startswith(("img/", "images/")):
        return True
    return key.rsplit(".", 1)[-1] in IMAGE_LEAVES and value.startswith(IMAGE_PREFIXES)


def _humanize(segment):
    if segment.isdigit():
        return f"Item {int(segment) + 1}"
    return segment.replace("_", " ").strip().title()


def field_label(path):
    parts = path.split(".")
    return " / ".join(_humanize(part) for part in parts)


def _align_target(path):
    """Return the section key that owns a text field's alignment."""
    parts = path.split(".")
    if parts[0] == "sections" and len(parts) > 1 and parts[1].isdigit():
        return f"sections.{parts[1]}"
    return parts[0] if len(parts) > 1 else ""


def _set_path(data, path, value, create=False):
    parts = path.split(".")
    node = data
    for part in parts[:-1]:
        if isinstance(node, list):
            if not part.isdigit() or int(part) >= len(node):
                return
            node = node[int(part)]
        elif isinstance(node, dict):
            if part not in node:
                if not create:
                    return
                node[part] = {}
            node = node[part]
        else:
            return
    last = parts[-1]
    if isinstance(node, list) and last.isdigit():
        index = int(last)
        if index < len(node):
            node[index] = value
    elif isinstance(node, dict) and (last in node or create):
        node[last] = value


def _get_path(data, path):
    node = data
    for part in path.split("."):
        if isinstance(node, list):
            if not part.isdigit() or int(part) >= len(node):
                return None
            node = node[int(part)]
        elif isinstance(node, dict):
            node = node.get(part)
        else:
            return None
        if node is None:
            return None
    return node


def _resolved_text(resolved, path, default):
    value = _get_path(resolved, path)
    return str(value) if value is not None else str(default)


def get_page(key):
    """Return a copy of a public page with all staff overrides applied."""
    base = PAGES.get(key)
    if base is None:
        return None
    if PageVisibility.all_objects.filter(page_key=key, is_deleted=True).exists():
        return None

    data = copy.deepcopy(base)
    overrides = list(PageContentOverride.objects.filter(page_key=key))
    for override in overrides:
        if override.kind == PageContentOverride.Kind.IMAGE:
            if not override.image:
                continue
            _set_path(data, override.path, override.image.url, create=True)
            alt_path = _alt_path(override.path)
            if override.image_alt and alt_path:
                _set_path(data, alt_path, override.image_alt, create=True)
            continue
        original = _get_path(base, override.path)
        if isinstance(original, Localized):
            _set_path(data, override.path, Localized(override.value, override.value), create=True)
        else:
            _set_path(data, override.path, override.value, create=True)
        align_target = _align_target(override.path)
        if align_target and override.text_align:
            _set_path(data, f"{align_target}.text_align", override.text_align, create=True)

    if key == "about/legal" and not any(
        str(item.path).startswith("sections.0.bullets") for item in overrides
    ):
        details = SiteSettings.load().legal_details
        sections = data.get("sections") or []
        if sections and sections[0].get("bullets"):
            sections[0]["bullets"] = details
    _apply_section_order(key, data)
    _apply_extra_sections(key, data)
    return data


def _apply_extra_sections(page_key, data):
    sections = data.get("sections")
    if sections is None:
        sections = []
        data["sections"] = sections
    if not isinstance(sections, list):
        return
    for row in PageExtraSection.objects.filter(page_key=page_key, is_visible=True):
        section = {
            "heading": row.heading,
            "paragraphs": row.paragraph_list,
            "text_align": row.text_align,
        }
        if row.image:
            section["image"] = row.image
            section["image_alt"] = row.image_alt
        sections.append(section)


def section_key(item, index):
    if isinstance(item, dict):
        label = item.get("heading") or item.get("title")
        if label is not None:
            return str(label)
    return str(index)


def _apply_section_order(page_key, data):
    sections = data.get("sections")
    if not isinstance(sections, list):
        return
    rows = {
        row.section_key: row
        for row in PageSectionOrder.objects.filter(page_key=page_key)
    }
    ordered = []
    for index, item in enumerate(sections):
        key = section_key(item, index)
        row = rows.get(key)
        if row is not None and not row.is_visible:
            continue
        position = row.order if row is not None else index
        ordered.append((position, index, item))
    ordered.sort(key=lambda entry: (entry[0], entry[1]))
    data["sections"] = [entry[2] for entry in ordered]


def collect_sections(page_key):
    """List the reorderable sections of a public page."""
    base = PAGES.get(page_key)
    if not base or not isinstance(base.get("sections"), list):
        return []
    rows = {
        row.section_key: row
        for row in PageSectionOrder.objects.filter(page_key=page_key)
    }
    result = []
    for index, item in enumerate(base["sections"]):
        key = section_key(item, index)
        row = rows.get(key)
        result.append(
            {
                "index": index,
                "key": key,
                "label": key.replace("_", " ").strip().title(),
                "order": row.order if row is not None else index,
                "is_visible": row.is_visible if row is not None else True,
            }
        )
    return result


def _is_image_item(path):
    parts = path.split(".")
    if len(parts) == 3 and parts[1] == "items" and parts[2].isdigit():
        return parts[0] in ("cards", "values", "features", "gallery", "products")
    return len(parts) == 2 and parts[0] == "sections" and parts[1].isdigit()


def collect_fields(page_key):
    """List every editable text/image field of a public page."""
    base = PAGES.get(page_key)
    if base is None:
        return []

    resolved = get_page(page_key)
    overrides = {
        row.path: row
        for row in PageContentOverride.objects.filter(
            page_key=page_key, kind=PageContentOverride.Kind.IMAGE
        )
    }
    text_aligns = {
        row.path: row.text_align
        for row in PageContentOverride.objects.filter(
            page_key=page_key, kind=PageContentOverride.Kind.TEXT
        )
    }
    fields = []
    consumed_alts = set()
    image_paths = set()

    def add_image(path, default=""):
        if path in image_paths:
            return
        image_paths.add(path)
        alt_path = _alt_path(path)
        alt_node = _get_path(resolved, alt_path)
        if alt_node is not None:
            alt_value = (
                _resolved_text(resolved, alt_path, alt_node)
                if isinstance(alt_node, Localized)
                else str(alt_node)
            )
            consumed_alts.add(alt_path)
        else:
            alt_value = ""
        base_alt = _get_path(base, alt_path) if alt_path else None
        current = _get_path(resolved, path)
        fields.append(
            {
                "path": path,
                "label": field_label(path),
                "group": _group(path),
                "kind": "image",
                "value": str(current or default or ""),
                "base_value": str(default or ""),
                "is_long": False,
                "alt_path": alt_path,
                "alt_value": alt_value,
                "base_alt": str(base_alt) if base_alt else "",
                "has_override": path in overrides,
            }
        )

    def walk(value, path, key=""):
        if isinstance(value, Localized):
            fields.append(
                {
                    "path": path,
                    "label": field_label(path),
                    "group": _group(path),
                    "kind": "text",
                    "value": _resolved_text(resolved, path, value),
                    "base_value": str(value),
                    "is_long": len(str(value)) > 110 or "paragraph" in path,
                    "text_align": text_aligns.get(path, "left"),
                    "alt_path": "",
                    "alt_value": "",
                    "base_alt": "",
                }
            )
        elif isinstance(value, str):
            if _is_image(value, key):
                add_image(path, value)
            elif not _skip_plain_field(path, value):
                fields.append(
                    {
                        "path": path,
                        "label": field_label(path),
                        "group": _group(path),
                        "kind": "text",
                        "value": _resolved_text(resolved, path, value),
                        "base_value": str(value),
                        "is_long": len(value) > 110 or "paragraph" in path,
                        "text_align": text_aligns.get(path, "left"),
                        "alt_path": "",
                        "alt_value": "",
                        "base_alt": "",
                    }
                )
        elif isinstance(value, dict):
            if _is_image_item(path) and "image" not in value:
                add_image(f"{path}.image")
            for name, child in value.items():
                walk(child, f"{path}.{name}" if path else name, name)
        elif isinstance(value, (list, tuple)):
            for index, child in enumerate(value):
                walk(child, f"{path}.{index}", key)

    walk(base, "")
    for path in overrides:
        add_image(path)

    fields = [field for field in fields if field["path"] not in consumed_alts]
    groups = {}
    for field in fields:
        groups.setdefault(field["group"], []).append(field)
    return [
        {"key": key, "title": key.replace("_", " ").title(), "fields": items}
        for key, items in groups.items()
    ]


NON_CONTENT_LEAVES = {
    "icon",
    "url",
    "parent_url",
    "primary_url",
    "secondary_url",
    "image_cta_url",
}


def _skip_plain_field(path, value):
    if path.split(".")[-1] in NON_CONTENT_LEAVES:
        return True
    return value.startswith(("img/", "http://", "https://", "/"))


def _group(path):
    first = path.split(".")[0]
    if first in HEADER_FIELDS:
        return "Header"
    return first.replace("_", " ").title()


def _alt_path(path):
    parent, _, last = path.rpartition(".")
    if last not in IMAGE_LEAVES:
        return ""
    return f"{parent}.image_alt" if parent else "image_alt"
