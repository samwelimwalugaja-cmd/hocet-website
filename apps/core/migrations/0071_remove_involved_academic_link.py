from django.db import migrations


def remove_academic_link(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    NavLink.objects.filter(
        column__dropdown__slug="involved",
        column__title="HOCET SECONDARY",
        title="Academic Programs",
    ).delete()


def restore_academic_link(apps, schema_editor):
    NavColumn = apps.get_model("core", "NavColumn")
    NavLink = apps.get_model("core", "NavLink")
    column = NavColumn.objects.filter(
        dropdown__slug="involved", title="HOCET SECONDARY"
    ).first()
    if column and not NavLink.objects.filter(
        column=column, title="Academic Programs"
    ).exists():
        NavLink.objects.create(
            column=column,
            title="Academic Programs",
            url="/get-involved/our-school/academic-programs/",
            icon="ph-book-open",
            order=4,
            is_active=True,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0070_shop_nav_links"),
    ]

    operations = [migrations.RunPython(remove_academic_link, restore_academic_link)]
