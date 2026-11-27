from django.db import migrations


PROJECTS = [
    {
        "slug_key": "mayai",
        "name": "Kuku wa Mayai",
        "name_en": "Egg Chicken Project",
        "description": "Wanafunzi wa Form 1 hadi Form 4 wanahudumia mashine za kuangulia mayai na kufuga kuku. Mayai huuzwa kwa trei kwenye duka la HOCET.",
        "description_en": "Form 1 to Form 4 students manage incubators and raise chickens. Eggs are sold by the tray in the HOCET shop.",
        "image": "img/shop/livestock.jpg",
        "is_active": True,
        "assigned_forms": "all",
        "order": 1,
    },
    {
        "slug_key": "nyanya",
        "name": "Kilimo cha Nyanya",
        "name_en": "Tomato Farming",
        "description": "Shamba la nyanya linawapa wanafunzi uzoefu wa kilimo cha mboga na kuzalisha chakula kwa jikoni la shule. Nyanya zinauzwa kwa kilo au pact.",
        "description_en": "The tomato farm gives students hands-on vegetable farming experience and produces food for the school kitchen. Tomatoes are sold by kilo or pack.",
        "image": "img/shop/farm.jpg",
        "is_active": True,
        "assigned_forms": "all",
        "order": 2,
    },
    {
        "slug_key": "nguruwe",
        "name": "Ufugaji wa Nguruwe",
        "name_en": "Pig farming",
        "description": "Wanafunzi hujifunza ufugaji wa nguruwe, usafi na usimamizi wa afya ya wanyama. Nguruwe huuzwa kwa idadi (kipande).",
        "description_en": "Students learn pig farming, hygiene and animal health management. Pigs are sold per piece.",
        "image": "img/shop/livestock.jpg",
        "is_active": True,
        "assigned_forms": "all",
        "order": 3,
    },
    {
        "slug_key": "biringanya",
        "name": "Kilimo cha Biringanya",
        "name_en": "Eggplant Farming",
        "description": "Wanafunzi hulima biringanya kwenye shamba la shule. Biringanya huuzwa kwa kilo au pact kwenye duka.",
        "description_en": "Students grow eggplants on the school farm. Eggplants are sold by kilo or pack in the shop.",
        "image": "img/shop/farm.jpg",
        "is_active": True,
        "assigned_forms": "all",
        "order": 4,
    },
    {
        "slug_key": "spinachi",
        "name": "Kilimo cha Spinachi",
        "name_en": "Spinach Farming",
        "description": "Bustani ya spinachi inasaidia lishe ya chakula cha shule. Mradi huu umesitishwa kwa sasa wakati wa maandalizi ya shamba jipya.",
        "description_en": "The spinach garden supports school meal nutrition. This project is currently suspended while a new plot is prepared.",
        "image": "img/hero/hero-2.jpg",
        "is_active": False,
        "assigned_forms": "all",
        "order": 5,
    },
    {
        "slug_key": "ngombe",
        "name": "Ufugaji wa Ng'ombe",
        "name_en": "Cattle Project",
        "description": "Ng'ombe wa shule hutoa maziwa kwa wanafunzi na kipato kwa shule. Wanafunzi hujifunza kuwatunza kwa uwajibikaji.",
        "description_en": "School cattle provide milk for students and income for the school. Students learn responsible animal care.",
        "image": "img/shop/livestock.jpg",
        "is_active": True,
        "assigned_forms": "all",
        "order": 6,
    },
]


def seed_projects(apps, schema_editor):
    SchoolProject = apps.get_model("school", "SchoolProject")
    Product = apps.get_model("shop", "Product")
    products = {product.slug: product for product in Product.objects.all()}
    for data in PROJECTS:
        defaults = {key: value for key, value in data.items() if key != "slug_key"}
        defaults["product"] = products.get(data["slug_key"])
        SchoolProject.objects.update_or_create(name=data["name"], defaults=defaults)


def unseed_projects(apps, schema_editor):
    SchoolProject = apps.get_model("school", "SchoolProject")
    SchoolProject.objects.filter(name__in=[item["name"] for item in PROJECTS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("school", "0001_initial"),
        ("shop", "0008_unit_rules_and_products"),
    ]

    operations = [
        migrations.RunPython(seed_projects, unseed_projects),
    ]
