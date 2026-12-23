from django.db import migrations

INVOLVED_COLUMNS = [
    (
        "HOCET SHOP",
        0,
        [
            ("Visit HOCET Shop", "/shop/", "ph-storefront"),
            ("Order a Product", "/shop/", "ph-shopping-cart"),
            ("Order Status", "/shop/order-lookup/", "ph-package"),
            ("Track Order", "/shop/order-lookup/", "ph-map-pin-line"),
        ],
    ),
    (
        "HOCET SECONDARY",
        1,
        [
            ("School History", "/about/school-history/", "ph-clock-counter-clockwise"),
            ("Our School", "/get-involved/our-school/", "ph-house"),
            ("School Projects", "/get-involved/our-school/projects/", "ph-briefcase"),
            ("School Staffs", "/get-involved/our-school/staff/", "ph-users-three"),
        ],
    ),
    (
        "Support Us",
        2,
        [
            ("Sponsor a Child", "/get-involved/sponsor-a-child/", "ph-heart"),
            ("Become a Partner", "/get-involved/partner/", "ph-handshake"),
            ("Fundraising", "/get-involved/fundraising/", "ph-chart-line-up"),
            ("Staff Login", "/dashboard/login/", "ph-lock-key"),
        ],
    ),
]


def seed(apps, schema_editor):
    NavDropdown = apps.get_model("core", "NavDropdown")
    NavColumn = apps.get_model("core", "NavColumn")
    NavLink = apps.get_model("core", "NavLink")

    dropdown, _ = NavDropdown.objects.update_or_create(
        slug="involved",
        defaults={
            "title": "Get Involved",
            "layout_type": "columns",
            "order": 4,
            "is_active": True,
        },
    )
    dropdown.columns.all().delete()
    dropdown.links.all().delete()

    for title, order, links in INVOLVED_COLUMNS:
        column = NavColumn.objects.create(
            dropdown=dropdown, title=title, order=order, is_active=True
        )
        for link_order, (label, url, icon) in enumerate(links):
            NavLink.objects.create(
                column=column,
                title=label,
                url=url,
                icon=icon,
                order=link_order,
                is_active=True,
            )


def unseed(apps, schema_editor):
    NavDropdown = apps.get_model("core", "NavDropdown")
    NavDropdown.objects.filter(slug="involved").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0067_navdropdown_alter_navitem_options_and_more"),
    ]

    operations = [migrations.RunPython(seed, unseed)]
