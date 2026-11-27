from django.db import migrations

PRODUCTS = [
    {
        "slug": "maize",
        "title": "Maize",
        "category": "farm",
        "summary": "Maize harvested by students from the HOCET school farm.",
        "description": "Our students plant, tend and harvest maize on the school farm. The crop is used in the school kitchen and the surplus is sold to local buyers.",
        "impact": "Every purchase of our maize helps feed the children at HOCET and supports the school farm, where students learn practical agriculture.",
        "image": "img/shop/farm.jpg",
        "order": 1,
    },
    {
        "slug": "beans",
        "title": "Beans",
        "category": "farm",
        "summary": "Fresh beans grown with organic methods by our students.",
        "description": "Beans are cultivated alongside maize and vegetables. They provide affordable protein for the school meals and are sold in the local market.",
        "impact": "Buying our beans supports school meals and pays for books and learning materials for orphaned and vulnerable children.",
        "image": "img/shop/farm.jpg",
        "order": 2,
    },
    {
        "slug": "vegetables",
        "title": "Vegetables",
        "category": "farm",
        "summary": "Onions, spinach and peppers from the school garden.",
        "description": "Students cultivate onions, spinach and peppers (pilipili hoho) to supply the school kitchen and sell surplus in town.",
        "impact": "Every purchase of these vegetables improves nutrition for HOCET children and funds the school's sustainability projects.",
        "image": "img/hero/hero-2.jpg",
        "order": 3,
    },
    {
        "slug": "goats",
        "title": "Goats",
        "category": "livestock",
        "summary": "Goats raised in the HOCET livestock project.",
        "description": "Students learn responsible animal care by helping to raise goats. The herd provides milk, manure for the farm and income through sales.",
        "impact": "Each goat sold supports the school farm and gives students hands-on training in livestock management.",
        "image": "img/shop/livestock.jpg",
        "order": 1,
    },
    {
        "slug": "poultry-and-eggs",
        "title": "Poultry and Eggs",
        "category": "livestock",
        "summary": "Chickens and fresh eggs from modern incubators.",
        "description": "Our students manage incubator machines and raise chickens for food and sale. Eggs supply the school kitchen, and surplus birds are sold locally.",
        "impact": "Every purchase of our poultry or eggs helps feed HOCET children and funds life skills training for students.",
        "image": "img/shop/livestock.jpg",
        "order": 2,
    },
    {
        "slug": "manure",
        "title": "Organic Manure",
        "category": "livestock",
        "summary": "Natural fertiliser from the school livestock project.",
        "description": "Manure from our goats and poultry is composted and used to fertilise the school farm, reducing costs and improving harvests.",
        "impact": "Buying our manure supports sustainable agriculture at HOCET and keeps our school farm productive.",
        "image": "img/shop/livestock.jpg",
        "order": 3,
    },
    {
        "slug": "hocet-t-shirt",
        "title": "HOCET T-shirt",
        "category": "merchandise",
        "summary": "T-shirt with the HOCET logo in various sizes.",
        "description": "A comfortable branded T-shirt made with local partners. Available in a range of sizes for students, staff and supporters.",
        "impact": "Every T-shirt sold directly supports education and care for orphaned children at HOCET.",
        "image": "img/shop/merchandise.jpg",
        "order": 1,
    },
    {
        "slug": "hocet-cap",
        "title": "HOCET Cap",
        "category": "merchandise",
        "summary": "Cap in HOCET blue for visitors and students.",
        "description": "A durable cap carrying the HOCET colours, designed for everyday use by our community and supporters.",
        "impact": "Wearing HOCET merchandise spreads hope and every purchase funds school supplies.",
        "image": "img/shop/merchandise.jpg",
        "order": 2,
    },
    {
        "slug": "hocet-bag",
        "title": "HOCET Bag",
        "category": "merchandise",
        "summary": "Strong bag for books and supplies.",
        "description": "A sturdy branded bag that students and visitors can use to carry books and personal items.",
        "impact": "Each bag purchased provides a child at HOCET with books and learning materials.",
        "image": "img/shop/merchandise.jpg",
        "order": 3,
    },
]


def seed_products(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    for data in PRODUCTS:
        slug = data["slug"]
        defaults = {key: value for key, value in data.items() if key != "slug"}
        Product.objects.update_or_create(slug=slug, defaults=defaults)


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_products, migrations.RunPython.noop),
    ]
