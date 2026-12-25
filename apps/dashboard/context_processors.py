from apps.core.home_content import text_value
from apps.core.models import ContactMessage
from apps.projects.models import Project
from apps.shop.models import Order

from .navigation import WEBSITE_NAV, build_website_navigation


def dashboard_context(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated or not user.is_staff:
        return {}

    url_name = (request.resolver_match.url_name if request.resolver_match else "") or ""
    section = ""
    if request.resolver_match:
        section = request.resolver_match.kwargs.get("section") or ""

    if url_name in ("home", "logout"):
        group = "home"
    elif url_name.startswith("trash") or url_name.startswith("restore"):
        group = "trash"
    elif url_name.startswith("traffic_analytics"):
        group = "analytics"
    elif url_name.startswith("payment"):
        group = "payments"
    elif url_name.startswith("social_link"):
        group = "social"
    elif url_name == "manage_section":
        group = section
    elif url_name.startswith("video"):
        group = "videos"
    elif url_name.startswith("report"):
        group = "reports"
    elif url_name.startswith("impact"):
        group = "impact"
    elif url_name.startswith("program"):
        group = "programs"
    elif url_name.startswith("page") or url_name.startswith("nav"):
        group = "pages"
    elif url_name.startswith("event"):
        group = "events"
    elif url_name.startswith("hero"):
        group = "hero"
    elif url_name.startswith("news"):
        group = "news"
    elif url_name.startswith("school_project"):
        group = "school_projects"
    elif url_name.startswith("project"):
        group = "projects"
    elif url_name.startswith("product"):
        group = "products"
    elif url_name.startswith("order"):
        group = "orders"
    elif url_name.startswith("contact"):
        group = "contacts"
    elif url_name.startswith("team"):
        group = "team"
    elif url_name.startswith("leader"):
        group = "leaders"
    elif url_name.startswith("trustee"):
        group = "trustees"
    elif url_name.startswith("manual_payment"):
        group = "manual_payments"
    elif url_name.startswith("child"):
        group = "children"
    elif url_name in ("profile", "settings"):
        group = "account"
    elif url_name.startswith("chatbot_settings"):
        group = "chatbot_settings"
    elif url_name.startswith("chatbot_faq"):
        group = "chatbot_faq"
    else:
        group = ""

    return {
        "nav_group": group,
        "nav_section": section,
        "nav_url_name": url_name,
        "dash_counts": {
            "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
            "pending_orders": Order.objects.filter(is_fulfilled=False).count(),
            "live_projects": Project.objects.filter(status=Project.Status.ACTIVE).count(),
            "starred_messages": ContactMessage.objects.filter(is_starred=True).count(),
        },
        "recent_messages": list(
            ContactMessage.objects.filter(is_read=False).order_by("-created_at")[:3]
        ),
        "recent_orders": list(
            Order.objects.filter(is_fulfilled=False).order_by("-created_at")[:3]
        ),
        "website_nav": build_website_navigation(),
        "website_nav_top": [
            {
                "key": item["key"],
                "label": text_value(item["label_key"], "") or item["label"],
                "icon": item["icon"],
            }
            for item in WEBSITE_NAV
        ],
    }
