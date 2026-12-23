from django.db import migrations


def add_academic_link(apps, schema_editor):
    NavColumn = apps.get_model("core", "NavColumn")
    NavLink = apps.get_model("core", "NavLink")

    column = NavColumn.objects.filter(
        dropdown__slug="involved", title="HOCET SECONDARY"
    ).first()
    if not column:
        return
    if not NavLink.objects.filter(column=column, url="/get-involved/our-school/academic-programs/").exists():
        NavLink.objects.create(
            column=column,
            title="Academic Programs",
            url="/get-involved/our-school/academic-programs/",
            icon="ph-book-open",
            order=4,
            is_active=True,
        )


def remove_academic_link(apps, schema_editor):
    NavLink = apps.get_model("core", "NavLink")
    NavLink.objects.filter(
        column__dropdown__slug="involved",
        column__title="HOCET SECONDARY",
        url="/get-involved/our-school/academic-programs/",
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0068_seed_involved_navbar"),
    ]

    operations = [migrations.RunPython(add_academic_link, remove_academic_link)]
