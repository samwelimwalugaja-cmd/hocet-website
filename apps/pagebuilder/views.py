import copy
import json
import re

from django.conf import settings
from django.core.cache import cache
from django.core.files.storage import default_storage
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from apps.core.home_content import clear_cache
from apps.core.models import (
    CustomPage,
    CustomPageCta,
    CustomPageSection,
    HomeImage,
    HomeText,
    PageContentOverride,
    PageExtraSection,
    PageSectionOrder,
)
from apps.core.page_editing import PAGE_LABELS, PAGE_URLS, page_label
from apps.dashboard.views import StaffRequiredMixin

from .models import PageBuilderDesign
from .source import build_initial_design

CSS_FIELDS = {
    "padding_top": "padding-top",
    "padding_bottom": "padding-bottom",
    "padding_left": "padding-left",
    "padding_right": "padding-right",
    "margin_top": "margin-top",
    "margin_bottom": "margin-bottom",
    "background": "background-color",
    "text_color": "color",
    "heading_color": None,
    "align": "text-align",
    "radius": "border-radius",
    "width": "max-width",
}

CUSTOM_MODELS = {
    "CustomPage": CustomPage,
    "CustomPageSection": CustomPageSection,
    "CustomPageCta": CustomPageCta,
}

BUILDER_CACHE_KEY = "hocet_page_builder_css"


def _design(target_type, target_key):
    design, _created = PageBuilderDesign.objects.get_or_create(
        target_type=target_type,
        target_key=str(target_key),
        defaults={"draft": build_initial_design(target_type, target_key)},
    )
    if not design.draft:
        design.draft = design.published or build_initial_design(target_type, target_key)
        design.save(update_fields=["draft"])
    return design


def _target_info(target_type, target_key):
    if target_type == "home":
        return "Homepage", "/"
    if target_type == "custom":
        page = get_object_or_404(CustomPage, pk=target_key)
        return page.title, page.get_absolute_url()
    if target_type != "standard" or target_key not in PAGE_LABELS:
        return None, ""
    name = PAGE_URLS.get(target_key)
    url = ""
    if name:
        try:
            url = reverse(name)
        except NoReverseMatch:
            url = ""
    return page_label(target_key), url


def _media_relative(value):
    prefix = settings.MEDIA_URL
    if value and str(value).startswith(prefix):
        return str(value)[len(prefix) :]
    return ""


def _point_list(item):
    try:
        values = json.loads(item.get("value") or "[]")
        if not isinstance(values, list):
            raise ValueError("not a list")
        return [str(value).strip() for value in values if str(value).strip()]
    except (ValueError, TypeError):
        return [
            line.strip()
            for line in str(item.get("value") or "").splitlines()
            if line.strip()
        ]


def _publish_standard(target_key, draft):
    for section in draft.get("sections", []):
        for item in section.get("items", []):
            path = item.get("path")
            if item.get("kind") == "points":
                points = _point_list(item)
                base = str(path or "").strip().rstrip(".")
                if base:
                    for old in PageContentOverride.objects.filter(
                        page_key=target_key, path__startswith=base + "."
                    ):
                        suffix = old.path[len(base) + 1 :]
                        if suffix.isdigit() and int(suffix) >= len(points):
                            old.delete()
                    for index, point in enumerate(points):
                        PageContentOverride.objects.update_or_create(
                            page_key=target_key,
                            path="%s.%d" % (base, index),
                            defaults={
                                "kind": PageContentOverride.Kind.TEXT,
                                "value": point,
                            },
                        )
                else:
                    PageExtraSection.all_objects.filter(
                        page_key=target_key, heading="Points from builder"
                    ).delete()
                    PageExtraSection.objects.create(
                        page_key=target_key,
                        heading="Points from builder",
                        paragraphs="\n".join(points),
                        order=999,
                        is_visible=True,
                    )
                continue
            if not path:
                continue
            override, _created = PageContentOverride.objects.get_or_create(
                page_key=target_key,
                path=path,
                defaults={"kind": PageContentOverride.Kind.TEXT},
            )
            override.kind = PageContentOverride.Kind.TEXT
            override.value = item.get("value", "")
            override.save()
            if item.get("url_field"):
                url_path = item["url_field"]
                url_override, _created = PageContentOverride.objects.get_or_create(
                    page_key=target_key,
                    path=url_path,
                    defaults={"kind": PageContentOverride.Kind.TEXT},
                )
                url_override.kind = PageContentOverride.Kind.TEXT
                url_override.value = item.get("url", "")
                url_override.save()
    for section in draft.get("sections", []):
        if not section.get("id"):
            continue
        PageSectionOrder.objects.update_or_create(
            page_key=target_key,
            section_key=section["id"],
            defaults={"is_visible": section.get("visible", True)},
        )


