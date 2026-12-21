from django.db import migrations


def backfill(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    for product in Product.objects.all():
        units = product.allowed_units or []
        if units and product.unit_type not in units:
            product.unit_type = units[0]
            product.save(update_fields=["unit_type"])


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0009_unit_types"),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
