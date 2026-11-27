from django.db import migrations


EXISTING_UNITS = {
    "maize": (["kilo", "pack"], {"kilo": 1200, "pack": 5000}),
    "beans": (["kilo", "pack"], {"kilo": 2500, "pack": 10000}),
    "vegetables": (["kilo", "pack"], {"kilo": 2000, "pack": 8000}),
    "goats": (["piece"], {"piece": 95000}),
    "poultry-and-eggs": (["tray", "piece"], {"tray": 8500, "piece": 45000}),
    "manure": (["kilo"], {"kilo": 800}),
    "hocet-t-shirt": (["piece"], {"piece": 12000}),
    "hocet-cap": (["piece"], {"piece": 8000}),
    "hocet-bag": (["piece"], {"piece": 15000}),
}

NEW_PRODUCTS = [
    {
        "slug": "mayai",
        "title": "Mayai",
        "title_en": "Eggs",
        "category": "livestock",
        "summary": "Mayai safi kutoka kwenye mradi wa kuku wa HOCET Secondary.",
        "summary_en": "Fresh eggs from the HOCET Secondary poultry project.",
        "description": "Wanafunzi wanahudumia mashine za kuangulia mayai na kufuga kuku. Mayai huuzwa kwa trei ili kugharamia chakula na vifaa vya shule.",
        "description_en": "Students manage incubators and raise chickens. Eggs are sold by the tray to fund school meals and learning materials.",
        "impact": "Kila trei ya mayai inasaidia kulisha watoto wa HOCET na kufundisha wanafunzi ufugaji.",
        "impact_en": "Every tray of eggs helps feed HOCET children and teaches students livestock management.",
        "image": "img/shop/livestock.jpg",
        "allowed_units": ["tray"],
        "unit_prices": {"tray": 8500},
        "stock": 40,
        "order": 4,
    },
    {
        "slug": "nyanya",
        "title": "Nyanya",
        "title_en": "Tomatoes",
        "category": "farm",
        "summary": "Nyanya safi kutoka shamba la shule ya HOCET.",
        "summary_en": "Fresh tomatoes from the HOCET school farm.",
        "description": "Wanafunzi hulima nyanya kwenye shamba la shule kwa ajili ya chakula cha wanafunzi na mauzo.",
        "description_en": "Students grow tomatoes on the school farm for student meals and for sale.",
        "impact": "Ununuzi wa nyanya unasaidia kilimo cha shule na lishe ya watoto.",
        "impact_en": "Buying tomatoes supports the school farm and child nutrition.",
        "image": "img/shop/farm.jpg",
        "allowed_units": ["kilo", "pack"],
        "unit_prices": {"kilo": 1800, "pack": 8000},
        "stock": 100,
        "order": 4,
    },
    {
        "slug": "biringanya",
        "title": "Biringanya",
        "title_en": "Eggplants",
        "category": "farm",
        "summary": "Biringanya zinazolimwa na wanafunzi wa HOCET Secondary.",
        "summary_en": "Eggplants grown by HOCET Secondary students.",
        "description": "Biringanya hupandwa kwenye shamba la shule na kuvunwa kwa ajili ya jikoni na duka.",
        "description_en": "Eggplants are grown on the school farm and harvested for the kitchen and the shop.",
        "impact": "Kila kilo au pact inayouzwa inarudi kwenye elimu ya wanafunzi.",
        "impact_en": "Every kilo or pack sold goes back into student education.",
        "image": "img/shop/farm.jpg",
        "allowed_units": ["kilo", "pack"],
        "unit_prices": {"kilo": 2200, "pack": 10000},
        "stock": 60,
        "order": 5,
    },
    {
        "slug": "spinachi",
        "title": "Spinachi",
        "title_en": "Spinach",
        "category": "farm",
        "summary": "Spinachi mbichi kutoka bustani ya shule.",
        "summary_en": "Fresh spinach from the school garden.",
        "description": "Wanafunzi hulima spinachi ili kuboresha lishe ya chakula cha shule na kuuza ziada.",
        "description_en": "Students grow spinach to improve school meal nutrition and sell the surplus.",
        "impact": "Spinachi inayouzwa inasaidia lishe na kipato cha shule.",
        "impact_en": "Spinach sales support nutrition and school income.",
        "image": "img/hero/hero-2.jpg",
        "allowed_units": ["kilo", "pack"],
        "unit_prices": {"kilo": 2000, "pack": 7000},
        "stock": 70,
        "order": 6,
    },
    {
        "slug": "nguruwe",
        "title": "Nguruwe",
        "title_en": "Pigs",
        "category": "livestock",
        "summary": "Nguruwe waliofugwa kwenye mradi wa ufugaji wa shule.",
        "summary_en": "Pigs raised in the school livestock project.",
        "description": "Wanafunzi hushiriki katika kufuga nguruwe, kuwatunza na kusimamia afya yao kama sehemu ya mafunzo ya ujuzi wa maisha.",
        "description_en": "Students take part in raising pigs, caring for them and managing their health as part of life skills training.",
        "impact": "Kila nguruwe anayouzwa huongeza kipato cha shule na uzoefu wa wanafunzi.",
        "impact_en": "Every pig sold increases school income and student experience.",
        "image": "img/shop/livestock.jpg",
        "allowed_units": ["piece"],
        "unit_prices": {"piece": 350000},
        "stock": 6,
        "order": 5,
    },
    {
        "slug": "ngombe",
        "title": "Ng'ombe",
        "title_en": "Cattle",
        "category": "livestock",
        "summary": "Ng'ombe kutoka kwenye mradi wa ufugaji wa HOCET.",
        "summary_en": "Cattle from the HOCET livestock project.",
        "description": "Shule inafuga ng'ombe kwa ajili ya maziwa na kipato. Wanafunzi hujifunza kuwatunza wanyama kwa uwajibikaji.",
        "description_en": "The school raises cattle for milk and income. Students learn responsible animal care.",
        "impact": "Ng'ombe waliouzwa husaidia shule kujiendesha na kulipa gharama za wanafunzi.",
        "impact_en": "Cattle sales help the school become self-sustaining and cover student costs.",
        "image": "img/shop/livestock.jpg",
        "allowed_units": ["piece"],
        "unit_prices": {"piece": 1200000},
        "stock": 3,
        "order": 6,
    },
]


def update_units(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    Order = apps.get_model("shop", "Order")
    for slug, (units, prices) in EXISTING_UNITS.items():
        Product.objects.filter(slug=slug).update(
            allowed_units=units, unit_prices=prices
        )
    Product.objects.exclude(slug__in=EXISTING_UNITS).update(
        allowed_units=["piece"], unit_prices={"piece": 10000}
    )
    for data in NEW_PRODUCTS:
        defaults = {key: value for key, value in data.items() if key != "slug"}
        Product.objects.update_or_create(slug=data["slug"], defaults=defaults)
    Order.objects.filter(payment_method="cash").update(payment_method="bank")


def reverse_units(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    Order = apps.get_model("shop", "Order")
    Product.objects.filter(slug__in=[item["slug"] for item in NEW_PRODUCTS]).delete()
    Product.objects.update(allowed_units=[])
    Order.objects.filter(payment_method="bank").update(payment_method="cash")


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0007_product_allowed_units_alter_order_payment_method_and_more"),
    ]

    operations = [
        migrations.RunPython(update_units, reverse_units),
    ]
