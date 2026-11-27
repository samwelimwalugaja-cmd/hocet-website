from django.db import migrations, models


def seed_unit_prices(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    prices = {
        "maize": {"kilo": 1200},
        "beans": {"kilo": 2500},
        "vegetables": {"kilo": 2000},
        "goats": {"piece": 95000},
        "poultry-and-eggs": {"tray": 8500, "kilo": 7500, "piece": 45000},
        "manure": {"kilo": 800},
        "hocet-t-shirt": {"piece": 12000},
        "hocet-cap": {"piece": 8000},
        "hocet-bag": {"piece": 15000},
    }
    for slug, unit_prices in prices.items():
        Product.objects.filter(slug=slug).update(unit_prices=unit_prices)


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0002_seed_products"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="unit_prices",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name="order",
            name="quantity",
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.AddField(
            model_name="order",
            name="unit",
            field=models.CharField(
                choices=[
                    ("tray", "Tray"),
                    ("kilo", "Kilo"),
                    ("piece", "Idadi (Pieces)"),
                ],
                default="kilo",
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name="order",
            name="unit_price",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="order",
            name="total_price",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.RunPython(seed_unit_prices, migrations.RunPython.noop),
    ]
