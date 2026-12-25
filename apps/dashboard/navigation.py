"""Shared definition of the public website menu.

The staff portal sidebar uses this to mirror the real navigation shown on the
website, so page editors and staff-added dropdown links stay in sync.
"""

from django.urls import NoReverseMatch, reverse

from apps.core.home_content import text_value
from apps.core.models import CustomPage, NavColumn, NavDropdown, NavItem, NavLink


def _page(label_key, default, key, editor=None, public_kwargs=None):
    return {
        "label_key": label_key,
        "label": default,
        "public": ("core:" + key) if not key.startswith(("news:", "school:")) else key,
        "public_kwargs": public_kwargs,
        "editor": editor or ("page", key),
    }


def _url(label_key, default, public, editor, public_kwargs=None):
    return {
        "label_key": label_key,
        "label": default,
        "public": public,
        "public_kwargs": public_kwargs,
        "editor": editor,
    }


WEBSITE_NAV = [
    {
        "key": "home",
        "label_key": "nav_home",
        "label": "Home",
        "icon": "ph-house",
        "groups": [
            {
                "label_key": "",
                "label": "",
                "items": [
                    _url("nav_home", "Home", "core:home", ("url", "dashboard:homepage")),
                ],
            }
        ],
    },
    {
        "key": "about",
        "label_key": "nav_about",
        "label": "About Us",
        "icon": "ph-identification-card",
        "menu": "about",
        "section": "about",
        "groups": [
            {
                "label_key": "nav_group_about",
                "label": "About HOCET",
                "items": [
                    _page("nav_our_history", "Our History", "about_history", ("page", "about/historia")),
                    _page("nav_who_we_are", "Who We Are", "about_who", ("page", "about/who-we-are")),
                    _page("nav_mission_vision", "Mission & Vision", "about_mission", ("page", "about/dhamira-na-maono")),
                    _page("nav_leadership", "Our Leadership", "about_leadership", ("page", "about/leadership")),
                ],
            },
            {
                "label_key": "nav_group_governance",
                "label": "Governance & Impact",
                "items": [
                    _page("nav_board", "Board of Trustees", "about_board", ("page", "about/board")),
                    _page("nav_legal", "Legal & Registration", "about_legal", ("page", "about/legal")),
                    _page("nav_transparency", "Transparency", "transparency", ("page", "transparency")),
                    _page("nav_child_protection", "Child Protection", "safeguarding", ("url", "dashboard:safeguarding_policy_edit")),
                    _page("nav_impact", "Our Impact", "impact", ("page", "impact")),
                ],
            },
        ],
    },
    {
        "key": "programs",
        "label_key": "nav_programs",
        "label": "Programs & Projects",
        "icon": "ph-tree-structure",
        "menu": "programs",
        "section": "programs",
        "groups": [
            {
                "label_key": "",
                "label": "",
                "items": [
                    _page("nav_program_child_welfare", "Child Welfare & Care", "program_child_welfare", ("url", "dashboard:child_welfare_edit")),
                    _page("nav_program_education", "Education Support", "program_education_support", ("url", "dashboard:education_support_edit")),
                    _page("nav_program_health", "Health & Nutrition", "program_health_nutrition", ("url", "dashboard:health_nutrition_edit")),
                    _page("nav_program_outreach", "Community Outreach", "program_community", ("url", "dashboard:community_outreach_edit")),
                    _page("nav_program_development", "Development Projects", "program_detail", ("url", "dashboard:project_list"), {"slug": "development-projects"}),
                ],
            }
        ],
        "projects_menu": "projects",
    },
    {
        "key": "news",
        "label_key": "nav_news",
        "label": "News & Events",
        "icon": "ph-newspaper",
        "menu": "news",
        "section": "news",
        "groups": [
            {
                "label_key": "",
                "label": "",
                "items": [
                    _url("nav_latest_news", "Latest News", "news:list", ("url", "dashboard:news_list")),
                    _page("nav_announcements", "Announcements", "announcements", ("page", "news/announcements")),
                    _page("nav_success_stories", "Success Stories", "success_stories", ("url", "dashboard:success_story_list")),
                    _page("nav_events", "Events", "gallery_events", ("page", "gallery/matukio")),
                    _page("nav_video_gallery", "Video Gallery", "video_gallery", ("url", "dashboard:video_list")),
                ],
            }
        ],
        "gallery_menu": "gallery",
    },
    {
        "key": "involved",
        "label_key": "nav_involved",
        "label": "Get Involved",
        "icon": "ph-hand-heart",
        "groups": [],
    },
    {
        "key": "contact",
        "label_key": "nav_contact",
        "label": "Contact",
        "icon": "ph-map-pin",
        "groups": [
            {
                "label_key": "",
                "label": "",
                "items": [
                    _page("nav_contact", "Contact", "contact", ("page", "contact")),
                ],
            }
        ],
    },
    {
        "key": "donate",
        "label_key": "nav_donate",
        "label": "Donate Now",
        "icon": "ph-heart",
        "groups": [
            {
                "label_key": "",
                "label": "",
                "items": [
                    _page("nav_donate", "Donate Now", "donate", ("page", "donate")),
                ],
            }
        ],
    },
]