def _publish_home(draft):
    for section in draft.get("sections", []):
        for item in section.get("items", []):
            model_name = item.get("model")
            field = item.get("field")
            if not model_name or not field:
                continue
            value = item.get("value", "")
            if model_name == "HomeText":
                HomeText.objects.update_or_create(
                    key=field,
                    defaults={
                        "label": item.get("label", ""),
                        "value": value,
                        "value_en": value,
                    },
                )
            elif model_name == "HomeImage":
                relative = _media_relative(value)
                if not relative:
                    continue
                defaults = {"image": relative}
                if item.get("alt"):
                    defaults["alt"] = item["alt"]
                    defaults["alt_en"] = item["alt"]
                HomeImage.objects.update_or_create(key=field, defaults=defaults)


def _publish_custom(target_key, draft):
    for section in draft.get("sections", []):
        model_name = section.get("id")
        for item in section.get("items", []):
            model = CUSTOM_MODELS.get(item.get("model"))
            if model is None or not item.get("field"):
                continue
            obj = model.objects.filter(pk=item.get("model_pk")).first()
            if obj is None:
                continue
            field = item["field"]
            value = item.get("value", "")
            if field in {"hero_image", "image"}:
                relative = _media_relative(value)
                if not relative:
                    continue
                setattr(obj, field, relative)
            elif hasattr(obj, field):
                setattr(obj, field, value)
            if item.get("url_field") and hasattr(obj, item["url_field"]):
                setattr(obj, item["url_field"], item.get("url", ""))
            obj.save()
        if model_name and str(model_name).startswith("section-"):
            pk = str(model_name).split("-", 1)[-1]
            if pk.isdigit():
                CustomPageSection.objects.filter(pk=int(pk), page_id=int(target_key)).update(
                    is_active=section.get("visible", True)
                )
        elif model_name and str(model_name).startswith("cta-"):
            pk = str(model_name).split("-", 1)[-1]
            if pk.isdigit():
                CustomPageCta.objects.filter(pk=int(pk), page_id=int(target_key)).update(
                    is_active=section.get("visible", True)
                )


def publish_design(design):
    draft = design.draft or {}
    if design.target_type == "standard":
        _publish_standard(design.target_key, draft)
    elif design.target_type == "home":
        _publish_home(draft)
    elif design.target_type == "custom":
        _publish_custom(design.target_key, draft)
    design.published = copy.deepcopy(draft)
    design.published_at = timezone.now()
    design.save(update_fields=["published", "published_at", "updated_at"])
    clear_cache()
    cache.delete(BUILDER_CACHE_KEY)


