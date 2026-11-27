import re

from django.utils.text import slugify

from apps.core.home_content import IMAGE_SEED, SECTIONS, TEXT_SEED, get_images, get_texts
from apps.core.models import CustomPage, CustomPageCta, CustomPageSection
from apps.core.page_editing import collect_fields, get_page

DEFAULT_STYLE = {
    "padding_top": 80,
    "padding_bottom": 80,
    "padding_left": 0,
    "padding_right": 0,
    "margin_top": 0,
    "margin_bottom": 0,
    "background": "",
    "text_color": "",
    "heading_color": "",
    "align": "left",
    "radius": 0,
    "width": 1280,
}

DEFAULT_PAGE_STYLE = {
    "accent_color": "#0580c7",
    "heading_color": "#0d2b3d",
    "text_color": "#334b5a",
    "section_padding": 80,
    "content_width": 1280,
}

HOME_SECTION_IDS = {
    "Header & Footer": "header",
    "Website": "website",
    "Hero": "hero",
    "About": "about",
    "Projects": "projects",
    "Statistics": "stats",
    "Values": "values",
    "Gallery": "gallery",
    "Founder": "founder",
    "Donate": "donate",
    "Impact": "impact",
    "Programs": "programs",
    "Contact": "contact",
}


def _section(section_id, title, items=None, visible=True, style=None):
    data = dict(DEFAULT_STYLE)
    if style:
        data.update(style)
    return {
        "id": section_id,
        "title": title,
        "visible": visible,
        "style": data,
        "items": items or [],
    }


def _item(kind, label, value, **kwargs):
    item = {
        "id": re.sub(r"[^a-z0-9]+", "-", (kwargs.get("path") or label).lower()).strip("-")
        or "item",
        "kind": kind,
        "label": label,
        "value": str(value or ""),
        "path": kwargs.get("path", ""),
        "model": kwargs.get("model", ""),
        "model_pk": kwargs.get("model_pk", ""),
        "field": kwargs.get("field", ""),
        "url_field": kwargs.get("url_field", ""),
        "url": kwargs.get("url", ""),
        "alt": kwargs.get("alt", ""),
        "level": kwargs.get("level", 2),
    }
    return item


def _standard_design(page_key):
    page = get_page(page_key) or {}
    sections = []
    for group in collect_fields(page_key):
        items = []
        for field in group["fields"][:30]:
            path = field["path"]
            if field["kind"] == "image":
                items.append(
                    _item(
                        "image",
                        field["label"],
                        field["value"],
                        path=path,
                        alt=field.get("alt_value", ""),
                    )
                )
                continue
            leaf = path.rsplit(".", 1)[-1]
            kind = "heading" if leaf in {"heading", "title", "eyebrow"} else "text"
            items.append(_item(kind, field["label"], field["value"], path=path))
        if items:
            sections.append(_section(slugify(group["key"]) or "content", group["title"], items))

    cta = page.get("cta") or {}
    if cta.get("primary_label") or cta.get("title"):
        items = []
        if cta.get("title"):
            items.append(_item("heading", "Call to action title", cta["title"], path="cta.title"))
        if cta.get("body"):
            items.append(_item("text", "Call to action text", cta["body"], path="cta.body"))
        if cta.get("primary_label"):
            items.append(
                _item(
                    "button",
                    "Primary button",
                    cta["primary_label"],
                    path="cta.primary_label",
                    url=cta.get("primary_url", ""),
                    url_field="cta.primary_url",
                )
            )
        if cta.get("secondary_label"):
            items.append(
                _item(
                    "button",
                    "Secondary button",
                    cta["secondary_label"],
                    path="cta.secondary_label",
                    url=cta.get("secondary_url", ""),
                    url_field="cta.secondary_url",
                )
            )
        sections.append(_section("call-to-action", "Call to action", items))

    return {"sections": sections, "page_style": dict(DEFAULT_PAGE_STYLE)}


