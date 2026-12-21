from django import forms, template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


def _static_parts(value):
    """Split a static URL into (prefix, relative path)."""
    path = str(value or "").split("?")[0]
    marker = "/static/"
    index = path.find(marker)
    if index != -1:
        return path[: index + len(marker)], path[index + len(marker):]
    if path.startswith("static/"):
        return "static/", path[len("static/"):]
    return "", ""


def _variant(value, suffix):
    prefix, relative = _static_parts(value)
    if not relative or "." not in relative:
        return value
    stem = relative.rsplit(".", 1)[0]
    candidate = f"{stem}{suffix}"
    if finders.find(candidate):
        return f"{prefix}{candidate}"
    return value


@register.filter
def webp_url(value):
    """Return the WebP version of a static image when one exists."""
    prefix, relative = _static_parts(value)
    if not relative:
        return value
    for extension in (".jpg", ".jpeg", ".png"):
        if relative.lower().endswith(extension):
            candidate = relative[: -len(extension)] + ".webp"
            return f"{prefix}{candidate}" if finders.find(candidate) else value
    return value


@register.filter
def has_webp(value):
    return webp_url(value) != value


@register.filter
def blur_url(value):
    """Return the tiny blurred placeholder for a hero image, if one exists."""
    variant = _variant(value, "-blur.webp")
    return "" if variant == value else variant


@register.filter
def is_textarea(field):
    return isinstance(field.field.widget, forms.Textarea)


@register.filter
def add_class(field, css_class):
    """Render a form field with extra CSS classes (used to size textareas)."""
    attrs = field.field.widget.attrs.copy()
    attrs["class"] = " ".join(filter(None, [attrs.get("class", ""), css_class]))
    return field.as_widget(attrs=attrs)


@register.filter
def without_page(querydict):
    data = querydict.copy()
    data.pop("page", None)
    return data.urlencode()


@register.filter
def page_image(value):
    """Resolve a built-in static page image or a staff-uploaded media URL."""
    value = str(value or "").strip()
    if not value:
        return ""
    if value.startswith(("img/", "images/")):
        return static(value)
    return value


@register.simple_tag
def st(key, default_sw="", default_en=None):
    from apps.core.site_text import st as get_text

    return get_text(key, default_sw, default_en)
