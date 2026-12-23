from django.db import migrations

CATEGORIES = [
    ("Eggs", "eggs", "Fresh eggs from the HOCET poultry project.", "ph-egg", 0),
    ("Vegetables", "vegetables", "Vegetables grown by students in the school garden.", "ph-plant", 1),
    ("Livestock", "livestock", "Livestock raised and cared for by HOCET students.", "ph-cow", 2),
    ("Crafts", "crafts", "Student-made crafts and HOCET merchandise.", "ph-paint-brush", 3),
]


def seed(apps, schema_editor):
    ShopCategory = apps.get_model("shop", "ShopCategory")
    Product = apps.get_model("shop", "Product")

    created = {}
    for name, slug, description, icon, order in CATEGORIES:
        category, _ = ShopCategory.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "description": description,
                "icon": icon,
                "order": order,
                "is_active": True,
            },
        )
        created[slug] = category

    for product in Product.objects.all():
        text = f"{product.title} {product.slug}".lower()
        if "mayai" in text or "egg" in text:
            slug = "eggs"
        elif product.category == "livestock":
            slug = "livestock"
        elif product.category == "merchandise":
            slug = "crafts"
        else:
            slug = "vegetables"
        product.shop_category = created[slug]
        product.save(update_fields=["shop_category"])


def unseed(apps, schema_editor):
    ShopCategory = apps.get_model("shop", "ShopCategory")
    ShopCategory.objects.filter(
        slug__in=[slug for _name, slug, _d, _i, _o in CATEGORIES]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0020_shopcategory_product_shop_category"),
    ]

    operations = [migrations.RunPython(seed, unseed)]
