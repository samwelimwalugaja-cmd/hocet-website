from django.db import migrations


def update_track_link(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    link = NavLink.objects.filter(
        column__dropdown__slug="involved", column__title="HOCET SHOP", title="Track Order"
    ).first()
    if link:
        link.title = "Track an Order"
        link.url = "/shop/track-order/"
        link.icon = "ph-truck"
        link.save(update_fields=["title", "url", "icon"])
    elif not NavLink.objects.filter(
        column__dropdown__slug="involved", title="Track an Order"
    ).exists():
        column = (
            apps.get_model("core", "NavColumn")
            .objects.filter(dropdown__slug="involved", title="HOCET SHOP")
            .first()
        )
        if column:
            NavLink.objects.create(
                column=column,
                title="Track an Order",
                url="/shop/track-order/",
                icon="ph-truck",
                order=4,
                is_active=True,
            )


def restore_track_link(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    NavLink.objects.filter(
        column__dropdown__slug="involved", title="Track an Order"
    ).update(title="Track Order", url="/shop/order-lookup/", icon="ph-map-pin-line")


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0071_remove_involved_academic_link"),
    ]

    operations = [migrations.RunPython(update_track_link, restore_track_link)]