def build_published_css():
    rules = []
    for design in PageBuilderDesign.objects.exclude(published={}).only("published"):
        published = design.published or {}
        page_style = published.get("page_style", {})
        accent = page_style.get("accent_color")
        heading = page_style.get("heading_color")
        text = page_style.get("text_color")
        variables = []
        if accent:
            variables.append("--pb-accent:%s" % accent)
        if heading:
            variables.append("--pb-heading:%s" % heading)
        if text:
            variables.append("--pb-text:%s" % text)
        scope = "%s:%s" % (design.target_type, design.target_key)
        if variables:
            declarations = ";".join(variables)
            if accent:
                declarations += ";--color-hocet:%s" % accent
            rules.append('body[data-pb-page="%s"]{%s}' % (scope, declarations))
        for section in published.get("sections", []):
            declarations = []
            for key, css_property in CSS_FIELDS.items():
                value = section.get("style", {}).get(key)
                if value in (None, "") or css_property is None:
                    continue
                if key in {"padding_top", "padding_bottom", "padding_left", "padding_right", "margin_top", "margin_bottom", "radius", "width"}:
                    value = "%spx" % value
                declarations.append("%s:%s" % (css_property, value))
            heading_color = section.get("style", {}).get("heading_color")
            if heading_color:
                declarations.append("h1,h2,h3,h4,h5,h6{color:%s}" % heading_color)
            if not section.get("visible", True):
                declarations.append("display:none!important")
            if not declarations:
                continue
            section_id = re.sub(r"[^a-zA-Z0-9_-]", "", str(section.get("id", "")))
            if not section_id:
                continue
            prefix = 'body[data-pb-page="%s"] ' % scope
            selectors = [prefix + '[data-pb-section="%s"]' % section_id]
            if design.target_type == "home":
                selectors.append(prefix + '[data-home-section="%s"]' % section_id)
            rules.append("%s{%s}" % (",".join(selectors), ";".join(declarations)))
    return "\n".join(rules)


class PageBuilderView(StaffRequiredMixin, TemplateView):
    template_name = "pagebuilder/builder.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        target_type = self.kwargs["target_type"]
        target_key = self.kwargs["target_key"]
        label, preview_url = _target_info(target_type, target_key)
        design = _design(target_type, target_key)
        context.update(
            {
                "builder_design": design,
                "builder_type": target_type,
                "builder_key": target_key,
                "builder_label": label,
                "builder_preview_url": preview_url,
                "builder_frame_url": (
                    preview_url + ("&" if "?" in preview_url else "?") + "pb=1"
                    if preview_url
                    else ""
                ),
                "builder_draft": design.draft,
                "builder_published_at": design.published_at,
                "save_url": reverse(
                    "pagebuilder:save",
                    kwargs={"target_type": target_type, "target_key": target_key},
                ),
                "publish_url": reverse(
                    "pagebuilder:publish",
                    kwargs={"target_type": target_type, "target_key": target_key},
                ),
                "upload_url": reverse("pagebuilder:upload"),
            }
        )
        return context


class BuilderApiMixin(StaffRequiredMixin):
    def _payload(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None
        return data if isinstance(data, dict) else None


class BuilderSaveView(BuilderApiMixin, View):
    def post(self, request, *args, **kwargs):
        data = self._payload(request)
        if data is None or not isinstance(data.get("draft"), dict):
            return JsonResponse({"ok": False, "error": "Invalid payload."}, status=400)
        design = _design(kwargs["target_type"], kwargs["target_key"])
        design.draft = data["draft"]
        design.save(update_fields=["draft", "updated_at"])
        return JsonResponse(
            {"ok": True, "saved_at": timezone.now().isoformat()}
        )


class BuilderPublishView(BuilderApiMixin, View):
    def post(self, request, *args, **kwargs):
        data = self._payload(request)
        design = _design(kwargs["target_type"], kwargs["target_key"])
        if data and isinstance(data.get("draft"), dict):
            design.draft = data["draft"]
            design.save(update_fields=["draft", "updated_at"])
        publish_design(design)
        return JsonResponse(
            {
                "ok": True,
                "published_at": design.published_at.isoformat(),
            }
        )


class BuilderUploadView(BuilderApiMixin, View):
    def post(self, request, *args, **kwargs):
        upload = request.FILES.get("file")
        if upload is None:
            return JsonResponse({"ok": False, "error": "No file uploaded."}, status=400)
        if upload.size > 8 * 1024 * 1024:
            return JsonResponse({"ok": False, "error": "Images must be under 8 MB."}, status=400)
        extension = re.sub(r"[^a-z0-9]", "", upload.name.rsplit(".", 1)[-1].lower())
        if extension not in {"jpg", "jpeg", "png", "webp", "gif", "svg"}:
            return JsonResponse({"ok": False, "error": "Unsupported image type."}, status=400)
        folder = timezone.now().strftime("builder/%Y/%m")
        name = "%s/%s.%s" % (folder, timezone.now().strftime("%Y%m%d%H%M%S%f"), extension)
        path = default_storage.save(name, upload)
        return JsonResponse({"ok": True, "url": default_storage.url(path)})