def _editor_url(editor):
    if not editor:
        return ""
    kind, value = editor[0], editor[1]
    try:
        if kind == "page":
            return reverse("dashboard:page_edit", kwargs={"page_key": value})
        if kind == "section":
            return reverse("dashboard:manage_section", kwargs={"section": value})
        kwargs = editor[2] if len(editor) > 2 else None
        return reverse(value, kwargs=kwargs) if kwargs else reverse(value)
    except NoReverseMatch:
        return ""


def _public_url(item):
    try:
        kwargs = item.get("public_kwargs")
        return reverse(item["public"], kwargs=kwargs) if kwargs else reverse(item["public"])
    except (NoReverseMatch, KeyError):
        return ""


def _dynamic_items(menu):
    items = []
    if not menu:
        return items
    for nav in NavItem.objects.filter(
        is_active=True, is_deleted=False, menu=menu
    ).select_related("page"):
        link = nav.link
        if not link:
            continue
        editor = (
            ("url", "dashboard:custom_page_edit", {"pk": nav.page_id})
            if nav.page_id
            else ("url", "dashboard:nav_edit", {"pk": nav.pk})
        )
        items.append(
            {
                "name": nav.name,
                "label": nav.label,
                "icon": nav.icon,
                "public_url": link,
                "editor_url": _editor_url(editor),
            }
        )
    for page in CustomPage.objects.filter(
        status=CustomPage.Status.PUBLISHED, show_in_nav=True, nav_menu=menu
    ):
        items.append(
            {
                "name": page.nav_label or page.title,
                "label": page.nav_label or page.title,
                "icon": "",
                "public_url": page.get_absolute_url(),
                "editor_url": _editor_url(("url", "dashboard:custom_page_edit", {"pk": page.pk})),
            }
        )
    return items


def _edit_page_url(key):
    try:
        return reverse("dashboard:page_edit", kwargs={"page_key": key})
    except NoReverseMatch:
        return ""


def _edit_page_url(key):
    try:
        return reverse("dashboard:page_edit", kwargs={"page_key": key})
    except NoReverseMatch:
        return ""


def _involved_groups():
    """Build the Get Involved groups from NavDropdown/NavColumn/NavLink."""
    dropdown = NavDropdown.objects.filter(slug="involved", is_active=True).first()
    if dropdown is None:
        return []
    # Prefer editing page content when a nav link points to a known public page.
    try:
        page_editor_map = {
            reverse("core:sponsor_child"): "get-involved/sponsor-a-child",
            reverse("core:partner"): "get-involved/partner",
            reverse("core:fundraising"): "get-involved/fundraising",
            reverse("core:volunteer"): "get-involved/volunteer",
            reverse("core:our_school"): "get-involved/our-school",
            reverse("school:projects"): "get-involved/our-school/projects",
        }
    except NoReverseMatch:
        page_editor_map = {}
    groups = []
    for column in dropdown.columns.filter(is_active=True).order_by("order"):
        items = []
        for link in column.links.filter(is_active=True).order_by("order"):
            editor_url = reverse("dashboard:nav_link_edit", kwargs={"pk": link.pk})
            public_url = link.url or ""
            page_key = page_editor_map.get(public_url)
            if page_key:
                editor_url = _edit_page_url(page_key)
            items.append({"label": link.title, "public_url": public_url, "editor_url": editor_url})
        groups.append({"label": column.title, "items": items})
    return groups


def build_website_navigation():
    """Return the public menu structure with each entry's staff editor URL."""
    result = {}
    for group in WEBSITE_NAV:
        groups = []
        for source in group["groups"]:
            items = []
            for item in source["items"]:
                label_key = item.get("label_key")
                if "editor_url" in item:
                    editor_url = item["editor_url"]
                    public_url = item.get("public_url", "")
                else:
                    editor_url = _editor_url(item["editor"])
                    public_url = _public_url(item)
                items.append(
                    {
                        "label": (text_value(label_key, "") or item["label"])
                        if label_key
                        else item["label"],
                        "public_url": public_url,
                        "editor_url": editor_url,
                    }
                )
            items.extend(_dynamic_items(group.get("menu")))
            if group.get("projects_menu"):
                items.extend(_dynamic_items(group["projects_menu"]))
            if group.get("gallery_menu"):
                items.extend(_dynamic_items(group["gallery_menu"]))
            heading_key = source.get("label_key")
            groups.append(
                {
                    "label": (text_value(heading_key, "") or source["label"])
                    if heading_key
                    else source["label"],
                    "items": items,
                }
            )
        result[group["key"]] = groups
    result["involved"] = _involved_groups()
    return result
