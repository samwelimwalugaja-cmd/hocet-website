from django import forms, template
from django.templatetags.static import static

register = template.Library()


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
