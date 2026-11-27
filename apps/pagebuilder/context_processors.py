from django.core.cache import cache

from apps.core.models import CustomPage
from apps.core.page_editing import PAGE_URLS

from .views import BUILDER_CACHE_KEY, build_published_css


def _page_key(request):
    match = request.resolver_match
    if not match:
        return ""
    name = match.url_name or ""
    if name == "home":
        return "home:home"
    if name == "custom_page":
        slug = match.kwargs.get("slug", "")
        page = CustomPage.objects.filter(slug=slug).values("pk").first()
        return "custom:%s" % page["pk"] if page else ""
    for key, url_name in PAGE_URLS.items():
        if url_name == name or url_name.endswith(":" + name):
            return "standard:%s" % key
    return ""


def builder_edit_mode(request):
    active = request.GET.get("pb") == "1" and bool(
        getattr(request.user, "is_staff", False)
    )
    return {"pb_edit_mode": active}


def builder_styles(request):
    css = cache.get(BUILDER_CACHE_KEY)
    if css is None:
        css = build_published_css()
        cache.set(BUILDER_CACHE_KEY, css, 300)
    return {"builder_css": css, "builder_page_key": _page_key(request)}
