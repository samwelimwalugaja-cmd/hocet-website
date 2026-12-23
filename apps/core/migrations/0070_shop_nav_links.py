from django.db import migrations

UPDATES = {
    "Visit HOCET Shop": ("/shop/", "ph-storefront"),
    "Order a Product": ("/shop/products/", "ph-shopping-cart"),
    "Order Status": ("/shop/order-lookup/", "ph-package"),
    "Track Order": ("/shop/order-lookup/", "ph-map-pin-line"),
}
FALLBACK_ICONS = {
    "HOCET SHOP": "ph-storefront",
    "HOCET SECONDARY": "ph-graduation-cap",
    "Support Us": "ph-heart",
    "School History": "ph-clock-counter-clockwise",
    "Our School": "ph-house",
    "School Projects": "ph-briefcase",
    "School Staffs": "ph-users-three",
    "Academic Programs": "ph-book-open",
    "Sponsor a Child": "ph-heart",
    "Become a Partner": "ph-handshake",
    "Fundraising": "ph-chart-line-up",
    "Staff Login": "ph-lock-key",
}


def update_links(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    for link in NavLink.objects.filter(column__dropdown__slug="involved"):
        if link.title in UPDATES:
            url, icon = UPDATES[link.title]
            link.url = url
            link.icon = icon
        elif not link.icon and link.title in FALLBACK_ICONS:
            link.icon = FALLBACK_ICONS[link.title]
        link.save(update_fields=["url", "icon"])


def restore_links(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    NavLink.objects.filter(
        column__dropdown__slug="involved", title="Order a Product"
    ).update(url="/shop/")
    NavLink.objects.filter(
        column__dropdown__slug="involved", title="Visit HOCET Shop"
    ).update(url="/shop/")


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0069_involved_academic_link"),
    ]

    operations = [migrations.RunPython(update_links, restore_links)]
