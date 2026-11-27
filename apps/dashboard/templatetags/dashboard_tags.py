from django import template
from django.templatetags.static import static

register = template.Library()


@register.inclusion_tag("dashboard/partials/form_field.html")
def form_field(field, label=None, css=""):
    return {
        "field": field,
        "label": label if label is not None else field.label,
        "css": css,
    }


@register.filter
def without_page(querydict):
    data = querydict.copy()
    data.pop("page", None)
    return data.urlencode()


@register.filter
def elided_pages(page_obj):
    if not page_obj or not page_obj.paginator:
        return []
    return list(
        page_obj.paginator.get_elided_page_range(
            number=page_obj.number, on_each_side=2, on_ends=1
        )
    )


@register.filter
def get_item(mapping, key):
    if not mapping:
        return ""
    try:
        return mapping.get(key, "")
    except AttributeError:
        return ""


@register.filter
def image_url(value):
    """Resolve an ImageField value from media/, or fall back to legacy static paths."""
    if not value:
        return ""
    name = str(value)
    if name.startswith(("http://", "https://", "/")):
        return name
    if name.startswith("img/"):
        return static(name)
    try:
        return value.url
    except (ValueError, AttributeError):
        return ""