def _home_design():
    texts = get_texts()
    images = get_images()
    sections = []
    for name, _swahili in SECTIONS:
        items = []
        for key, seed_section, label, _sw, _en, _kind in TEXT_SEED:
            if seed_section != name:
                continue
            kind = "heading" if "heading" in key or key.endswith("_title") else "text"
            items.append(
                _item(
                    kind,
                    label,
                    texts.get(key, {}).get("en", ""),
                    path=key,
                    model="HomeText",
                    field=key,
                )
            )
        for key, seed_section, label, _default, _alt_sw, _alt_en in IMAGE_SEED:
            if seed_section != name:
                continue
            entry = images.get(key, {})
            items.append(
                _item(
                    "image",
                    label,
                    entry.get("url", ""),
                    path=key,
                    model="HomeImage",
                    field=key,
                    alt=entry.get("alt_en", ""),
                )
            )
        if items:
            sections.append(_section(HOME_SECTION_IDS.get(name, slugify(name)), name, items))
    return {"sections": sections, "page_style": dict(DEFAULT_PAGE_STYLE)}


def _custom_design(target_key):
    page = CustomPage.objects.filter(pk=target_key).first()
    if page is None:
        return {"sections": [], "page_style": dict(DEFAULT_PAGE_STYLE)}
    hero = []
    for field, label, kind in (
        ("eyebrow", "Eyebrow", "text"),
        ("title", "Page title", "heading"),
        ("subtitle", "Subtitle", "text"),
        ("hero_image", "Hero image", "image"),
    ):
        hero.append(
            _item(
                kind,
                label,
                getattr(page, field, ""),
                path=field,
                model="CustomPage",
                model_pk=page.pk,
                field=field,
            )
        )
    sections = [_section("hero", "Page hero", hero)]

    for obj in page.sections.all().order_by("order", "pk"):
        items = []
        if obj.eyebrow:
            items.append(
                _item("text", "Eyebrow", obj.eyebrow, path="eyebrow", model="CustomPageSection", model_pk=obj.pk, field="eyebrow")
            )
        if obj.title:
            items.append(
                _item("heading", "Heading", obj.title, path="title", model="CustomPageSection", model_pk=obj.pk, field="title", level=2)
            )
        if obj.body:
            items.append(
                _item("text", "Body", obj.body, path="body", model="CustomPageSection", model_pk=obj.pk, field="body")
            )
        if obj.image:
            items.append(
                _item("image", "Image", obj.image.url if hasattr(obj.image, "url") else obj.image, path="image", model="CustomPageSection", model_pk=obj.pk, field="image", alt=obj.image_alt)
            )
        if obj.button_label:
            items.append(
                _item("button", "Button", obj.button_label, path="button_label", model="CustomPageSection", model_pk=obj.pk, field="button_label", url=obj.button_url, url_field="button_url")
            )
        if items:
            sections.append(_section("section-%s" % obj.pk, obj.title or "Section %s" % obj.pk, items, visible=obj.is_active))

    for obj in page.cta_boxes.all().order_by("order", "pk"):
        items = []
        if obj.title:
            items.append(_item("heading", "Title", obj.title, path="title", model="CustomPageCta", model_pk=obj.pk, field="title", level=3))
        if obj.body:
            items.append(_item("text", "Body", obj.body, path="body", model="CustomPageCta", model_pk=obj.pk, field="body"))
        if obj.button1_label:
            items.append(_item("button", "Button", obj.button1_label, path="button1_label", model="CustomPageCta", model_pk=obj.pk, field="button1_label", url=obj.button1_url, url_field="button1_url"))
        if items:
            sections.append(_section("cta-%s" % obj.pk, obj.title or "Call to action", items, visible=obj.is_active))

    return {"sections": sections, "page_style": dict(DEFAULT_PAGE_STYLE)}


def build_initial_design(target_type, target_key):
    if target_type == "home":
        return _home_design()
    if target_type == "custom":
        return _custom_design(target_key)
    return _standard_design(target_key)
